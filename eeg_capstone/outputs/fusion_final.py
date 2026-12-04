"""
fusion_final.py

Final fusion over four branches per task/paradigm:
  eeg_cnn  : preds/eeg_<tp>{_val,}.npz          (EEG LMDA-Net v1)
  eeg_feat : preds/eegfeat_<tp>{_val,}.npz      (mu/beta band power + LogReg)
  emg_cnn  : preds/emg_<tp>_final{_val,}.npz    (EMG LMDA-Net, v2 recipe)
  emg_feat : preds/emgfeat_<tp>{_val,}.npz      (EMG features variant c + LogReg)

Hierarchical fusion (Rest = class named "Rest", if the task has one):
  p_rest   = sum_b a_b * p_b(Rest)
  q(c)     = sum_b d_b * p_b(c) / sum_{c' != Rest} p_b(c')      c != Rest
  p(c)     = (1 - p_rest) * q(c),  p(Rest) = p_rest
Weights a, d live on the simplex (grid step 0.1, 286 points each) and are
tuned on VAL only, in two stages:
  1. d maximizes VAL within-movement accuracy (non-Rest trials, argmax of q)
  2. a maximizes VAL balanced accuracy of the full prediction, d fixed
Ties -> the point closest to uniform weights. Tasks without Rest skip stage 2.
Weights are then frozen and TEST is scored once.

Also reported: each branch alone, flat equal-weight average of the two CNNs,
flat equal-weight average of all four branches, hierarchical with uniform
weights (untuned).

Metrics (test): accuracy, balanced accuracy (+95% bootstrap CI resampling
test recordings, B=2000, seed 42), macro-F1, within-movement accuracy
(non-Rest trials, argmax over movement columns), confusion matrix.
Paired bootstrap: hierarchical tuned minus the branch that is best on VAL.

Writes fusion_final.json and fusion_final_table.md next to this script.
Usage (EEG venv): python fusion_final.py
"""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             confusion_matrix, f1_score)

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
SPLITS = HERE.parent / "splits"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
BRANCHES = {"eeg_cnn": "eeg_{tp}", "eeg_feat": "eegfeat_{tp}",
            "emg_cnn": "emg_{tp}_final", "emg_feat": "emgfeat_{tp}"}
STEP = 10  # simplex grid step 1/STEP
N_BOOT, SEED = 2000, 42


def simplex(n, step=STEP):
    for c in itertools.product(range(step + 1), repeat=n - 1):
        if sum(c) <= step:
            yield np.array(list(c) + [step - sum(c)]) / step


def load(tp, split):
    """Load all branches for one split; assert identical keys and split-CSV order."""
    key = pd.read_csv(SPLITS / f"{tp}.csv")
    key = key[key["split"] == split]
    out = {}
    for b, pat in BRANCHES.items():
        d = np.load(PREDS / (pat.format(tp=tp) + ("_val" if split == "val" else "") + ".npz"))
        assert np.array_equal(d["recording"], key["recording"].to_numpy().astype(str)), (tp, split, b)
        assert np.array_equal(d["trial_index"], key["trial_index"].to_numpy()), (tp, split, b)
        assert np.array_equal(d["labels"], key["label"].to_numpy()), (tp, split, b)
        out[b] = d["probs"].astype(np.float64)
    return out, key["label"].to_numpy(), key["recording"].to_numpy().astype(str)


def hierarchical(P, a, d, rest, mov):
    q = sum(w * P[b][:, mov] / P[b][:, mov].sum(axis=1, keepdims=True)
            for w, b in zip(d, BRANCHES))
    n = len(next(iter(P.values())))
    out = np.zeros((n, len(mov) + (rest is not None)))
    if rest is None:
        out[:, mov] = q
    else:
        p_rest = sum(w * P[b][:, rest] for w, b in zip(a, BRANCHES))
        out[:, mov] = (1 - p_rest)[:, None] * q
        out[:, rest] = p_rest
    return out


def within_movement(y, probs, mov):
    m = np.isin(y, mov)
    return accuracy_score(y[m], np.array(mov)[probs[m][:, mov].argmax(axis=1)])


def tune(P, y, rest, mov):
    uniform = np.full(len(BRANCHES), 1 / len(BRANCHES))
    pick = lambda scores: max(scores, key=lambda t: (round(t[0], 10), -np.abs(t[1] - uniform).sum()))[1]
    d = pick([(within_movement(y, hierarchical(P, uniform, w, rest, mov), mov), w)
              for w in simplex(len(BRANCHES))])
    a = uniform
    if rest is not None:
        a = pick([(balanced_accuracy_score(y, hierarchical(P, w, d, rest, mov).argmax(axis=1)), w)
                  for w in simplex(len(BRANCHES))])
    return a, d


