"""
fusion_eval.py

Late fusion of EEG + EMG softmax probabilities on the shared split key.

Per paradigm, on TEST:
  - EEG alone, EMG alone
  - (a) equal-weight average:  p = 0.5 * p_eeg + 0.5 * p_emg
  - (b) tuned weight:          p = w * p_eeg + (1 - w) * p_emg
        w chosen on VAL balanced accuracy, grid 0..1 step 0.05
        (ties -> w closest to 0.5), then applied to test unchanged.

Metrics: accuracy, macro-F1, balanced accuracy (+ 95% bootstrap CI,
resampling test recordings), confusion matrix, and Left-vs-Right accuracy
on non-Rest trials.

Usage: python fusion_eval.py [--task twist] [--paradigm MI realMove]
Writes fusion_eval_<task>.json next to this script.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             confusion_matrix, f1_score)

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
SPLITS = HERE.parent / "splits"

GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
N_BOOT = 2000
SEED = 42


def load(modality, tp, suffix=""):
    return np.load(PREDS / f"{modality}_{tp}{suffix}.npz")


def check_aligned(a, b, name):
    for k in ["recording", "trial_index", "labels"]:
        assert np.array_equal(a[k], b[k]), f"{name}: EEG/EMG '{k}' differ"


def metrics(y, probs, lr_labels):
    pred = probs.argmax(axis=1)
    lr = np.isin(y, lr_labels)
    # Left vs Right, Rest trials excluded:
    #   binary = argmax over the Left/Right columns only
    #   3class = the 3-class prediction is correct
    lr_pred = np.array(lr_labels)[probs[lr][:, lr_labels].argmax(axis=1)]
    return dict(
        accuracy=accuracy_score(y, pred),
        macro_f1=f1_score(y, pred, average="macro"),
        balanced_accuracy=balanced_accuracy_score(y, pred),
        lr_binary_accuracy=accuracy_score(y[lr], lr_pred),
        lr_3class_accuracy=accuracy_score(y[lr], pred[lr]),
        confusion_matrix=confusion_matrix(y, pred).tolist(),
    )


def bootstrap_bal_acc(y, preds_by_method, recordings):
    """Paired bootstrap over test recordings. Returns {method: array of B scores}."""
    rng = np.random.default_rng(SEED)
    recs = np.unique(recordings)
    idx_of = {r: np.where(recordings == r)[0] for r in recs}
    scores = {m: np.empty(N_BOOT) for m in preds_by_method}
    for b in range(N_BOOT):
        idx = np.concatenate([idx_of[r] for r in rng.choice(recs, size=len(recs))])
        for m, pred in preds_by_method.items():
            scores[m][b] = balanced_accuracy_score(y[idx], pred[idx])
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="twist")
    parser.add_argument("--paradigm", nargs="+", default=["MI", "realMove"])
    args = parser.parse_args()

    results = {}

    for paradigm in args.paradigm:
        tp = f"{args.task}_{paradigm}"
        names = (pd.read_csv(SPLITS / f"{tp}.csv")[["label", "class_name"]]
                   .drop_duplicates().sort_values("label")["class_name"].tolist())
        lr_labels = [names.index("Left"), names.index("Right")]

        eeg_te, emg_te = load("eeg", tp), load("emg", tp)
        eeg_va, emg_va = load("eeg", tp, "_val"), load("emg", tp, "_val")
        check_aligned(eeg_te, emg_te, f"{tp} test")
        check_aligned(eeg_va, emg_va, f"{tp} val")
        assert not set(eeg_te["recording"]) & set(eeg_va["recording"])

        # Tune w on VAL balanced accuracy
        y_va = eeg_va["labels"]
        val_curve = [balanced_accuracy_score(
            y_va, (w * eeg_va["probs"] + (1 - w) * emg_va["probs"]).argmax(axis=1))
            for w in GRID]
        best = max(val_curve)
        ties = [w for w, s in zip(GRID, val_curve) if np.isclose(s, best)]
        w_star = float(min(ties, key=lambda w: abs(w - 0.5)))

        y = eeg_te["labels"]
        probs = {
            "EEG": eeg_te["probs"],
            "EMG": emg_te["probs"],
            "Fusion equal (w=0.50)": 0.5 * eeg_te["probs"] + 0.5 * emg_te["probs"],
            f"Fusion tuned (w={w_star:.2f})": w_star * eeg_te["probs"] + (1 - w_star) * emg_te["probs"],
        }

        res = {m: metrics(y, p, lr_labels) for m, p in probs.items()}
        boot = bootstrap_bal_acc(y, {m: p.argmax(axis=1) for m, p in probs.items()},
                                 eeg_te["recording"])
        for m in probs:
            lo, hi = np.percentile(boot[m], [2.5, 97.5])
            res[m]["balanced_accuracy_ci95"] = [float(lo), float(hi)]

        # Paired difference: each fusion vs the better single modality on test
        single = max(["EEG", "EMG"], key=lambda m: res[m]["balanced_accuracy"])
        diffs = {}
        for m in list(probs)[2:]:
            d = boot[m] - boot[single]
            diffs[f"{m} - {single}"] = dict(
                mean=float(res[m]["balanced_accuracy"] - res[single]["balanced_accuracy"]),
                ci95=[float(x) for x in np.percentile(d, [2.5, 97.5])],
            )

        # Report
        n_rec = len(np.unique(eeg_te["recording"]))
        print("=" * 100)
        print(f"{tp}   test: {len(y)} trials, {n_rec} recordings   val: {len(y_va)} trials   "
              f"classes: {names}")
        print("=" * 100)
        print("VAL balanced accuracy vs w (w = EEG weight):")
        print("  " + "  ".join(f"{w:.2f}:{s:.3f}" for w, s in zip(GRID, val_curve)))
        print(f"  -> w* = {w_star:.2f} (val bal acc {best:.4f})\n")
        print(f"{'method':<24}{'acc':>7}{'macroF1':>9}{'balAcc':>8}{'95% CI (recordings)':>22}"
              f"{'L/R bin':>9}{'L/R 3cl':>9}")
        for m, r in res.items():
            lo, hi = r["balanced_accuracy_ci95"]
            print(f"{m:<24}{r['accuracy']:>7.4f}{r['macro_f1']:>9.4f}{r['balanced_accuracy']:>8.4f}"
                  f"{f'[{lo:.3f}, {hi:.3f}]':>22}{r['lr_binary_accuracy']:>9.4f}{r['lr_3class_accuracy']:>9.4f}")
        print("\nConfusion matrices (rows = true, cols = pred, order " + "/".join(names) + "):")
        for m, r in res.items():
            print(f"  {m:<24}{r['confusion_matrix']}")
        print("\nPaired bootstrap, balanced accuracy difference vs better single modality:")
        for k, v in diffs.items():
            print(f"  {k:<36}{v['mean']:+.4f}  95% CI [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
        print()

        results[tp] = dict(classes=names, w_star=w_star,
                           val_curve=dict(zip(map(float, GRID), map(float, val_curve))),
                           test=res, diff_vs_best_single=diffs,
                           n_test_trials=int(len(y)), n_test_recordings=int(n_rec))

    out = HERE / f"fusion_eval_{args.task}.json"
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print("Saved", out)


if __name__ == "__main__":
    main()
