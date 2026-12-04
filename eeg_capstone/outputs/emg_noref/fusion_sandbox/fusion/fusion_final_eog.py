"""
fusion_final_eog.py

VAL-only comparison of the four-branch fusion (as in fusion_final.py) with a
five-branch fusion that adds the EOG feature branch:
  eeg_cnn  : preds/eeg_<tp>_val.npz
  eeg_feat : preds/eegfeat_<tp>_val.npz
  emg_cnn  : preds/emg_<tp>_final_val.npz
  emg_feat : preds/emgfeat_<tp>_val.npz
  eog_feat : preds/eogfeat_<tp>_val.npz          (five-branch only)

Same hierarchical fusion and the same two-stage VAL tuning as fusion_final.py
(simplex grid step 0.1; stage 1: movement weights d maximize VAL
within-movement accuracy; stage 2: Rest weights a maximize VAL balanced
accuracy; ties -> closest to uniform). No test file is read.

The four-branch weights and VAL balanced accuracy are asserted equal to the
frozen ones in fusion_final.json (only its "weights" and "val" fields are read).

Metrics (VAL): balanced accuracy, macro-F1, within-movement balanced accuracy
(non-Rest trials, argmax over movement columns), ROC AUC of P(Rest).
Writes fusion_final_eog.json and fusion_final_eog.md next to this script.
Usage (EEG venv): python fusion_final_eog.py
"""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                             f1_score, roc_auc_score)

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
SPLITS = HERE.parent / "splits"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
ALL = {"eeg_cnn": "eeg_{tp}_val", "eeg_feat": "eegfeat_{tp}_val",
       "emg_cnn": "emg_{tp}_final_val", "emg_feat": "emgfeat_{tp}_val",
       "eog_feat": "eogfeat_{tp}_val"}
SETS = {"four-branch": ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat"],
        "five-branch": ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat", "eog_feat"]}
STEP = 10


def simplex(n, step=STEP):
    for c in itertools.product(range(step + 1), repeat=n - 1):
        if sum(c) <= step:
            yield np.array(list(c) + [step - sum(c)]) / step


def load_val(tp):
    key = pd.read_csv(SPLITS / f"{tp}.csv")
    key = key[key["split"] == "val"]
    P = {}
    for b, pat in ALL.items():
        d = np.load(PREDS / (pat.format(tp=tp) + ".npz"))
        assert np.array_equal(d["recording"], key["recording"].to_numpy().astype(str)), (tp, b)
        assert np.array_equal(d["trial_index"], key["trial_index"].to_numpy()), (tp, b)
        assert np.array_equal(d["labels"], key["label"].to_numpy()), (tp, b)
        P[b] = d["probs"].astype(np.float64)
    return P, key["label"].to_numpy()


def hierarchical(P, branches, a, d, rest, mov):
    q = sum(w * P[b][:, mov] / P[b][:, mov].sum(axis=1, keepdims=True)
            for w, b in zip(d, branches))
    out = np.zeros((len(q), len(mov) + (rest is not None)))
    if rest is None:
        out[:, mov] = q
    else:
        p_rest = sum(w * P[b][:, rest] for w, b in zip(a, branches))
        out[:, mov] = (1 - p_rest)[:, None] * q
        out[:, rest] = p_rest
    return out


def within_movement(y, probs, mov, balanced=False):
    m = np.isin(y, mov)
    pred = np.array(mov)[probs[m][:, mov].argmax(axis=1)]
    return (balanced_accuracy_score if balanced else accuracy_score)(y[m], pred)


def tune(P, branches, y, rest, mov):
    """Identical rule to fusion_final.tune, for any branch list."""
    uniform = np.full(len(branches), 1 / len(branches))
    pick = lambda scores: max(scores, key=lambda t: (round(t[0], 10), -np.abs(t[1] - uniform).sum()))[1]
    d = pick([(within_movement(y, hierarchical(P, branches, uniform, w, rest, mov), mov), w)
              for w in simplex(len(branches))])
    a = uniform
    if rest is not None:
        a = pick([(balanced_accuracy_score(y, hierarchical(P, branches, w, d, rest, mov).argmax(axis=1)), w)
                  for w in simplex(len(branches))])
    return a, d


def metrics(y, probs, rest, mov):
    pred = probs.argmax(axis=1)
    return dict(balanced_accuracy=balanced_accuracy_score(y, pred),
                macro_f1=f1_score(y, pred, average="macro"),
                within_movement_balanced_accuracy=within_movement(y, probs, mov, balanced=True),
                rest_auc=None if rest is None else roc_auc_score((y == rest).astype(int), probs[:, rest]))


def main():
    frozen = json.load(open(HERE / "fusion_final.json"))
    results = {}
    lines = ["# Four- vs five-branch fusion (VAL only; weights tuned on VAL, so optimistic)\n",
             "No test predictions were read. Within-movement = balanced accuracy on non-Rest "
             "trials, argmax over movement classes.\n"]
    for tp in TPS:
        P, y = load_val(tp)
        names = (pd.read_csv(SPLITS / f"{tp}.csv")[["label", "class_name"]]
                 .drop_duplicates().sort_values("label")["class_name"].tolist())
        rest = names.index("Rest") if "Rest" in names else None
        mov = [i for i in range(len(names)) if i != rest]

        res = {}
        for s, branches in SETS.items():
            a, d = tune(P, branches, y, rest, mov)
            r = metrics(y, hierarchical(P, branches, a, d, rest, mov), rest, mov)
            r["weights"] = dict(rest=dict(zip(branches, a.round(2).tolist())) if rest is not None else None,
                                movement=dict(zip(branches, d.round(2).tolist())))
            res[s] = r
        for b in ALL:  # single branches for reference
            res[b] = metrics(y, P[b], rest, mov)

        fw = frozen[tp]["weights"]
        assert res["four-branch"]["weights"]["movement"] == {k: round(v, 2) for k, v in fw["movement"].items()}, tp
        if rest is not None:
            assert res["four-branch"]["weights"]["rest"] == {k: round(v, 2) for k, v in fw["rest"].items()}, tp
        assert abs(res["four-branch"]["balanced_accuracy"]
                   - frozen[tp]["val"]["hier tuned"]["balanced_accuracy"]) < 1e-12, tp
        results[tp] = dict(classes=names, n_val=int(len(y)), results=res)

        f = lambda v: "n/a" if v is None else f"{v:.3f}"
        lines += [f"\n## {tp}  (VAL {len(y)} trials; classes {', '.join(names)})\n",
                  "| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |", "|---|---|---|---|---|"]
        for m, r in res.items():
            lines.append(f"| {m} | {f(r['balanced_accuracy'])} | {f(r['macro_f1'])} | "
                         f"{f(r['within_movement_balanced_accuracy'])} | {f(r['rest_auc'])} |")
        for s in SETS:
            w = res[s]["weights"]
            lines.append(f"\n{s} weights: movement {w['movement']}"
                         + (f"; rest {w['rest']}" if w["rest"] else ""))

    with open(HERE / "fusion_final_eog.json", "w") as fh:
        json.dump(results, fh, indent=2, default=float)
    (HERE / "fusion_final_eog.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
