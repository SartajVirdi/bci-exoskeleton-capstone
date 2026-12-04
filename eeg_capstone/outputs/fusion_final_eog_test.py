"""
fusion_final_eog_test.py

TEST scoring of the EOG extension with everything frozen:
  - EOG model: models/eog_<tp>.pkl (TRAIN fit, band/C chosen on VAL),
    test probs in preds/eogfeat_<tp>.npz (eog_predict_test.py)
  - fusion weights: the four-branch and five-branch weights tuned on VAL in
    fusion_final_eog.json (four-branch == fusion_final.json, asserted)
No retuning. fusion_final.py and its outputs are not touched.

Methods: (a) eog_feat alone, (b) four-branch hierarchical fusion,
(c) five-branch hierarchical fusion.
Metrics: balanced accuracy, macro-F1, within-movement balanced accuracy
(non-Rest trials, argmax over movement columns), ROC AUC of P(Rest).
95% bootstrap CIs (percentile, B=2000, seed 42) resampling recordings and,
separately, subjects; paired bootstrap of five-branch minus four-branch on the
same resamples.

reaching MI: session1_sub3_reaching_MI has no EOG predictions (damaged source
file), so all rows use the remaining test trials, with the four-branch fusion
recomputed on that subset with its frozen weights. The full-set four-branch
result in fusion_final.json is unchanged.

Writes fusion_final_eog_test.md and .json next to this script.
  python fusion_final_eog_test.py               # TEST (run once)
  python fusion_final_eog_test.py --split val   # code check on VAL -> --out-dir
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score

from fusion_final_eog import ALL, SETS, hierarchical

HERE = Path(__file__).resolve().parent
PREDS = HERE / "preds"
SPLITS = HERE.parent / "splits"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
NO_EOG = {"session1_sub3_reaching_MI"}
N_BOOT, SEED = 2000, 42
METRICS = ["balanced_accuracy", "macro_f1", "within_movement_balanced_accuracy", "rest_auc"]


def load(tp, split):
    """All five branches on the trials that have EOG predictions, in split-key order."""
    key = pd.read_csv(SPLITS / f"{tp}.csv")
    key = key[key["split"] == split].reset_index(drop=True)
    # ALL patterns end in "_val"; the test files have the same name without it
    path = lambda b: PREDS / (ALL[b].format(tp=tp).removesuffix("" if split == "val" else "_val") + ".npz")
    eog = np.load(path("eog_feat"))
    keep = key["recording"].isin(set(eog["recording"])).to_numpy()
    dropped = sorted(set(key["recording"][~keep]))
    assert set(dropped) <= NO_EOG, (tp, dropped)
    full_key, key = key, key[keep].reset_index(drop=True)
    P, P_full = {}, {}
    for b in ALL:
        d = np.load(path(b))
        k = key if b == "eog_feat" else full_key
        assert np.array_equal(d["recording"], k["recording"].to_numpy().astype(str)), (tp, b)
        assert np.array_equal(d["trial_index"], k["trial_index"].to_numpy()), (tp, b)
        assert np.array_equal(d["labels"], k["label"].to_numpy()), (tp, b)
        p = d["probs"].astype(np.float64)
        P[b] = p if b == "eog_feat" else p[keep]
        if b != "eog_feat":
            P_full[b] = p
    return P, key, P_full, full_key, dropped


# fast metrics for the bootstrap (checked against sklearn on the full set)
def bal_acc(y, pred):
    return np.mean([np.mean(pred[y == c] == c) for c in np.unique(y)])


def macro_f1(y, pred):
    labs = np.union1d(y, pred)
    return np.mean([2 * np.sum((y == c) & (pred == c))
                    / (np.sum(y == c) + np.sum(pred == c)) for c in labs])


def auc(pos, score):
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    return (rankdata(score)[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def all_metrics(y, probs, rest, mov):
    pred = probs.argmax(axis=1)
    m = np.isin(y, mov)
    wm = np.array(mov)[probs[m][:, mov].argmax(axis=1)]
    return dict(balanced_accuracy=bal_acc(y, pred), macro_f1=macro_f1(y, pred),
                within_movement_balanced_accuracy=bal_acc(y[m], wm),
                rest_auc=None if rest is None else auc(y == rest, probs[:, rest]))


def check_fast(y, probs, rest, mov):
    pred = probs.argmax(axis=1)
    r = all_metrics(y, probs, rest, mov)
    assert abs(r["balanced_accuracy"] - balanced_accuracy_score(y, pred)) < 1e-12
    assert abs(r["macro_f1"] - f1_score(y, pred, average="macro")) < 1e-12
    if rest is not None:
        assert abs(r["rest_auc"] - roc_auc_score((y == rest).astype(int), probs[:, rest])) < 1e-12


def bootstrap(y, probs, clusters, rest, mov):
    """{method: {metric: array(N_BOOT)}} with the same resamples for every method."""
    rng = np.random.default_rng(SEED)
    ids = np.unique(clusters)
    idx_of = {c: np.where(clusters == c)[0] for c in ids}
    out = {m: {k: np.empty(N_BOOT) for k in METRICS} for m in probs}
    for i in range(N_BOOT):
        idx = np.concatenate([idx_of[c] for c in rng.choice(ids, size=len(ids))])
        for m, p in probs.items():
            r = all_metrics(y[idx], p[idx], rest, mov)
            for k in METRICS:
                out[m][k][i] = np.nan if r[k] is None else r[k]
    return out


def ci(a):
    return None if np.all(np.isnan(a)) else [float(v) for v in np.nanpercentile(a, [2.5, 97.5])]


def weights(saved, branches, rest):
    d = np.array([saved["movement"][b] for b in branches])
    a = (np.array([saved["rest"][b] for b in branches]) if rest is not None
         else np.full(len(branches), 1 / len(branches)))
    return a, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "val"])
    ap.add_argument("--out-dir", default=str(HERE))
    args = ap.parse_args()
    assert args.split == "val" or Path(args.out_dir) == HERE

    tuned = json.load(open(HERE / "fusion_final_eog.json"))
    frozen = json.load(open(HERE / "fusion_final.json"))
    results = {}
    lines = [f"# EOG extension: {args.split.upper()} scoring with frozen VAL weights\n",
             "Methods: eog_feat alone, four-branch and five-branch hierarchical fusion. "
             f"95% CIs: percentile bootstrap, B={N_BOOT}, seed {SEED}, resampling recordings "
             "(rec) or subjects (subj). Paired: five-branch minus four-branch on the same resamples.\n"]
    for tp in TPS:
        P, key, P_full, full_key, dropped = load(tp, args.split)
        names = (pd.read_csv(SPLITS / f"{tp}.csv")[["label", "class_name"]]
                 .drop_duplicates().sort_values("label")["class_name"].tolist())
        rest = names.index("Rest") if "Rest" in names else None
        mov = [i for i in range(len(names)) if i != rest]
        y = key["label"].to_numpy()

        W = {s: weights(tuned[tp]["results"][s]["weights"], br, rest) for s, br in SETS.items()}
        fw = frozen[tp]["weights"]
        assert np.allclose(W["four-branch"][1], [fw["movement"][b] for b in SETS["four-branch"]]), tp
        if rest is not None:
            assert np.allclose(W["four-branch"][0], [fw["rest"][b] for b in SETS["four-branch"]]), tp

        probs = {"eog_feat": P["eog_feat"]}
        for s, br in SETS.items():
            probs[s] = hierarchical(P, br, *W[s], rest, mov)
        for p in probs.values():
            check_fast(y, p, rest, mov)

        # four-branch on the full split (all recordings) must reproduce the frozen result
        four_full = hierarchical(P_full, SETS["four-branch"], *W["four-branch"], rest, mov)
        ref = frozen[tp][args.split]["hier tuned"]["balanced_accuracy"]
        four_full_ba = balanced_accuracy_score(full_key["label"], four_full.argmax(axis=1))
        assert abs(four_full_ba - ref) < 1e-12, (tp, four_full_ba, ref)

        point = {m: all_metrics(y, p, rest, mov) for m, p in probs.items()}
        levels = {"recording": key["recording"].to_numpy().astype(str),
                  "subject": key["subject"].to_numpy()}
        res = {m: dict(point[m], ci95={}) for m in probs}
        paired = {}
        for lvl, cl in levels.items():
            boot = bootstrap(y, probs, cl, rest, mov)
            for m in probs:
                res[m]["ci95"][lvl] = {k: ci(boot[m][k]) for k in METRICS}
            paired[lvl] = {k: ci(boot["five-branch"][k] - boot["four-branch"][k]) for k in METRICS}
        diff = {k: (None if point["five-branch"][k] is None
                    else point["five-branch"][k] - point["four-branch"][k]) for k in METRICS}

        results[tp] = dict(classes=names, n_trials=int(len(y)),
                           n_recordings=int(key["recording"].nunique()),
                           n_subjects=int(key["subject"].nunique()),
                           excluded_recordings=dropped,
                           four_branch_full_set_balanced_accuracy=float(four_full_ba),
                           weights={s: tuned[tp]["results"][s]["weights"] for s in SETS},
                           results=res, five_minus_four=dict(point=diff, ci95=paired))

        f = lambda v: "n/a" if v is None else f"{v:.3f}"
        fci = lambda c: "n/a" if c is None else f"[{c[0]:.3f}, {c[1]:.3f}]"
        fd = lambda v: "n/a" if v is None else f"{v:+.3f}"
        fdci = lambda c: "n/a" if c is None else f"[{c[0]:+.3f}, {c[1]:+.3f}]"
        head = (f"\n## {tp}  ({len(y)} trials, {key['recording'].nunique()} recordings, "
                f"{key['subject'].nunique()} subjects; classes {', '.join(names)})\n")
        if dropped:
            head += (f"\nExcluded (no EOG predictions): {', '.join(dropped)}. All rows below use the "
                     f"remaining {len(y)} trials; the four-branch row is recomputed on this subset with "
                     f"its frozen weights. The full-set four-branch {args.split} balanced accuracy "
                     f"({len(full_key)} trials) is unchanged at {four_full_ba:.3f}.\n")
        lines += [head, "| method | metric | value | 95% CI rec | 95% CI subj |", "|---|---|---|---|---|"]
        for m in probs:
            for k in METRICS:
                lines.append(f"| {m} | {k} | {f(res[m][k])} | {fci(res[m]['ci95']['recording'][k])} | "
                             f"{fci(res[m]['ci95']['subject'][k])} |")
        for k in METRICS:
            lines.append(f"| five minus four | {k} | {fd(diff[k])} | {fdci(paired['recording'][k])} | "
                         f"{fdci(paired['subject'][k])} |")
        for s in SETS:
            w = tuned[tp]["results"][s]["weights"]
            lines.append(f"\n{s} weights (frozen from VAL): movement {w['movement']}"
                         + (f"; rest {w['rest']}" if w["rest"] else ""))
        print(f"{tp} done", flush=True)

    out = Path(args.out_dir)
    with open(out / "fusion_final_eog_test.json", "w") as fh:
        json.dump(dict(split=args.split, results=results), fh, indent=2, default=float)
    (out / "fusion_final_eog_test.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
