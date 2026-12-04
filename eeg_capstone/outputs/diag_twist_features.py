"""
diag_twist_features.py

Diagnostic only: hand-crafted features + linear classifiers on the shared
split key, TRAIN -> VAL. Test trials are never loaded.

EMG (twist MI, twist realMove), 7 channels, raw continuous signal (uV),
3 s windows at mrk.pos, features per channel: RMS, MAV, waveform length,
zero crossings (28 features).
  a. raw features, no normalization
  b. features z-scored per recording (mean/std over that recording's trials, no labels)
  c. as b, but 20-450 Hz band-pass + 50 Hz notch on the continuous signal first

EEG (twist realMove), 60 channels, raw continuous signal, 3 s windows,
log band power per channel (Welch, 1 s segments): mu 8-13 Hz, beta 13-30 Hz
(120 features). Variants a and b.

Classifiers: LogisticRegression (lbfgs, max_iter=5000, no scaler) and LDA.

Reported per variant x classifier (all on VAL):
  bal_acc   : 3-class balanced accuracy
  LR_2way   : Left vs Right on non-Rest val trials, argmax over the L/R
              probabilities of the 3-class model
  LR_only   : model refit on Left/Right train trials only, accuracy on
              Left/Right val trials

Features are cached in ./diag_cache/ (delete to recompute).
Usage (EEG venv): python diag_twist_features.py
"""

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import butter, filtfilt, iirnotch, sosfiltfilt, welch
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
EMG_SCRIPTS = Path.home() / "Downloads/emg_pipeline/scripts"
EMG_DATA = EMG_SCRIPTS.parent / "data/EMG_ConvertedData"
EEG_DATA = PROJECT / "data/EEG_ConvertedData"
CACHE = HERE / "diag_cache"

sys.path.insert(0, str(EMG_SCRIPTS))
from data_loader import _load_mat_any, _load_continuous_signal  # noqa: E402

FS = 2500
WIN = 3 * FS
LEFT, RIGHT, REST = 0, 1, 2


# ---------------------------------------------------------------- features

def emg_features(w):
    """w: (channels, samples) -> RMS, MAV, WL, ZC per channel (feature-major)."""
    rms = np.sqrt((w ** 2).mean(axis=1))
    mav = np.abs(w).mean(axis=1)
    wl = np.abs(np.diff(w, axis=1)).sum(axis=1)
    zc = (np.diff(np.signbit(w).astype(np.int8), axis=1) != 0).sum(axis=1)
    return np.concatenate([rms, mav, wl, zc])


def emg_filter(x):
    sos = butter(4, [20, 450], btype="bandpass", fs=FS, output="sos")
    x = sosfiltfilt(sos, x, axis=1)
    b, a = iirnotch(50, Q=30, fs=FS)
    return filtfilt(b, a, x, axis=1)


def eeg_bandpower(w):
    f, p = welch(w, fs=FS, nperseg=FS, axis=1)
    mu = p[:, (f >= 8) & (f < 13)].mean(axis=1)
    beta = p[:, (f >= 13) & (f <= 30)].mean(axis=1)
    return np.log10(np.concatenate([mu, beta]) + 1e-12)


def extract(tp, modality):
    """Return (key rows for train+val, raw features, filtered features or None)."""
    cache = CACHE / f"{modality}_{tp}.npz"
    key = pd.read_csv(PROJECT / "splits" / f"{tp}.csv")
    key = key[key["split"].isin(["train", "val"])].reset_index(drop=True)
    if cache.exists():
        d = np.load(cache)
        return key, d["raw"], (d["filt"] if "filt" in d.files else None)

    raw, filt = [None] * len(key), [None] * len(key)
    for n, (rec, g) in enumerate(key.groupby("recording", sort=False)):
        print(f"  {modality} {tp}: {n+1}/{key['recording'].nunique()} {rec}", flush=True)
        if modality == "emg":
            x = _load_continuous_signal(_load_mat_any(EMG_DATA / f"EMG_{rec}.mat")).astype(np.float64)
            xf = emg_filter(x)
            for row, p in zip(g.index, g["mrk_pos"]):
                raw[row] = emg_features(x[:, p:p + WIN])
                filt[row] = emg_features(xf[:, p:p + WIN])
        else:
            mat = loadmat(EEG_DATA / f"EEG_{rec}.mat",
                          variable_names=[f"ch{i}" for i in range(1, 61)])
            x = np.vstack([mat[f"ch{i}"].squeeze() for i in range(1, 61)]).astype(np.float64)
            for row, p in zip(g.index, g["mrk_pos"]):
                raw[row] = eeg_bandpower(x[:, p:p + WIN])

    CACHE.mkdir(exist_ok=True)
    out = dict(raw=np.vstack(raw))
    if modality == "emg":
        out["filt"] = np.vstack(filt)
    np.savez(cache, **out)
    return key, out["raw"], out.get("filt")


