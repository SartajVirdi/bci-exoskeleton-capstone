"""
eog_train.py

EOG feature branch (eogfeat): LogisticRegression on eog_features.py features,
shared split key, grid pre-registered in eog_grid.md.

  python eog_train.py --task twist --paradigm MI --split-key --no-test

- Fits every (band, C) of the grid on TRAIN, scores VAL balanced accuracy,
  picks the best (ties: smaller C, then band order), keeps that TRAIN-only fit.
- Saves VAL probs to ../outputs/preds/eogfeat_<task>_<paradigm><_tag>_val.npz
  (probs, labels, recording, trial_index; split-key order), the model to
  ../models/eog_<task>_<paradigm><_tag>.pkl, and the VAL grid to
  ../outputs/eog_runs/eogfeat_<task>_<paradigm><_tag>_grid.json.
- --no-test: test rows are dropped from the key before any file is read.
  Without it, TEST probs are also saved (eogfeat_<task>_<paradigm><_tag>.npz)
  but no test metric is computed or printed; scoring is a separate step.

Features are cached per recording and band in ../outputs/eog_cache/.
"""

import argparse
import json
import pickle
import random
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from eog_features import FEATURE_NAMES, recording_features

BANDS = [(0.5, 10.0), (0.5, 20.0), (0.1, 30.0)]
CS = [0.01, 0.1, 1.0, 10.0]

PROJECT = Path(__file__).resolve().parent.parent
CACHE = PROJECT / "outputs" / "eog_cache"

# Spurious matmul divide/overflow warnings from numpy's macOS Accelerate backend
# inside sklearn; real problems are caught by the finiteness asserts below.
warnings.filterwarnings("ignore", category=RuntimeWarning, module="sklearn")


def band_key(band):
    return f"{band[0]:g}-{band[1]:g}"


def load_features(key, data_dir, bands=BANDS, cache=CACHE):
    """{band: (len(key), 36)} for the key rows, in key order."""
    F = {b: np.empty((len(key), len(FEATURE_NAMES))) for b in bands}
    n_rec = key["recording"].nunique()
    for n, (rec, g) in enumerate(key.groupby("recording", sort=False)):
        t = g["trial_index"].to_numpy()
        path = cache / f"eog_{rec}.npz" if cache else None
        if path is not None and path.exists():
            c = np.load(path)
            assert np.array_equal(c["trial_index"], t), rec
            feats = {b: c[band_key(b)] for b in bands}
            src = "cache"
        else:
            feats, markers = recording_features(Path(data_dir) / f"EOG_{rec}.mat", t, bands)
            assert np.array_equal(markers["pos"][t], g["mrk_pos"]), f"{rec}: mrk.pos differs from split key"
            assert np.array_equal(markers["y"][t], g["label"]), f"{rec}: labels differ from split key"
            if path is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                np.savez(path, trial_index=t, **{band_key(b): feats[b] for b in bands})
            src = "mat"
        for b in bands:
            F[b][g.index] = feats[b]
        print(f"  {n + 1}/{n_rec} {rec} ({src})", flush=True)
    return F


def fit(F, y, C, seed):
    return make_pipeline(
        StandardScaler(),
        LogisticRegression(C=C, class_weight="balanced", max_iter=5000, random_state=seed),
    ).fit(F, y)


def run_grid(F, y, split, seed, bands=BANDS, cs=CS):
    """Fit each (band, C) on train, score val. Returns (best, rows, models)."""
    tr, va = split == "train", split == "val"
    rows, models, scores = [], {}, {}
    for b in bands:
        for C in cs:
            m = fit(F[b][tr], y[tr], C, seed)
            score = balanced_accuracy_score(y[va], m.predict(F[b][va]))
            rows.append(dict(band=band_key(b), C=C, val_balanced_accuracy=float(score)))
            models[(b, C)], scores[(b, C)] = m, score
            print(f"  band {band_key(b):>7} Hz  C={C:<5g} VAL bal acc {score:.4f}", flush=True)
    # highest val bal acc; ties -> smaller C, then band order
    best = max(scores, key=lambda k: (round(scores[k], 10), -cs.index(k[1]), -bands.index(k[0])))
    return best, rows, models


