import argparse
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
)

from torch.utils.data import DataLoader, Subset, TensorDataset

from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet
from trainer import Trainer

###########################################################
# Arguments
###########################################################

parser = argparse.ArgumentParser()

parser.add_argument(
    "--task",
    type=str,
    required=True,
    choices=["multigrasp", "twist", "reaching"]
)

parser.add_argument(
    "--paradigm",
    type=str,
    required=True,
    choices=["MI", "realMove"]
)

parser.add_argument(
    "--split-key",
    action="store_true",
    help="Use the shared EEG/EMG split in ../splits/<task>_<paradigm>.csv"
)

parser.add_argument(
    "--epochs",
    type=int,
    default=40
)

parser.add_argument(
    "--seed",
    type=int,
    default=42
)

parser.add_argument(
    "--norm",
    choices=["trial", "recording"],
    default="trial",
    help="recording: 4-40 Hz band-pass + per-recording z-score on raw .mat (needs --split-key)"
)

parser.add_argument(
    "--tag",
    default="",
    help="suffix for checkpoint / preds names, e.g. v2"
)

parser.add_argument(
    "--no-test",
    action="store_true",
    help="skip test trials entirely; save val probs instead (needs --split-key)"
)

args = parser.parse_args()

if (args.norm == "recording" or args.no_test) and not args.split_key:
    parser.error("--norm recording and --no-test require --split-key")

random.seed(args.seed)
np.random.seed(args.seed)
torch.manual_seed(args.seed)

task = args.task
paradigm = args.paradigm
suffix = f"_{args.tag}" if args.tag else ""


def load_recording_normalized(key, fs=2500, window=3 * 2500, factor=8):
    """--norm recording: per recording and channel, 4-40 Hz band-pass on the
    continuous signal, z-score over the whole recording (no labels), then
    3 s windows at mrk_pos, block-average downsample x8 (as v1, no per-trial z).
    Non-finite raw samples are set to 0 before filtering and excluded from the
    mean/std; a retained window touching one stops the run before training."""
    sos = butter(4, [4, 40], btype="bandpass", fs=fs, output="sos")
    n_out = window // factor
    X = np.empty((len(key), 60, n_out), dtype=np.float32)
    bad_windows = []
    for n, (rec, g) in enumerate(key.groupby("recording", sort=False)):
        mat = loadmat(f"../data/EEG_ConvertedData/EEG_{rec}.mat",
                      variable_names=[f"ch{i + 1}" for i in range(60)])
        n_bad = 0
        bad_any = None
        for c in range(60):
            raw = mat[f"ch{c + 1}"].squeeze().astype(np.float64)
            bad = ~np.isfinite(raw)
            n_bad += int(bad.sum())
            bad_any = bad if bad_any is None else (bad_any | bad)
            raw[bad] = 0.0
            x = sosfiltfilt(sos, raw)
            good = x[~bad]
            sd = good.std()
            x = (x - good.mean()) / (sd if sd >= 1e-8 else 1.0)
            for row, p in zip(g.index, g["mrk_pos"]):
                w = x[p:p + window][:n_out * factor]
                X[row, c] = w.reshape(n_out, factor).mean(axis=1)
        for t, p in zip(g["trial_index"], g["mrk_pos"]):
            if bad_any[p:p + window].any():
                bad_windows.append((rec, int(t)))
        print(f"  {n + 1}/{key['recording'].nunique()} {rec}  "
              f"non-finite samples: {n_bad}", flush=True)
    if bad_windows:
        for rec, t in bad_windows:
            print(f"  NON-FINITE in retained window: {rec} trial {t}")
        raise SystemExit(f"ERROR: {len(bad_windows)} retained windows contain "
                         f"non-finite raw samples; stopping before training.")
    assert np.isfinite(X).all(), "non-finite values after recording normalization"
    return X

###########################################################
# Device
###########################################################

if torch.backends.mps.is_available():
    device = torch.device("mps")
elif torch.cuda.is_available():
    device = torch.device("cuda")
else:
    device = torch.device("cpu")

print("=" * 60)
print("Using device :", device)
print("Task         :", task)
print("Paradigm     :", paradigm)
print("=" * 60)

###########################################################
# Dataset
###########################################################

print("Loading dataset...")

if args.norm == "recording":

    key = pd.read_csv(f"../splits/{task}_{paradigm}.csv")
    if args.no_test:
        key = key[key["split"] != "test"].reset_index(drop=True)

    dataset = TensorDataset(
        torch.from_numpy(load_recording_normalized(key)),
        torch.from_numpy(key["label"].to_numpy().astype(np.int64))
    )

else:

    dataset = EEGTorchDataset(
        "../data/processed",
        task=task,
        paradigm=paradigm
    )

print("Dataset loaded.")

###########################################################
# Classes
###########################################################

labels = (key["label"].to_numpy() if args.norm == "recording"
          else dataset.get_labels())

num_classes = len(np.unique(labels))

print("=" * 60)
print("Detected Classes :", num_classes)
print("Labels           :", sorted(np.unique(labels)))
print("=" * 60)

###########################################################
# Split
###########################################################

print("Loading split...")

