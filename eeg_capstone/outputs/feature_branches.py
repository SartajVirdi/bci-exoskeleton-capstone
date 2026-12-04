"""
feature_branches.py

Step 5 feature branches (no deep training), all trials of the shared split key.

  emgfeat : EMG RMS/MAV/WL/ZC per channel (28 features) after 20-450 Hz
            band-pass + 50 Hz notch on the continuous signal (variant c)
  eegfeat : EEG mu (8-13 Hz) / beta (13-30 Hz) log10 Welch power per channel
            (120 features), raw continuous signal

Features are z-scored per recording (mean/std over that recording's trials,
no labels), then LogisticRegression (lbfgs, max_iter=5000) is fit on TRAIN
only. Val and test probs are saved to
  preds/{emgfeat,eegfeat}_<task>_<paradigm>{_val,}.npz
with recording + trial_index keys in split-key order. Nothing is selected
on test. Features are cached in diag_cache/final_<branch>_<tp>.npz.

Usage (EEG venv): python feature_branches.py [--tp twist_MI ...]
"""

import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score

from diag_twist_features import (EEG_DATA, EMG_DATA, WIN, _load_continuous_signal,
                                 _load_mat_any, eeg_bandpower, emg_features,
                                 emg_filter, zscore_per_recording)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
PREDS = HERE / "preds"
CACHE = HERE / "diag_cache"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]


def extract(branch, tp, key):
    cache = CACHE / f"final_{branch}_{tp}.npz"
    if cache.exists():
        F = np.load(cache)["F"]
        assert len(F) == len(key)
        return F
    F = [None] * len(key)
    n_rec = key["recording"].nunique()
    for n, (rec, g) in enumerate(key.groupby("recording", sort=False)):
        print(f"  {branch} {tp}: {n + 1}/{n_rec} {rec}", flush=True)
        if branch == "emgfeat":
            x = emg_filter(_load_continuous_signal(
                _load_mat_any(EMG_DATA / f"EMG_{rec}.mat")).astype(np.float64))
            feat = emg_features
        else:
            mat = loadmat(EEG_DATA / f"EEG_{rec}.mat",
                          variable_names=[f"ch{i}" for i in range(1, 61)])
            x = np.vstack([mat[f"ch{i}"].squeeze() for i in range(1, 61)]).astype(np.float64)
            feat = eeg_bandpower
        for row, p in zip(g.index, g["mrk_pos"]):
            F[row] = feat(x[:, p:p + WIN])
    F = np.vstack(F)
    assert np.isfinite(F).all(), f"{branch} {tp}: non-finite features"
    CACHE.mkdir(exist_ok=True)
    np.savez(cache, F=F)
    return F


def run(branch, tp):
    key = pd.read_csv(PROJECT / "splits" / f"{tp}.csv")
    F = zscore_per_recording(extract(branch, tp, key), key["recording"].to_numpy())
    y = key["label"].to_numpy()
    s = key["split"].to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # spurious macOS matmul warnings
        clf = LogisticRegression(max_iter=5000).fit(F[s == "train"], y[s == "train"])
    assert list(clf.classes_) == list(range(y.max() + 1))
    for split, suffix in [("val", "_val"), ("test", "")]:
        m = s == split
        probs = clf.predict_proba(F[m]).astype(np.float32)
        np.savez(PREDS / f"{branch}_{tp}{suffix}.npz", probs=probs, labels=y[m],
                 recording=key.loc[m, "recording"].to_numpy().astype(str),
                 trial_index=key.loc[m, "trial_index"].to_numpy())
    m = s == "val"
    val_bal = balanced_accuracy_score(y[m], clf.predict(F[m]))
    print(f"{branch} {tp}: n_iter={clf.n_iter_[0]}  VAL bal acc {val_bal:.4f}  "
          f"saved val + test probs", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tp", nargs="+", default=TPS)
    parser.add_argument("--branch", nargs="+", default=["emgfeat", "eegfeat"])
    args = parser.parse_args()
    PREDS.mkdir(exist_ok=True)
    for tp in args.tp:
        for branch in args.branch:
            run(branch, tp)


if __name__ == "__main__":
    main()
