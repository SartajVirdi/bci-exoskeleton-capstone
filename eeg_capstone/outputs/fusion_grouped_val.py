"""
fusion_grouped_val.py

Step 4b, VAL only (test trials are never loaded or predicted).

twist realMove, three sources of val probabilities:
  EEG     : EEG LMDA-Net v1        preds/eeg_twist_realMove_val.npz
  EMG CNN : EMG LMDA-Net v2        preds/emg_twist_realMove_v2_val.npz
  Feat    : EMG features variant c (RMS/MAV/WL/ZC, 20-450 Hz + 50 Hz notch,
            z-scored per recording) + LogReg trained on TRAIN only.
            Val probs saved to preds/emg_twist_realMove_featlogreg_val.npz

Grouped fusion (Rest decided by EEG + EMG CNN, Left/Right by CNN + features):
  p_rest  = w_r * p_rest_eeg + (1 - w_r) * p_rest_emgcnn
  q_right = w_d * q_cnn + (1 - w_d) * q_feat,  q = P(Right | Left or Right)
  p(Rest) = p_rest, p(Left) = (1 - p_rest)(1 - q_right), p(Right) = (1 - p_rest) q_right
w_r, w_d tuned on val balanced accuracy, grid 0..1 step 0.1
(ties -> closest to (0.5, 0.5)). Tuned numbers are optimistic: tuned and
scored on the same val set.

Usage (EEG venv): python fusion_grouped_val.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix

from diag_twist_features import extract, zscore_per_recording

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
TP = "twist_realMove"
LEFT, RIGHT, REST = 0, 1, 2
GRID = np.round(np.arange(0, 1.0001, 0.1), 1)


def feature_logreg_val_probs():
    key, _, filt = extract(TP, "emg")  # train + val rows only
    F = zscore_per_recording(filt, key["recording"].to_numpy())
    y = key["label"].to_numpy()
    tr = (key["split"] == "train").to_numpy()
    va = (key["split"] == "val").to_numpy()
    clf = LogisticRegression(max_iter=5000).fit(F[tr], y[tr])
    assert list(clf.classes_) == [LEFT, RIGHT, REST]
    probs = clf.predict_proba(F[va]).astype(np.float32)
    out = PREDS / f"emg_{TP}_featlogreg_val.npz"
    np.savez(out, probs=probs, labels=y[va],
             recording=key.loc[va, "recording"].to_numpy().astype(str),
             trial_index=key.loc[va, "trial_index"].to_numpy())
    print("saved", out)
    return np.load(out)


def check_aligned(ref, other, name):
    for k in ["recording", "trial_index", "labels"]:
        assert np.array_equal(ref[k], other[k]), f"{name}: '{k}' differs"


def grouped(p_eeg, p_cnn, p_feat, w_r, w_d):
    q = lambda p: p[:, RIGHT] / (p[:, LEFT] + p[:, RIGHT] + 1e-12)
    p_rest = w_r * p_eeg[:, REST] + (1 - w_r) * p_cnn[:, REST]
    q_right = w_d * q(p_cnn) + (1 - w_d) * q(p_feat)
    return np.stack([(1 - p_rest) * (1 - q_right), (1 - p_rest) * q_right, p_rest], axis=1)


def metrics(y, p):
    pred = p.argmax(axis=1)
    lr = np.isin(y, [LEFT, RIGHT])
    lr_pred = p[lr][:, [LEFT, RIGHT]].argmax(axis=1)
    return dict(bal_acc=balanced_accuracy_score(y, pred),
                lr_2way=accuracy_score(y[lr], lr_pred),
                cm=confusion_matrix(y, pred).tolist())


def main():
    eeg = np.load(PREDS / f"eeg_{TP}_val.npz")
    cnn = np.load(PREDS / f"emg_{TP}_v2_val.npz")
    feat = feature_logreg_val_probs()
    check_aligned(eeg, cnn, "EEG vs EMG CNN")
    check_aligned(eeg, feat, "EEG vs Feat")
    y = eeg["labels"]
    pe, pc, pf = eeg["probs"], cnn["probs"], feat["probs"]

    scores = {(wr, wd): balanced_accuracy_score(y, grouped(pe, pc, pf, wr, wd).argmax(axis=1))
              for wr in GRID for wd in GRID}
    best = max(scores.values())
    ties = [w for w, s in scores.items() if np.isclose(s, best)]
    w_r, w_d = min(ties, key=lambda w: abs(w[0] - 0.5) + abs(w[1] - 0.5))

    methods = {
        "EEG v1": pe,
        "EMG CNN v2": pc,
        "Feat LogReg (c)": pf,
        "Flat equal EEG+CNN": (pe + pc) / 2,
        "Flat equal EEG+CNN+Feat": (pe + pc + pf) / 3,
        "Grouped equal (0.5,0.5)": grouped(pe, pc, pf, 0.5, 0.5),
        f"Grouped tuned ({w_r},{w_d})*": grouped(pe, pc, pf, w_r, w_d),
    }
    res = {m: metrics(y, p) for m, p in methods.items()}

    print(f"\n{TP} VAL: {len(y)} trials, {len(np.unique(eeg['recording']))} recordings")
    print(f"Grid best w_r={w_r}, w_d={w_d} (ties: {len(ties)})")
    print("val bal acc grid (rows w_r, cols w_d):")
    print("      " + " ".join(f"{wd:>5}" for wd in GRID))
    for wr in GRID:
        print(f"{wr:>5} " + " ".join(f"{scores[(wr, wd)]:.3f}" for wd in GRID))
    print(f"\n{'method':<30}{'val balAcc':>11}{'val L/R 2-way':>15}")
    for m, r in res.items():
        print(f"{m:<30}{r['bal_acc']:>11.4f}{r['lr_2way']:>15.4f}")
    print("\nConfusion matrices (rows true, cols pred, Left/Right/Rest):")
    for m, r in res.items():
        print(f"  {m:<30}{r['cm']}")
    print("\n* tuned on val and scored on the same val set -> optimistic")

    with open(HERE / "fusion_grouped_val.json", "w") as f:
        json.dump(dict(w_r=float(w_r), w_d=float(w_d), n_ties=len(ties),
                       grid={f"{a},{b}": float(s) for (a, b), s in scores.items()},
                       val=res), f, indent=2)


if __name__ == "__main__":
    main()
