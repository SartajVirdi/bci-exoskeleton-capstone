"""
fusion_ablation.py

Post-hoc ablations on the frozen Step 5 predictions. Interpretation only:
nothing here changes fusion_final.json / fusion_final_table.md, and no
choice is made on test. Every variant is tuned on VAL only, then TEST is
scored once.

Per task:
  Full       : hierarchical fusion, weights frozen from fusion_final.json
  EEG only   : same two-stage VAL tuning, branches {eeg_cnn, eeg_feat}
  EMG only   : same two-stage VAL tuning, branches {emg_cnn, emg_feat}
  <branch>   : single branch, uncalibrated
  <branch>+b : single branch with a bias b added to its Rest logit
               (movement logits unchanged), b tuned on VAL balanced accuracy
               over -5..5 step 0.1 (ties -> b closest to 0). Tasks without
               Rest: not applicable.

Reported: VAL balanced accuracy, TEST balanced accuracy with 95% CI
resampling test subjects (B=2000, seed 42), and the paired difference
Full - variant (same subject resamples).

Writes fusion_ablation.md. Usage (EEG venv): python fusion_ablation.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score

import fusion_final as ff
from fusion_final_extra import bootstrap, ci

HERE = Path(__file__).resolve().parent
NAMES = list(ff.BRANCHES)
SUBSETS = {"EEG only": ["eeg_cnn", "eeg_feat"], "EMG only": ["emg_cnn", "emg_feat"]}
BIAS_GRID = np.round(np.arange(-5, 5.0001, 0.1), 1)


def embed(w, subset):
    full = np.zeros(len(NAMES))
    full[[NAMES.index(b) for b in subset]] = w
    return full


def tune_subset(P, y, rest, mov, subset):
    """fusion_final.tune restricted to `subset` (zero weight elsewhere)."""
    uniform = np.full(len(subset), 1 / len(subset))
    pick = lambda s: max(s, key=lambda t: (round(t[0], 10), -np.abs(t[1] - uniform).sum()))[1]
    cands = list(ff.simplex(len(subset)))
    d = pick([(ff.within_movement(y, ff.hierarchical(P, embed(uniform, subset), embed(w, subset), rest, mov), mov), w)
              for w in cands])
    a = uniform
    if rest is not None:
        a = pick([(balanced_accuracy_score(y, ff.hierarchical(P, embed(w, subset), embed(d, subset), rest, mov).argmax(axis=1)), w)
                  for w in cands])
    return embed(a, subset), embed(d, subset)


def rest_bias(p, rest, b):
    logit = np.log(np.clip(p, 1e-12, None))
    logit[:, rest] += b
    e = np.exp(logit - logit.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def tune_bias(p, y, rest):
    scores = [(balanced_accuracy_score(y, rest_bias(p, rest, b).argmax(axis=1)), b) for b in BIAS_GRID]
    return max(scores, key=lambda t: (round(t[0], 10), -abs(t[1])))[1]


def main():
    frozen = json.load(open(HERE / "fusion_final.json"))
    lines = ["# Post-hoc ablations (interpretation only; tuned on VAL, TEST scored once each)\n",
             "Main results in fusion_final_table.md are unchanged. CIs: 95% bootstrap over test "
             "subjects, B=2000, seed 42. 'Full - variant' is paired (same resamples).\n"]
    summary = {}
    for tp in ff.TPS:
        r = frozen[tp]
        names = r["classes"]
        rest = names.index("Rest") if "Rest" in names else None
        mov = [i for i in range(len(names)) if i != rest]

        Pv, yv, _ = ff.load(tp, "val")
        Pt, yt, _ = ff.load(tp, "test")
        key = pd.read_csv(ff.SPLITS / f"{tp}.csv")
        subj = key.loc[key["split"] == "test", "subject"].to_numpy()

        a_full = np.array(list(r["weights"]["rest"].values())) if r["weights"]["rest"] else None
        d_full = np.array(list(r["weights"]["movement"].values()))
        variants = {"Full": (ff.hierarchical(Pv, a_full, d_full, rest, mov),
                             ff.hierarchical(Pt, a_full, d_full, rest, mov),
                             f"rest {np.round(a_full, 1).tolist() if a_full is not None else '-'}, "
                             f"move {np.round(d_full, 1).tolist()}")}
        assert np.isclose(balanced_accuracy_score(yt, variants["Full"][1].argmax(axis=1)),
                          r["test"]["hier tuned"]["balanced_accuracy"])

        for name, subset in SUBSETS.items():
            a, d = tune_subset(Pv, yv, rest, mov, subset)
            variants[name] = (ff.hierarchical(Pv, a, d, rest, mov), ff.hierarchical(Pt, a, d, rest, mov),
                              f"rest {np.round(a, 1).tolist() if rest is not None else '-'}, "
                              f"move {np.round(d, 1).tolist()}")
        for b in NAMES:
            variants[b] = (Pv[b], Pt[b], "uncalibrated")
            if rest is not None:
                bias = tune_bias(Pv[b], yv, rest)
                variants[f"{b} + Rest bias"] = (rest_bias(Pv[b], rest, bias), rest_bias(Pt[b], rest, bias),
                                                f"b = {bias:+.1f}")

        preds = {m: v[1].argmax(axis=1) for m, v in variants.items()}
        boot = bootstrap(yt, preds, subj)

        lines += [f"\n## {tp}  (test {len(yt)} trials, {len(np.unique(subj))} subjects; "
                  f"Rest: {'yes' if rest is not None else 'none'})\n",
                  "| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |",
                  "|---|---|---|---|---|"]
        summary[tp] = {}
        for m, (pv, pt, setting) in variants.items():
            val_bal = balanced_accuracy_score(yv, pv.argmax(axis=1))
            test_bal = balanced_accuracy_score(yt, preds[m])
            diff = "—" if m == "Full" else (
                f"{variants_diff(boot, m, yt, preds):+.3f} {ci(boot['Full'] - boot[m])}")
            lines.append(f"| {m} | {setting} | {val_bal:.3f} | {test_bal:.3f} {ci(boot[m])} | {diff} |")
            summary[tp][m] = dict(setting=setting, val_balanced_accuracy=val_bal,
                                  test_balanced_accuracy=test_bal,
                                  test_ci95_subjects=list(np.percentile(boot[m], [2.5, 97.5])),
                                  full_minus_variant_ci95_subjects=None if m == "Full" else
                                  list(np.percentile(boot["Full"] - boot[m], [2.5, 97.5])))
        if rest is None:
            lines.append("\nNo Rest class: Rest-bias calibration not applicable.")

    text = "\n".join(lines) + "\n"
    (HERE / "fusion_ablation.md").write_text(text)
    with open(HERE / "fusion_ablation.json", "w") as f:
        json.dump(summary, f, indent=2, default=float)
    print(text)


def variants_diff(boot, m, y, preds):
    return balanced_accuracy_score(y, preds["Full"]) - balanced_accuracy_score(y, preds[m])


if __name__ == "__main__":
    main()