def metrics(y, probs, mov):
    pred = probs.argmax(axis=1)
    return dict(accuracy=accuracy_score(y, pred),
                balanced_accuracy=balanced_accuracy_score(y, pred),
                macro_f1=f1_score(y, pred, average="macro"),
                within_movement_accuracy=within_movement(y, probs, mov),
                confusion_matrix=confusion_matrix(y, pred).tolist())


def bootstrap(y, preds, recordings):
    rng = np.random.default_rng(SEED)
    recs = np.unique(recordings)
    idx_of = {r: np.where(recordings == r)[0] for r in recs}
    scores = {m: np.empty(N_BOOT) for m in preds}
    for i in range(N_BOOT):
        idx = np.concatenate([idx_of[r] for r in rng.choice(recs, size=len(recs))])
        for m, p in preds.items():
            scores[m][i] = balanced_accuracy_score(y[idx], p[idx])
    return scores


def methods(P, a, d, rest, mov):
    out = {b: P[b] for b in BRANCHES}
    out["flat CNNs (equal)"] = (P["eeg_cnn"] + P["emg_cnn"]) / 2
    out["flat all (equal)"] = sum(P.values()) / len(P)
    u = np.full(len(BRANCHES), 1 / len(BRANCHES))
    out["hier uniform"] = hierarchical(P, u, u, rest, mov)
    out["hier tuned"] = hierarchical(P, a, d, rest, mov)
    return out


def main():
    results, lines = {}, ["# Final fusion (weights tuned on VAL, TEST scored once)\n"]
    for tp in TPS:
        Pv, yv, _ = load(tp, "val")
        Pt, yt, rt = load(tp, "test")
        names = (pd.read_csv(SPLITS / f"{tp}.csv")[["label", "class_name"]]
                 .drop_duplicates().sort_values("label")["class_name"].tolist())
        rest = names.index("Rest") if "Rest" in names else None
        mov = [i for i in range(len(names)) if i != rest]
        print(f"{tp}: classes {names}  Rest = {names[rest] + f' (label {rest})' if rest is not None else 'none'}")

        a, d = tune(Pv, yv, rest, mov)
        val = {m: metrics(yv, p, mov) for m, p in methods(Pv, a, d, rest, mov).items()}
        test_probs = methods(Pt, a, d, rest, mov)
        test = {m: metrics(yt, p, mov) for m, p in test_probs.items()}

        boot = bootstrap(yt, {m: p.argmax(axis=1) for m, p in test_probs.items()}, rt)
        for m in test:
            test[m]["balanced_accuracy_ci95"] = list(np.percentile(boot[m], [2.5, 97.5]))
        best_branch = max(BRANCHES, key=lambda b: val[b]["balanced_accuracy"])  # chosen on VAL
        diff = boot["hier tuned"] - boot[best_branch]
        paired = dict(vs=best_branch,
                      mean=test["hier tuned"]["balanced_accuracy"] - test[best_branch]["balanced_accuracy"],
                      ci95=list(np.percentile(diff, [2.5, 97.5])))

        results[tp] = dict(classes=names, rest=None if rest is None else names[rest],
                           weights=dict(rest=dict(zip(BRANCHES, a.tolist())) if rest is not None else None,
                                        movement=dict(zip(BRANCHES, d.tolist()))),
                           val=val, test=test, paired_vs_best_val_branch=paired,
                           n_test=int(len(yt)), n_test_recordings=int(len(np.unique(rt))))

        lines += [f"\n## {tp}  (classes: {', '.join(names)}; Rest: {results[tp]['rest']}; "
                  f"test {len(yt)} trials / {len(np.unique(rt))} recordings)\n",
                  f"Weights (VAL): rest {np.round(a, 1).tolist() if rest is not None else '-'}, "
                  f"movement {np.round(d, 1).tolist()}  (order {list(BRANCHES)})\n",
                  "| method | val balAcc | test acc | test balAcc [95% CI] | test macro-F1 | test within-movement |",
                  "|---|---|---|---|---|---|"]
        for m, r in test.items():
            lo, hi = r["balanced_accuracy_ci95"]
            lines.append(f"| {m} | {val[m]['balanced_accuracy']:.3f} | {r['accuracy']:.3f} | "
                         f"{r['balanced_accuracy']:.3f} [{lo:.3f}, {hi:.3f}] | {r['macro_f1']:.3f} | "
                         f"{r['within_movement_accuracy']:.3f} |")
        lines.append(f"\nhier tuned - {best_branch} (best on VAL): {paired['mean']:+.3f} "
                     f"[{paired['ci95'][0]:+.3f}, {paired['ci95'][1]:+.3f}]\n")
        lines.append("Confusion matrices (rows true, cols pred):\n")
        lines += [f"- {m}: {r['confusion_matrix']}" for m, r in test.items()]

    with open(HERE / "fusion_final.json", "w") as f:
        json.dump(results, f, indent=2, default=float)
    (HERE / "fusion_final_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
