"""
compare_noref.py  (code/venv/bin/python)  -- analysis only, after run_fusion_noref.sh.

TEST balanced accuracy, 7-channel (frozen) vs 6-channel (noref), for every branch and both
fusions, with 95% CIs and the paired difference noref - 7ch.
  - branches: frozen outputs/preds/* vs fusion_sandbox/fusion/preds/* (EEG/EOG files identical)
  - 4-branch: hierarchical fusion, weights from fusion_final.json / fusion_final_noref.json,
    full test set
  - 5-branch: weights from fusion_final_eog.json / fusion_final_eog_noref.json, on the trials
    with EOG predictions (reaching MI: session1_sub3_reaching_MI excluded, as in the frozen run);
    eog_feat on the same subset
Bootstrap: percentile, B=2000, seed 42, resampling test RECORDINGS (as fusion_final.py);
noref and 7ch scored on the same resamples (paired).
Every point estimate is asserted equal to the value stored in the corresponding json.
Also collects, per condition, the re-run paired CIs: 4-branch minus VAL-best branch
(fusion_final*.json, recordings), 5 minus 4 (fusion_final_eog_test*.json, recordings and
subjects), and the calibration ablation (fusion_ablation*.json).
Writes outputs/emg_noref/compare_noref.json and compare_noref.md.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score

PROJECT = Path(__file__).resolve().parents[3]
BASE = PROJECT / "outputs/emg_noref"
SANDBOX = BASE / "fusion_sandbox/fusion"
sys.path.insert(0, str(SANDBOX))
from fusion_final_eog import hierarchical  # noqa: E402  (verbatim copy)

TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
FILES = {"eeg_cnn": "eeg_{tp}", "eeg_feat": "eegfeat_{tp}", "emg_cnn": "emg_{tp}_final",
         "emg_feat": "emgfeat_{tp}", "eog_feat": "eogfeat_{tp}"}
FOUR = ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat"]
FIVE = FOUR + ["eog_feat"]
N_BOOT, SEED = 2000, 42
COND = {"7ch": dict(preds=PROJECT / "outputs/preds", root=PROJECT / "outputs", suf=""),
        "noref": dict(preds=SANDBOX / "preds", root=BASE, suf="_noref")}


def J(cond, name):
    c = COND[cond]
    return json.load(open(c["root"] / f"{name}{c['suf']}.json"))


def load_test(cond, tp, key):
    P = {}
    for b, pat in FILES.items():
        d = np.load(COND[cond]["preds"] / (pat.format(tp=tp) + ".npz"))
        k = key if b != "eog_feat" else key[key["recording"].isin(set(d["recording"]))]
        assert np.array_equal(d["recording"], k["recording"].to_numpy().astype(str)), (cond, tp, b)
        assert np.array_equal(d["trial_index"], k["trial_index"].to_numpy()), (cond, tp, b)
        P[b] = d["probs"].astype(np.float64)
    return P


def wvec(w, branches, rest):
    d = np.array([w["movement"][b] for b in branches])
    a = (np.array([w["rest"][b] for b in branches]) if rest is not None
         else np.full(len(branches), 1 / len(branches)))
    return a, d


rows, extra = [], {}
for tp in TPS:
    key = pd.read_csv(PROJECT / f"splits/{tp}.csv")
    key = key[key["split"] == "test"].reset_index(drop=True)
    names = (pd.read_csv(PROJECT / f"splits/{tp}.csv")[["label", "class_name"]]
             .drop_duplicates().sort_values("label")["class_name"].tolist())
    rest = names.index("Rest") if "Rest" in names else None
    mov = [i for i in range(len(names)) if i != rest]
    y = key["label"].to_numpy()
    rec = key["recording"].to_numpy().astype(str)

    preds = {}   # (row, cond) -> (mask, pred labels)
    for cond in COND:
        P = load_test(cond, tp, key)
        ff, eog, eogt = J(cond, "fusion_final")[tp], J(cond, "fusion_final_eog")[tp], J(cond, "fusion_final_eog_test")
        eog_recs = set(np.load(COND[cond]["preds"] / f"eogfeat_{tp}.npz")["recording"])
        sub = np.isin(rec, list(eog_recs))
        for b in FOUR:
            preds[(b, cond)] = (np.ones(len(y), bool), P[b].argmax(1))
            assert abs(balanced_accuracy_score(y, P[b].argmax(1)) - ff["test"][b]["balanced_accuracy"]) < 1e-12
        preds[("eog_feat", cond)] = (sub, P["eog_feat"].argmax(1))
        a4, d4 = wvec(ff["weights"], FOUR, rest)
        p4 = hierarchical(P, FOUR, a4, d4, rest, mov).argmax(1)
        assert abs(balanced_accuracy_score(y, p4) - ff["test"]["hier tuned"]["balanced_accuracy"]) < 1e-12
        preds[("4-branch fusion", cond)] = (np.ones(len(y), bool), p4)
        P5 = {b: (P[b][sub] if b != "eog_feat" else P[b]) for b in FIVE}
        a5, d5 = wvec(eog["results"]["five-branch"]["weights"], FIVE, rest)
        p5 = hierarchical(P5, FIVE, a5, d5, rest, mov).argmax(1)
        ref5 = eogt["results"][tp]["results"]["five-branch"]["balanced_accuracy"]
        assert abs(balanced_accuracy_score(y[sub], p5) - ref5) < 1e-9, (cond, tp)
        preds[("5-branch fusion", cond)] = (sub, p5)
        extra.setdefault(tp, {})[cond] = dict(
            four_minus_valbest=ff["paired_vs_best_val_branch"],
            four_weights=ff["weights"], five_weights=eog["results"]["five-branch"]["weights"],
            five_minus_four_balacc=dict(point=eogt["results"][tp]["five_minus_four"]["point"]["balanced_accuracy"],
                                        ci95_recording=eogt["results"][tp]["five_minus_four"]["ci95"]["recording"]["balanced_accuracy"],
                                        ci95_subject=eogt["results"][tp]["five_minus_four"]["ci95"]["subject"]["balanced_accuracy"]),
            ablation=J(cond, "fusion_ablation")[tp])

    for row in ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat", "eog_feat", "4-branch fusion", "5-branch fusion"]:
        m7, p7 = preds[(row, "7ch")]
        mn, pn = preds[(row, "noref")]
        assert np.array_equal(m7, mn)
        yy, rr = y[m7], rec[m7]
        recs = np.unique(rr)
        idx_of = {r: np.where(rr == r)[0] for r in recs}
        rng = np.random.default_rng(SEED)
        b7, bn = np.empty(N_BOOT), np.empty(N_BOOT)
        for i in range(N_BOOT):
            idx = np.concatenate([idx_of[r] for r in rng.choice(recs, size=len(recs))])
            b7[i] = balanced_accuracy_score(yy[idx], p7[idx])
            bn[i] = balanced_accuracy_score(yy[idx], pn[idx])
        s7, sn = balanced_accuracy_score(yy, p7), balanced_accuracy_score(yy, pn)
        rows.append(dict(tp=tp, row=row, n_test=int(m7.sum()), n_recordings=int(len(recs)),
                         balacc_7ch=s7, ci95_7ch=list(np.percentile(b7, [2.5, 97.5])),
                         balacc_noref=sn, ci95_noref=list(np.percentile(bn, [2.5, 97.5])),
                         diff=sn - s7, diff_ci95=list(np.percentile(bn - b7, [2.5, 97.5])),
                         identical_predictions=bool(np.array_equal(p7, pn))))
    print(tp, "done", flush=True)

(BASE / "compare_noref.json").write_text(json.dumps(dict(rows=rows, extra=extra), indent=2, default=float))
f = lambda c: f"[{c[0]:.3f}, {c[1]:.3f}]"
fd = lambda c: f"[{c[0]:+.3f}, {c[1]:+.3f}]"
L = ["# TEST balanced accuracy: 7-channel (frozen) vs 6-channel (noref)\n",
     f"95% CIs: percentile bootstrap over test recordings, B={N_BOOT}, seed {SEED}; "
     "noref - 7ch is paired (same resamples).\n"]
for tp in TPS:
    L += [f"\n## {tp}\n", "| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |",
          "|---|---|---|---|---|"]
    for r in [r for r in rows if r["tp"] == tp]:
        L.append(f"| {r['row']} | {r['n_test']} | {r['balacc_7ch']:.3f} {f(r['ci95_7ch'])} | "
                 f"{r['balacc_noref']:.3f} {f(r['ci95_noref'])} | {r['diff']:+.3f} {fd(r['diff_ci95'])}"
                 + (" (identical preds)" if r["identical_predictions"] else "") + " |")
    L.append("\n| paired comparison (re-run fusion code) | 7ch | noref |\n|---|---|---|")
    e = extra[tp]
    for lab, g in [("4-branch - VAL-best branch [CI rec]",
                    lambda c: f"vs {e[c]['four_minus_valbest']['vs']}: {e[c]['four_minus_valbest']['mean']:+.3f} "
                              f"{fd(e[c]['four_minus_valbest']['ci95'])}"),
                   ("5-branch - 4-branch [CI rec]",
                    lambda c: f"{e[c]['five_minus_four_balacc']['point']:+.3f} {fd(e[c]['five_minus_four_balacc']['ci95_recording'])}"),
                   ("5-branch - 4-branch [CI subj]",
                    lambda c: f"{e[c]['five_minus_four_balacc']['point']:+.3f} {fd(e[c]['five_minus_four_balacc']['ci95_subject'])}")]:
        L.append(f"| {lab} | {g('7ch')} | {g('noref')} |")
(BASE / "compare_noref.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