def zscore_per_recording(F, recordings):
    F = F.copy()
    for r in np.unique(recordings):
        m = recordings == r
        sd = F[m].std(axis=0)
        sd[sd < 1e-12] = 1.0
        F[m] = (F[m] - F[m].mean(axis=0)) / sd
    return F


# ---------------------------------------------------------------- evaluation

def classifiers():
    return {
        "LogReg": lambda: LogisticRegression(max_iter=5000),
        "LDA": lambda: LinearDiscriminantAnalysis(),
    }


def evaluate(F, key):
    y = key["label"].to_numpy()
    tr = (key["split"] == "train").to_numpy()
    va = (key["split"] == "val").to_numpy()
    lr_tr = tr & np.isin(y, [LEFT, RIGHT])
    lr_va = va & np.isin(y, [LEFT, RIGHT])

    out = {}
    for name, make in classifiers().items():
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            clf = make().fit(F[tr], y[tr])
            proba = clf.predict_proba(F[va])
            cols = [list(clf.classes_).index(c) for c in (LEFT, RIGHT)]
            nonrest = np.isin(y[va], [LEFT, RIGHT])
            lr_pred = np.array([LEFT, RIGHT])[proba[nonrest][:, cols].argmax(axis=1)]

            clf2 = make().fit(F[lr_tr], y[lr_tr])
            lr_only = accuracy_score(y[lr_va], clf2.predict(F[lr_va]))
        out[name] = dict(
            bal_acc=balanced_accuracy_score(y[va], clf.classes_[proba.argmax(axis=1)]),
            LR_2way=accuracy_score(y[va][nonrest], lr_pred),
            LR_only=lr_only,
            converged=not any(issubclass(w.category, ConvergenceWarning) for w in caught),
        )
    return out


def main():
    results = {}
    jobs = [("emg", "twist_realMove"), ("emg", "twist_MI"), ("eeg", "twist_realMove")]
    for modality, tp in jobs:
        key, raw, filt = extract(tp, modality)
        rec = key["recording"].to_numpy()
        variants = {"a raw": raw, "b z/recording": zscore_per_recording(raw, rec)}
        if filt is not None:
            variants["c filt + z/recording"] = zscore_per_recording(filt, rec)

        n_tr = (key["split"] == "train").sum()
        n_va = (key["split"] == "val").sum()
        print("=" * 84)
        print(f"{modality.upper()} {tp}   features={raw.shape[1]}   "
              f"train={n_tr} trials / {key.loc[key.split=='train','recording'].nunique()} recs   "
              f"val={n_va} trials / {key.loc[key.split=='val','recording'].nunique()} recs")
        print("=" * 84)
        print(f"{'variant':<22}{'clf':<8}{'val balAcc':>11}{'val L/R 2-way':>15}{'L/R-only':>10}")
        res = {}
        for vname, F in variants.items():
            res[vname] = evaluate(F, key)
            for cname, r in res[vname].items():
                flag = "" if r["converged"] else "  (not converged)"
                print(f"{vname:<22}{cname:<8}{r['bal_acc']:>11.4f}{r['LR_2way']:>15.4f}"
                      f"{r['LR_only']:>10.4f}{flag}")
        results[f"{modality}_{tp}"] = res
        print()

    with open(HERE / "diag_twist_features.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Saved", HERE / "diag_twist_features.json")


if __name__ == "__main__":
    main()
