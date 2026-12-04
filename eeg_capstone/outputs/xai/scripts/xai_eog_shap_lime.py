"""
xai_eog_shap_lime.py  (run with code/venv/bin/python, PYTHONPATH=<dir with shap 0.46.0, lime 0.2.0.1>)

EOG feature branch (eog_feat = StandardScaler + LogisticRegression, models/eog_<tp>.pkl),
twist MI and multigrasp MI. Explanations on VALIDATION trials only.
Read-only: features come from outputs/eog_cache (never written; recomputed in memory if missing).
Writes only to outputs/xai/eog_feat_shap/ and outputs/xai/eog_feat_lime/.

SHAP: shap.LinearExplainer on the LogisticRegression step, in the standardized feature
space (pipeline's own fitted scaler), masker = Independent(all TRAIN rows). Output space:
per-class decision function (log-odds / multinomial logit). Checked against the closed form
coef * (x - mean_background).
Each model uses one band (selected on VAL during training), so the "band" level of the
feature grouping has a single value per model; groups are channel x statistic (6 x 6 = 36).

LIME: LimeTabularExplainer (standardized space, training data = TRAIN rows,
discretize_continuous=False, num_samples=5000, random_state=42) on 3 VAL trials per task,
one per randomly drawn true class (rng seed 42); explains the predicted class probability.
Cross-check vs SHAP: Spearman rho and top-5 overlap between LIME weights and
SHAP values of the same trial and class.
"""

import hashlib
import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer
from scipy.stats import spearmanr

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "code"))
from eog_features import CHANNELS, FEATURES, FEATURE_NAMES, recording_features  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning, module="sklearn")
OUT_S = PROJECT / "outputs/xai/eog_feat_shap"
OUT_L = PROJECT / "outputs/xai/eog_feat_lime"
OUT_S.mkdir(parents=True, exist_ok=True)
OUT_L.mkdir(parents=True, exist_ok=True)
CACHE = PROJECT / "outputs/eog_cache"
DATA = PROJECT / "data_eog/EOG_ConvertedData"


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def band_key(b):
    return f"{b[0]:g}-{b[1]:g}"


def load_feats(rows, band):
    F = np.empty((len(rows), 36))
    src = {"cache": 0, "mat (not cached)": 0}
    for rec, g in rows.groupby("recording", sort=False):
        t = g["trial_index"].to_numpy()
        p = CACHE / f"eog_{rec}.npz"
        if p.exists():
            c = np.load(p)
            assert np.array_equal(c["trial_index"][np.isin(c["trial_index"], t)], t) or \
                np.array_equal(c["trial_index"], t), rec
            idx = np.searchsorted(c["trial_index"], t)
            assert np.array_equal(c["trial_index"][idx], t), rec
            F[np.asarray(g.index)] = c[band_key(band)][idx]
            src["cache"] += 1
        else:
            f, _ = recording_features(DATA / f"EOG_{rec}.mat", t, [band])
            F[np.asarray(g.index)] = f[band]
            src["mat (not cached)"] += 1
    return F, src


