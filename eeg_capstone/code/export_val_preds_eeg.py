"""
export_val_preds_eeg.py

Load saved EEG checkpoints (shared split key) and save VAL-set softmax
probs to ../outputs/preds/eeg_<task>_<paradigm>_val.npz.
Also recomputes test probs and checks them against the saved test .npz.

Usage: python export_val_preds_eeg.py --task twist --paradigm MI realMove
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Subset

from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="twist")
parser.add_argument("--paradigm", nargs="+", default=["MI", "realMove"])
args = parser.parse_args()

if torch.backends.mps.is_available():
    device = torch.device("mps")
elif torch.cuda.is_available():
    device = torch.device("cuda")
else:
    device = torch.device("cpu")

PREDS = Path("../outputs/preds")


def softmax_probs(model, dataset, indices):
    loader = DataLoader(Subset(dataset, indices), batch_size=64, shuffle=False)
    probs = []
    with torch.no_grad():
        for x, _ in loader:
            probs.append(torch.softmax(model(x.to(device)), dim=1).cpu().numpy())
    return np.concatenate(probs).astype(np.float32)


for paradigm in args.paradigm:
    tp = f"{args.task}_{paradigm}"
    print("=" * 60, "\n", tp)

    dataset = EEGTorchDataset("../data/processed", task=args.task, paradigm=paradigm)
    labels = dataset.get_labels()

    # Same key -> dataset index mapping as train.py --split-key
    key = pd.read_csv(f"../splits/{tp}.csv")
    position = {(f.stem[len("EEG_"):], t): n for n, (f, t) in enumerate(dataset.samples)}
    key["dataset_index"] = [position[(r, i)]
                            for r, i in zip(key["recording"], key["eeg_npz_index"])]
    assert np.array_equal(labels[key["dataset_index"]], key["label"])

    model = LMDANet(channels=60, classes=len(np.unique(labels)))
    model.load_state_dict(torch.load(f"../models/eeg_{tp}_best.pt", map_location=device))
    model.to(device).eval()

    # Sanity check: reproduce the saved test probs
    test_key = key[key["split"] == "test"]
    saved = np.load(PREDS / f"eeg_{tp}.npz")
    assert np.array_equal(saved["recording"], test_key["recording"].to_numpy().astype(str))
    assert np.array_equal(saved["trial_index"], test_key["trial_index"].to_numpy())
    test_probs = softmax_probs(model, dataset, test_key["dataset_index"].to_numpy())
    print(f"test probs reproduce saved file: max |diff| = "
          f"{np.abs(test_probs - saved['probs']).max():.2e}")
    assert np.allclose(test_probs, saved["probs"], atol=1e-4)

    val_key = key[key["split"] == "val"]
    val_probs = softmax_probs(model, dataset, val_key["dataset_index"].to_numpy())

    out = PREDS / f"eeg_{tp}_val.npz"
    np.savez(out, probs=val_probs, labels=val_key["label"].to_numpy(),
             recording=val_key["recording"].to_numpy().astype(str),
             trial_index=val_key["trial_index"].to_numpy())
    print(f"saved {out}  probs={val_probs.shape}")