if args.norm == "recording":

    # dataset rows are the key rows, in order
    split = {
        s: np.where(key["split"] == s)[0]
        for s in ["train", "val", "test"]
    }

    test_key = key[key["split"] == "test"]

elif args.split_key:

    key = pd.read_csv(f"../splits/{task}_{paradigm}.csv")

    # (recording, row in .npz) -> index into dataset.samples
    position = {
        (file.stem[len("EEG_"):], trial): n
        for n, (file, trial) in enumerate(dataset.samples)
    }

    key["dataset_index"] = [
        position[(rec, row)]
        for rec, row in zip(key["recording"], key["eeg_npz_index"])
    ]

    assert np.array_equal(labels[key["dataset_index"]], key["label"])

    split = {
        s: key.loc[key["split"] == s, "dataset_index"].to_numpy()
        for s in ["train", "val", "test"]
    }

    test_key = key[key["split"] == "test"]

else:

    split = np.load(
        f"../data/splits_{task}_{paradigm}.npz"
    )

train_set = Subset(dataset, split["train"])
val_set = Subset(dataset, split["val"])
test_set = Subset(dataset, split["test"])

print("Split loaded.")

###########################################################
# DataLoader
###########################################################

BATCH_SIZE = 64

train_loader = DataLoader(
    train_set,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_set,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

test_loader = DataLoader(
    test_set,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

print("Training batches   :", len(train_loader))
print("Validation batches :", len(val_loader))
print("Test batches       :", len(test_loader))
print("=" * 60)

###########################################################
# Model
###########################################################

print("Building model...")

model = LMDANet(
    channels=60,
    classes=num_classes
)

print(model)

###########################################################
# Trainer
###########################################################

print("Creating trainer...")

if args.split_key:
    save_path = f"../models/eeg_{task}_{paradigm}{suffix}_best.pt"
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
else:
    save_path = "../results/best_model.pt"

trainer = Trainer(
    model=model,
    train_loader=train_loader,
    val_loader=val_loader,
    device=device,
    lr=1e-3,
    save_path=save_path
)

print("Trainer ready.")

###########################################################
# Train
###########################################################

print("=" * 60)
print("Starting training...")
print("=" * 60)

t0 = time.time()

trainer.fit(epochs=args.epochs)

train_time = time.time() - t0

print(f"Training time: {train_time:.1f} s "
      f"({train_time / args.epochs:.1f} s/epoch)")

###########################################################
# Test (shared split only): best-on-val checkpoint, run once
###########################################################

if args.no_test:

    # VAL only: best-on-val checkpoint; test trials were never loaded
    model.load_state_dict(torch.load(save_path, map_location=device))
    model.eval()

    probs = []

    with torch.no_grad():
        for x, _ in val_loader:
            probs.append(torch.softmax(model(x.to(device)), dim=1).cpu().numpy())

    probs = np.concatenate(probs)
    val_key = key[key["split"] == "val"]
    y_val = val_key["label"].to_numpy()
    y_pred = probs.argmax(axis=1)
    lr = np.isin(y_val, [0, 1])  # Left/Right for twist; Rest excluded

    print("=" * 60)
    print("VAL (checkpoint:", save_path + ")")
    print(f"Balanced accuracy : {balanced_accuracy_score(y_val, y_pred):.4f}")
    if task == "twist":
        print(f"L/R 2-way         : "
              f"{accuracy_score(y_val[lr], probs[lr][:, :2].argmax(axis=1)):.4f}")
    print("Confusion matrix:")
    print(confusion_matrix(y_val, y_pred))

    preds_path = Path(f"../outputs/preds/eeg_{task}_{paradigm}{suffix}_val.npz")
    preds_path.parent.mkdir(parents=True, exist_ok=True)

    np.savez(
        preds_path,
        probs=probs.astype(np.float32),
        labels=y_val,
        recording=val_key["recording"].to_numpy().astype(str),
        trial_index=val_key["trial_index"].to_numpy()
    )

    print("Saved val predictions:", preds_path)

elif args.split_key:

    model.load_state_dict(torch.load(save_path, map_location=device))
    model.eval()

    probs = []

    with torch.no_grad():
        for x, _ in test_loader:
            out = model(x.to(device))
            probs.append(torch.softmax(out, dim=1).cpu().numpy())

    probs = np.concatenate(probs)
    y_test = test_key["label"].to_numpy()
    y_pred = probs.argmax(axis=1)

    print("=" * 60)
    print("TEST (checkpoint:", save_path + ")")
    print(f"Accuracy          : {accuracy_score(y_test, y_pred):.4f}")
    print(f"Macro F1          : {f1_score(y_test, y_pred, average='macro'):.4f}")
    print(f"Balanced accuracy : {balanced_accuracy_score(y_test, y_pred):.4f}")
    print("Confusion matrix:")
    print(confusion_matrix(y_test, y_pred))

    preds_path = Path(f"../outputs/preds/eeg_{task}_{paradigm}{suffix}.npz")
    preds_path.parent.mkdir(parents=True, exist_ok=True)

    np.savez(
        preds_path,
        probs=probs.astype(np.float32),
        labels=y_test,
        recording=test_key["recording"].to_numpy().astype(str),
        trial_index=test_key["trial_index"].to_numpy()
    )

    print("Saved predictions:", preds_path)