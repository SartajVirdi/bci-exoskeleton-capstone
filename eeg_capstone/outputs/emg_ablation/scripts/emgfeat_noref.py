"""
emgfeat_noref.py  (code/venv/bin/python)  -- TRAIN + VAL only; writes only outputs/emg_ablation/.

Same recipe as outputs/feature_branches.py (emgfeat): RMS/MAV/WL/ZC per channel on 3 s
windows at mrk.pos after 20-450 Hz band-pass + 50 Hz notch (Q=30) on the continuous signal,
z-score per recording, LogisticRegression(max_iter=5000) fit on TRAIN, scored on VAL.

Rows per task/paradigm:
  7ch_control   : 28 features from the existing cache outputs/diag_cache/final_emgfeat_<tp>.npz
                  (train/val rows only); VAL probs must reproduce outputs/preds/emgfeat_<tp>_val.npz.
  6ch_noref     : same cache, EMG_ref columns (6, 13, 20, 27) dropped. All features and the
                  filter are per channel, so this equals recomputing on EMG_1..EMG_6.
  6ch_noref_n60 : recomputed from the .mat files for train/val recordings: EMG_1..EMG_6,
                  20-450 Hz band-pass + 50 Hz notch + an added 60 Hz notch (Q=30).
                  Features cached in outputs/emg_ablation/cache/.
Test rows are dropped from the key before anything is loaded (test recordings are disjoint from
train/val recordings, so the per-recording z-score of train/val rows is unchanged).
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import butter, filtfilt, iirnotch, sosfiltfilt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "outputs"))
from diag_twist_features import (EMG_DATA, FS, WIN, _load_continuous_signal,  # noqa: E402
                                 _load_mat_any, emg_features, zscore_per_recording)

OUT = PROJECT / "outputs/emg_ablation"
CACHE = OUT / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
REF_COLS = [6, 13, 20, 27]


def filt_60(x):
    sos = butter(4, [20, 450], btype="bandpass", fs=FS, output="sos")
    x = sosfiltfilt(sos, x, axis=1)
    for f0 in (50, 60):
        b, a = iirnotch(f0, Q=30, fs=FS)
        x = filtfilt(b, a, x, axis=1)
    return x


def feats_n60(tp, key):
    path = CACHE / f"emgfeat_6ch_n60_{tp}.npz"
    if path.exists():
        c = np.load(path, allow_pickle=False)
        assert np.array_equal(c["recording"], key["recording"].to_numpy().astype(str))
        assert np.array_equal(c["trial_index"], key["trial_index"].to_numpy())
        return c["F"]
    F = np.empty((len(key), 24))
    n = key["recording"].nunique()
    for i, (rec, g) in enumerate(key.groupby("recording", sort=False)):
        x = _load_continuous_signal(_load_mat_any(EMG_DATA / f"EMG_{rec}.mat"))[:6]
        x = filt_60(x.astype(np.float64))
        for row, p in zip(g.index, g["mrk_pos"]):
            F[row] = emg_features(x[:, p:p + WIN])
        print(f"  n60 {tp} {i + 1}/{n} {rec}", flush=True)
    assert np.isfinite(F).all()
    np.savez(path, F=F, recording=key["recording"].to_numpy().astype(str),
             trial_index=key["trial_index"].to_numpy())
    return F


def fit_score(F, key):
    F = zscore_per_recording(F, key["recording"].to_numpy())
    y, s = key["label"].to_numpy(), key["split"].to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        clf = LogisticRegression(max_iter=5000).fit(F[s == "train"], y[s == "train"])
    probs = clf.predict_proba(F[s == "val"])
    return balanced_accuracy_score(y[s == "val"], probs.argmax(1)), probs


rows = []
for tp in TPS:
    full = pd.read_csv(PROJECT / f"splits/{tp}.csv")
    keep = (full["split"] != "test").to_numpy()
    key = full[keep].reset_index(drop=True)
    vk = key[key["split"] == "val"]

    F7 = np.load(PROJECT / f"outputs/diag_cache/final_emgfeat_{tp}.npz")["F"]
    assert len(F7) == len(full) and F7.shape[1] == 28
    F7 = F7[keep]

    saved = np.load(PROJECT / f"outputs/preds/emgfeat_{tp}_val.npz")
    assert np.array_equal(saved["recording"], vk["recording"].to_numpy().astype(str))
    assert np.array_equal(saved["trial_index"], vk["trial_index"].to_numpy())
    existing = balanced_accuracy_score(saved["labels"], saved["probs"].argmax(1))

    b7, p7 = fit_score(F7, key)
    repro = float(np.abs(p7 - saved["probs"]).max())
    b6, p6 = fit_score(np.delete(F7, REF_COLS, axis=1), key)
    b60, p60 = fit_score(feats_n60(tp, key), key)
    for name, b, p in [("7ch_control", b7, p7), ("6ch_noref", b6, p6), ("6ch_noref_n60", b60, p60)]:
        np.savez(OUT / f"emgfeat_{tp}_{name}_val.npz", probs=p.astype(np.float32),
                 labels=vk["label"].to_numpy(), recording=vk["recording"].to_numpy().astype(str),
                 trial_index=vk["trial_index"].to_numpy())
    rows.append(dict(tp=tp, n_val=len(vk), existing_7ch_val_balacc=existing,
                     control_7ch_val_balacc=b7, control_max_abs_prob_diff=repro,
                     noref_6ch_val_balacc=b6, delta_6ch=b6 - existing,
                     noref_6ch_n60_val_balacc=b60, delta_6ch_n60=b60 - existing))
    print(rows[-1], flush=True)

df = pd.DataFrame(rows)
df.to_csv(OUT / "emgfeat_noref_val.csv", index=False)
(OUT / "emgfeat_noref_val.json").write_text(json.dumps(rows, indent=2))
print(df.round(4).to_string(index=False))