def save_preds(path, probs, labels, key_rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, probs=probs.astype(np.float32), labels=labels,
             recording=key_rows["recording"].to_numpy().astype(str),
             trial_index=key_rows["trial_index"].to_numpy())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True, choices=["multigrasp", "twist", "reaching"])
    parser.add_argument("--paradigm", required=True, choices=["MI", "realMove"])
    parser.add_argument("--split-key", action="store_true",
                        help="use the shared split in ../splits/<task>_<paradigm>.csv (required)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--tag", default="", help="suffix for preds / model names")
    parser.add_argument("--no-test", action="store_true",
                        help="drop test rows before reading any file; save val probs only")
    parser.add_argument("--data-dir", default=str(PROJECT / "data_eog" / "EOG_ConvertedData"))
    args = parser.parse_args()
    if not args.split_key:
        parser.error("the EOG branch only supports --split-key")

    random.seed(args.seed)
    np.random.seed(args.seed)
    tp = f"{args.task}_{args.paradigm}"
    suffix = f"_{args.tag}" if args.tag else ""

    key = pd.read_csv(PROJECT / "splits" / f"{tp}.csv")
    if args.no_test:
        key = key[key["split"] != "test"].reset_index(drop=True)
    names = (key[["label", "class_name"]].drop_duplicates()
             .sort_values("label")["class_name"].tolist())
    print(f"{tp}: {len(key)} trials, {key['recording'].nunique()} recordings, "
          f"splits {key['split'].value_counts().to_dict()}, classes {names}")

    t0 = time.time()
    F = load_features(key, args.data_dir)
    print(f"features: {len(FEATURE_NAMES)} per trial, {time.time() - t0:.0f} s")

    y = key["label"].to_numpy()
    split = key["split"].to_numpy()
    best, rows, models = run_grid(F, y, split, args.seed)
    band, C = best
    model = models[best]
    print(f"selected on VAL: band {band_key(band)} Hz, C={C:g}")

    va = split == "val"
    val_probs = model.predict_proba(F[band][va])
    assert np.isfinite(val_probs).all()
    assert list(model.classes_) == list(range(len(names)))
    val_pred = val_probs.argmax(axis=1)
    print(f"VAL balanced accuracy: {balanced_accuracy_score(y[va], val_pred):.4f}")
    print(f"VAL confusion matrix ({'/'.join(names)}):\n{confusion_matrix(y[va], val_pred)}")

    preds = PROJECT / "outputs" / "preds"
    save_preds(preds / f"eogfeat_{tp}{suffix}_val.npz", val_probs, y[va], key[va])
    print("saved", preds / f"eogfeat_{tp}{suffix}_val.npz")

    if not args.no_test:
        te = split == "test"
        test_probs = model.predict_proba(F[band][te])
        assert np.isfinite(test_probs).all()
        save_preds(preds / f"eogfeat_{tp}{suffix}.npz", test_probs, y[te], key[te])
        print("saved", preds / f"eogfeat_{tp}{suffix}.npz", "(test probs; not scored here)")

    model_path = PROJECT / "models" / f"eog_{tp}{suffix}.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(dict(model=model, band=band, C=C, classes=names,
                         features=FEATURE_NAMES, seed=args.seed), f)
    runs = PROJECT / "outputs" / "eog_runs"
    runs.mkdir(parents=True, exist_ok=True)
    with open(runs / f"eogfeat_{tp}{suffix}_grid.json", "w") as f:
        json.dump(dict(task=args.task, paradigm=args.paradigm, classes=names,
                       selected=dict(band=band_key(band), C=C), grid=rows,
                       no_test=args.no_test, seed=args.seed), f, indent=2)
    print("saved", model_path, "and", runs / f"eogfeat_{tp}{suffix}_grid.json")


if __name__ == "__main__":
    main()
