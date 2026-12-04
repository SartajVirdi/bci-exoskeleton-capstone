"""
eog_val_report.py

VAL-only report for the EOG feature branch next to the existing branches.
No test file is opened.

Per task: the 12-cell VAL grid and selection (from eog_runs/*_grid.json),
VAL balanced accuracy, VAL confusion matrix and VAL ROC AUC of P(Rest)
(Rest vs movement) for eogfeat and for the existing branches
(eeg_cnn, eeg_feat, emg_cnn, emg_feat; same files as fusion_final.py).
Keys are asserted identical across branches.

Writes eog_val_report.md. Usage (EEG venv): python eog_val_report.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, roc_auc_score

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
BRANCHES = {"eog_feat": "eogfeat_{tp}_val", "eeg_cnn": "eeg_{tp}_val", "eeg_feat": "eegfeat_{tp}_val",
            "emg_cnn": "emg_{tp}_final_val", "emg_feat": "emgfeat_{tp}_val"}


def main():
    lines = ["# EOG feature branch: VAL-only report\n",
             "All numbers are on VAL. No test predictions were produced or opened for EOG.\n"]
    for tp in TPS:
        key = pd.read_csv(HERE.parent / "splits" / f"{tp}.csv")
        names = (key[["label", "class_name"]].drop_duplicates()
                 .sort_values("label")["class_name"].tolist())
        rest = names.index("Rest") if "Rest" in names else None
        val = key[key["split"] == "val"]

        P = {}
        for b, pat in BRANCHES.items():
            d = np.load(PREDS / (pat.format(tp=tp) + ".npz"))
            assert np.array_equal(d["recording"], val["recording"].to_numpy().astype(str)), (tp, b)
            assert np.array_equal(d["trial_index"], val["trial_index"].to_numpy()), (tp, b)
            assert np.array_equal(d["labels"], val["label"].to_numpy()), (tp, b)
            P[b] = d["probs"]
        y = val["label"].to_numpy()

        g = json.load(open(HERE / "eog_runs" / f"eogfeat_{tp}_grid.json"))
        bands = list(dict.fromkeys(r["band"] for r in g["grid"]))
        cs = list(dict.fromkeys(r["C"] for r in g["grid"]))
        cell = {(r["band"], r["C"]): r["val_balanced_accuracy"] for r in g["grid"]}

        lines += [f"\n## {tp}  (VAL: {len(y)} trials, {val['recording'].nunique()} recordings; "
                  f"classes {', '.join(names)})\n",
                  "VAL balanced accuracy grid (rows band in Hz, columns C):\n",
                  "| band | " + " | ".join(f"C={c:g}" for c in cs) + " |",
                  "|---|" + "---|" * len(cs)]
        for b in bands:
            lines.append(f"| {b} | " + " | ".join(
                f"**{cell[(b, c)]:.3f}**" if (b, c) == (g["selected"]["band"], g["selected"]["C"])
                else f"{cell[(b, c)]:.3f}" for c in cs) + " |")
        lines.append(f"\nSelected: band {g['selected']['band']} Hz, C={g['selected']['C']:g}\n")

        lines += ["| branch | VAL balAcc | VAL P(Rest) AUC |", "|---|---|---|"]
        for b, p in P.items():
            auc = (f"{roc_auc_score((y == rest).astype(int), p[:, rest]):.3f}"
                   if rest is not None else "n/a")
            lines.append(f"| {b} | {balanced_accuracy_score(y, p.argmax(axis=1)):.3f} | {auc} |")
        cm = confusion_matrix(y, P["eog_feat"].argmax(axis=1))
        lines.append(f"\neog_feat VAL confusion matrix (rows true, cols pred; {'/'.join(names)}):\n")
        lines.append("```\n" + np.array2string(cm) + "\n```")

    text = "\n".join(lines) + "\n"
    (HERE / "eog_val_report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
