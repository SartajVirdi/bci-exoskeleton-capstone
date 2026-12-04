"""
fusion_final_extra.py

Analysis only, on the frozen Step 5 results. No training, no re-tuning:
the hierarchical weights are read from fusion_final.json, and nothing here
selects anything on test.

Per task:
  1. 95% bootstrap CIs (B=2000, seed 42) for every method's balanced
     accuracy and for the paired difference (hier tuned - val-best branch),
     resampling test RECORDINGS (as in fusion_final.py) and test SUBJECTS
     (cluster bootstrap, subject IDs from the split CSV).
  2. Within-movement BALANCED accuracy (Rest trials excluded, argmax over
     movement columns); test class distribution; majority-class baseline.
  3. Predicted-class counts on test for each branch.
  4. Test ROC AUC of each branch's P(Rest) for Rest vs movement (tasks with Rest).

Writes fusion_final_extra.md. Usage (EEG venv): python fusion_final_extra.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, roc_auc_score

import fusion_final as ff

HERE = Path(__file__).resolve().parent


def bootstrap(y, preds, groups):
    """Same procedure as fusion_final.bootstrap, with arbitrary cluster labels."""
    rng = np.random.default_rng(ff.SEED)
    units = np.unique(groups)
    idx_of = {u: np.where(groups == u)[0] for u in units}
    scores = {m: np.empty(ff.N_BOOT) for m in preds}
    for i in range(ff.N_BOOT):
        idx = np.concatenate([idx_of[u] for u in rng.choice(units, size=len(units))])
        for m, p in preds.items():
            scores[m][i] = balanced_accuracy_score(y[idx], p[idx])
    return scores


def ci(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return f"[{lo:.3f}, {hi:.3f}]"


def within_movement_bal(y, probs, mov):
    m = np.isin(y, mov)
    return balanced_accuracy_score(y[m], np.array(mov)[probs[m][:, mov].argmax(axis=1)])


def main():
    frozen = json.load(open(HERE / "fusion_final.json"))
    lines = ["# Final fusion: extra analysis (frozen weights, no re-tuning)\n",
             "CIs: 95% bootstrap, B=2000, seed 42. 'rec' resamples test recordings, "
             "'subj' resamples test subjects (cluster bootstrap).\n"]
    for tp in ff.TPS:
        r = frozen[tp]
        names = r["classes"]
        rest = names.index("Rest") if "Rest" in names else None
        mov = [i for i in range(len(names)) if i != rest]
        w = r["weights"]
        a = np.array(list(w["rest"].values())) if w["rest"] else None
        d = np.array(list(w["movement"].values()))

        P, y, rec = ff.load(tp, "test")
        key = pd.read_csv(ff.SPLITS / f"{tp}.csv")
        subj = key.loc[key["split"] == "test", "subject"].to_numpy()
        probs = ff.methods(P, a, d, rest, mov)
        preds = {m: p.argmax(axis=1) for m, p in probs.items()}

        # sanity: frozen methods reproduce the saved test balanced accuracy
        for m in preds:
            assert np.isclose(balanced_accuracy_score(y, preds[m]),
                              r["test"][m]["balanced_accuracy"]), (tp, m)

        boot_rec = bootstrap(y, preds, rec)
        boot_sub = bootstrap(y, preds, subj)
        best = r["paired_vs_best_val_branch"]["vs"]

        counts = np.bincount(y, minlength=len(names))
        lines += [f"\n## {tp}\n",
                  f"Test: {len(y)} trials, {len(np.unique(rec))} recordings, "
                  f"{len(np.unique(subj))} subjects. Classes: {', '.join(names)}.\n",
                  "Test class distribution: " +
                  ", ".join(f"{c} {n} ({n / len(y):.1%})" for c, n in zip(names, counts)) +
                  f". Majority-class baseline accuracy: {counts.max() / len(y):.3f} "
                  f"({names[counts.argmax()]}); balanced accuracy of that baseline: "
                  f"{1 / len(names):.3f}.\n",
                  "| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |",
                  "|---|---|---|---|---|"]
        for m in probs:
            lines.append(f"| {m} | {balanced_accuracy_score(y, preds[m]):.3f} | "
                         f"{ci(boot_rec[m])} | {ci(boot_sub[m])} | "
                         f"{within_movement_bal(y, probs[m], mov):.3f} |")
        diff = r["test"]["hier tuned"]["balanced_accuracy"] - r["test"][best]["balanced_accuracy"]
        lines.append(f"\nPaired difference, hier tuned - {best} (val-best branch): {diff:+.3f}  "
                     f"rec {ci(boot_rec['hier tuned'] - boot_rec[best])}  "
                     f"subj {ci(boot_sub['hier tuned'] - boot_sub[best])}\n")

        lines += ["Predicted-class counts on test (branches):\n",
                  "| branch | " + " | ".join(names) + " |",
                  "|---|" + "---|" * len(names)]
        lines.append("| true | " + " | ".join(str(n) for n in counts) + " |")
        for b in ff.BRANCHES:
            c = np.bincount(preds[b], minlength=len(names))
            lines.append(f"| {b} | " + " | ".join(str(n) for n in c) + " |")

        if rest is not None:
            is_rest = (y == rest).astype(int)
            lines += ["\nTest ROC AUC of P(Rest), Rest vs movement:\n",
                      "| branch | AUC |", "|---|---|"]
            for b in ff.BRANCHES:
                lines.append(f"| {b} | {roc_auc_score(is_rest, P[b][:, rest]):.3f} |")
        else:
            lines.append("\nNo Rest class: P(Rest) AUC not applicable.")

    text = "\n".join(lines) + "\n"
    (HERE / "fusion_final_extra.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
