"""
emgfeat_noref.py  (code/venv/bin/python)

Declared 6-electrode re-run of emg_feat (tag "noref"): EMG_1..EMG_6, EMG_ref dropped.
Recipe otherwise identical to outputs/feature_branches.py (run() for branch "emgfeat"):
  20-450 Hz band-pass + 50 Hz notch on the continuous signal, RMS/MAV/WL/ZC per channel,
  z-score per recording, LogisticRegression(max_iter=5000) fit on TRAIN; VAL + TEST probs saved.
Features: the frozen cache outputs/diag_cache/final_emgfeat_<tp>.npz (read-only) with the
EMG_ref columns 6, 13, 20, 27 removed (filter and features are per channel, so this equals
recomputing on EMG_1..6).
Check: the same code on all 28 columns must reproduce the frozen emgfeat VAL and TEST probs.
Writes outputs/emg_noref/preds/emgfeat_<tp>_noref{_val,}.npz (same format as the frozen preds).
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "outputs"))
from diag_twist_features import zscore_per_recording  # noqa: E402

OUT = PROJECT / "outputs/emg_noref/preds"
OUT.mkdir(parents=True, exist_ok=True)
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
REF_COLS = [6, 13, 20, 27]


def fit(F, key):
    F = zscore_per_recording(F, key["recording"].to_numpy())
    y, s = key["label"].to_numpy(), key["split"].to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        clf = LogisticRegression(max_iter=5000).fit(F[s == "train"], y[s == "train"])
    assert list(clf.classes_) == list(range(y.max() + 1))
    return {sp: clf.predict_proba(F[s == sp]).astype(np.float32) for sp in ("val", "test")}


summary = {}
for tp in TPS:
    key = pd.read_csv(PROJECT / f"splits/{tp}.csv")
    F7 = np.load(PROJECT / f"outputs/diag_cache/final_emgfeat_{tp}.npz")["F"]
    assert F7.shape == (len(key), 28)

    p7 = fit(F7, key)
    repro = {}
    for sp, suf in (("val", "_val"), ("test", "")):
        fr = np.load(PROJECT / f"outputs/preds/emgfeat_{tp}{suf}.npz")
        repro[sp] = float(np.abs(fr["probs"] - p7[sp]).max())
        assert repro[sp] < 1e-6, (tp, sp, repro[sp])

    p6 = fit(np.delete(F7, REF_COLS, axis=1), key)
    s = key["split"].to_numpy()
    summary[tp] = {"repro_7ch_max_abs_diff": repro}
    for sp, suf in (("val", "_val"), ("test", "")):
        m = s == sp
        np.savez(OUT / f"emgfeat_{tp}_noref{suf}.npz", probs=p6[sp], labels=key.loc[m, "label"].to_numpy(),
                 recording=key.loc[m, "recording"].to_numpy().astype(str),
                 trial_index=key.loc[m, "trial_index"].to_numpy())
        summary[tp][f"{sp}_balacc_noref"] = balanced_accuracy_score(key.loc[m, "label"], p6[sp].argmax(1))
        summary[tp][f"{sp}_balacc_7ch"] = balanced_accuracy_score(key.loc[m, "label"], p7[sp].argmax(1))
    print(tp, summary[tp], flush=True)

(OUT.parent / "emgfeat_noref_summary.json").write_text(json.dumps(summary, indent=2))