meta = {"shap": shap.__version__, "lime": "0.2.0.1", "tasks": {}}
for tp in ["twist_MI", "multigrasp_MI"]:
    ck = PROJECT / f"models/eog_{tp}.pkl"
    with open(ck, "rb") as f:
        d = pickle.load(f)
    pipe, band, names = d["model"], tuple(d["band"]), d["classes"]
    assert d["features"] == FEATURE_NAMES
    scaler, lr = pipe.named_steps["standardscaler"], pipe.named_steps["logisticregression"]
    K = len(names)

    key = pd.read_csv(PROJECT / f"splits/{tp}.csv")
    key = key[key["split"] != "test"].reset_index(drop=True)   # test rows never read
    tr = key[key["split"] == "train"].reset_index(drop=True)
    va = key[key["split"] == "val"].reset_index(drop=True)
    Ftr, src_tr = load_feats(tr, band)
    Fva, src_va = load_feats(va, band)
    yva = va["label"].to_numpy()

    saved = np.load(PROJECT / f"outputs/preds/eogfeat_{tp}_val.npz")
    assert np.array_equal(saved["recording"], va["recording"].to_numpy().astype(str))
    assert np.array_equal(saved["trial_index"], va["trial_index"].to_numpy())
    pva = pipe.predict_proba(Fva)
    maxdiff = float(np.abs(pva - saved["probs"]).max())
    print(f"{tp}: val probs vs saved max |diff| = {maxdiff:.2e}")
    assert maxdiff < 1e-4

    Ztr, Zva = scaler.transform(Ftr), scaler.transform(Fva)

    # ---------------- SHAP ----------------
    masker = shap.maskers.Independent(Ztr, max_samples=len(Ztr))
    expl = shap.LinearExplainer(lr, masker)
    sv = np.asarray(expl.shap_values(Zva))
    if sv.ndim == 3 and sv.shape[0] == K and sv.shape[2] == 36:
        sv = sv.transpose(1, 2, 0)
    assert sv.shape == (len(Zva), 36, K), sv.shape
    closed = (Zva - Ztr.mean(0))[:, :, None] * lr.coef_.T[None]
    shap_check = float(np.abs(sv - closed).max())
    dec = lr.decision_function(Zva)
    add_check = float(np.abs(sv.sum(1) + np.asarray(expl.expected_value) - dec).max())
    print(f"  SHAP vs closed form: {shap_check:.2e}; additivity: {add_check:.2e}")

    absv = np.abs(sv)
    rows = []
    for j, fn in enumerate(FEATURE_NAMES):
        stat, ch = FEATURES[j // 6], CHANNELS[j % 6]
        assert fn == f"{ch}_{stat}"
        r = dict(feature=fn, channel=ch, band=band_key(band), statistic=stat,
                 mean_abs_shap_all_classes=absv[:, j, :].mean())
        for c in range(K):
            r[f"mean_abs_shap_out_{names[c]}"] = absv[:, j, c].mean()
        for c in range(K):   # trials of true class c, explaining output c
            r[f"mean_abs_shap_true_{names[c]}"] = absv[yva == c, j, c].mean()
        rows.append(r)
    tab = pd.DataFrame(rows).sort_values("mean_abs_shap_all_classes", ascending=False)
    tab.to_csv(OUT_S / f"eog_shap_{tp}_per_feature.csv", index=False)
    num = [c for c in tab.columns if c.startswith("mean_abs")]
    tab.groupby("channel")[num].sum().loc[CHANNELS].to_csv(OUT_S / f"eog_shap_{tp}_per_channel_sum.csv")
    tab.groupby("statistic")[num].sum().loc[FEATURES].to_csv(OUT_S / f"eog_shap_{tp}_per_statistic_sum.csv")
    np.savez(OUT_S / f"eog_shap_{tp}_val.npz", shap_values=sv.astype(np.float32),
             expected_value=np.asarray(expl.expected_value), features_std=Zva.astype(np.float32),
             labels=yva, probs=pva.astype(np.float32), feature_names=np.array(FEATURE_NAMES),
             class_names=np.array(names), recording=va["recording"].to_numpy().astype(str),
             trial_index=va["trial_index"].to_numpy(), band=band_key(band),
             output_space="per-class logit (decision_function), standardized inputs")

    # heatmaps channel x statistic
    mats = [absv.mean((0, 2))] + [absv[:, :, c].mean(0) for c in range(K)]
    titles = ["all classes"] + [f"output {n}" for n in names]
    fig, axes = plt.subplots(1, K + 1, figsize=(3.6 * (K + 1), 3.6), constrained_layout=True)
    vmax = max(m.max() for m in mats)
    for ax, m, ti in zip(axes, mats, titles):
        im = ax.imshow(m.reshape(6, 6), vmin=0, vmax=vmax, cmap="viridis")  # rows=stat, cols=channel
        ax.set_xticks(range(6))
        ax.set_xticklabels(CHANNELS, rotation=60, fontsize=7)
        ax.set_yticks(range(6))
        ax.set_yticklabels(FEATURES, fontsize=7)
        ax.set_title(ti, fontsize=9)
    fig.colorbar(im, ax=axes, shrink=0.7, label="mean |SHAP| (logit)")
    fig.suptitle(f"EOG feat LR, {tp}, VAL (n={len(va)}), band {band_key(band)} Hz")
    fig.savefig(OUT_S / f"eog_shap_{tp}_heatmap.png", dpi=130)
    plt.close(fig)

    top = tab.head(15)[::-1]
    fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
    left = np.zeros(len(top))
    for c in range(K):
        v = top[f"mean_abs_shap_out_{names[c]}"].to_numpy() / K
        ax.barh(top["feature"], v, left=left, label=names[c])
        left += v
    ax.set_xlabel("mean |SHAP| averaged over class outputs (stacked share per class)")
    ax.set_title(f"EOG feat, {tp}, VAL: top 15 features")
    ax.legend(fontsize=7)
    fig.savefig(OUT_S / f"eog_shap_{tp}_top15.png", dpi=130)
    plt.close(fig)

    # ---------------- LIME ----------------
    rng = np.random.default_rng(42)
    cls = rng.choice(K, size=3, replace=False)
    picks = [int(rng.choice(np.where(yva == c)[0])) for c in cls]
    lime_exp = LimeTabularExplainer(Ztr, feature_names=FEATURE_NAMES, class_names=names,
                                    discretize_continuous=False, mode="classification",
                                    random_state=42)
    lime_rows, cmp_rows = [], []
    for i in picks:
        pc = int(pva[i].argmax())
        e = lime_exp.explain_instance(Zva[i], lr.predict_proba, labels=(pc,),
                                      num_features=36, num_samples=5000)
        w = np.zeros(36)
        for fi, wt in e.as_map()[pc]:
            w[fi] = wt
        s = sv[i, :, pc]
        rho, pval = spearmanr(w, s)
        rho_abs, _ = spearmanr(np.abs(w), np.abs(s))
        t5l, t5s = set(np.argsort(-np.abs(w))[:5]), set(np.argsort(-np.abs(s))[:5])
        sign_agree = float((np.sign(w) == np.sign(s))[list(t5s)].mean())
        cmp_rows.append(dict(val_row=i, recording=va.loc[i, "recording"],
                             trial_index=int(va.loc[i, "trial_index"]),
                             true_class=names[yva[i]], predicted_class=names[pc],
                             p_predicted=float(pva[i, pc]), lime_local_pred=float(e.local_pred[0]),
                             lime_score_r2=float(e.score),
                             spearman_signed=float(rho), spearman_signed_p=float(pval),
                             spearman_abs=float(rho_abs),
                             top5_overlap=len(t5l & t5s),
                             top5_sign_agreement_on_shap_top5=sign_agree,
                             lime_top5=[FEATURE_NAMES[k] for k in np.argsort(-np.abs(w))[:5]],
                             shap_top5=[FEATURE_NAMES[k] for k in np.argsort(-np.abs(s))[:5]]))
        for k in range(36):
            lime_rows.append(dict(val_row=i, explained_class=names[pc], feature=FEATURE_NAMES[k],
                                  lime_weight=w[k], shap_value=s[k], feature_value_std=Zva[i, k]))
        fig, ax = plt.subplots(1, 2, figsize=(10, 6), sharey=True, constrained_layout=True)
        order = np.argsort(np.abs(s))[-15:]
        ax[0].barh([FEATURE_NAMES[k] for k in order], s[order])
        ax[0].set_title(f"SHAP (logit), class {names[pc]}")
        ax[1].barh([FEATURE_NAMES[k] for k in order], w[order], color="tab:orange")
        ax[1].set_title(f"LIME (prob), class {names[pc]}")
        fig.suptitle(f"{tp} VAL {va.loc[i, 'recording']} trial {va.loc[i, 'trial_index']} "
                     f"(true {names[yva[i]]}); rho={rho:.2f}")
        fig.savefig(OUT_L / f"eog_lime_vs_shap_{tp}_valrow{i}.png", dpi=120)
        plt.close(fig)
    pd.DataFrame(lime_rows).to_csv(OUT_L / f"eog_lime_{tp}_weights.csv", index=False)
    pd.DataFrame(cmp_rows).to_csv(OUT_L / f"eog_lime_vs_shap_{tp}.csv", index=False)
    print(pd.DataFrame(cmp_rows)[["val_row", "true_class", "predicted_class", "spearman_signed",
                                  "spearman_abs", "top5_overlap", "lime_score_r2"]])

    meta["tasks"][tp] = dict(
        checkpoint=str(ck.relative_to(PROJECT)), checkpoint_md5=md5(ck), band=band_key(band),
        C=d["C"], classes=names, n_train_background=len(tr), n_val=len(va),
        val_recordings=sorted(va["recording"].unique().tolist()),
        feature_source_train=src_tr, feature_source_val=src_va,
        val_probs_max_abs_diff_vs_saved=maxdiff, shap_vs_closed_form_max_abs_diff=shap_check,
        shap_additivity_max_abs_diff=add_check,
        top5_features_all_classes=tab["feature"].head(5).tolist(),
        lime_trials=cmp_rows)
(OUT_S / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
print(json.dumps({t: {k: v for k, v in m.items() if k != "lime_trials"}
                  for t, m in meta["tasks"].items()}, indent=2, default=str))
