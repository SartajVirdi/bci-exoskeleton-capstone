"""
eog_features.py

EOG feature extraction for the shared split key.

Per recording:
  1. ch1..ch4 from the .mat, scaled by dat.resolution to microvolts, in
     dat.clab order hEOG_L, hEOG_R, vEOG_U, vEOG_D (asserted)
  2. derived channels hEOG = L - R, vEOG = U - D  -> 6 channels
  3. zero-phase Butterworth band-pass (order 4, SOS), configurable band
  4. z-score per channel over the whole recording (no labels)
  5. 3 s windows at mrk.pos (in bounds only; Rest dropped only for reaching MI)
  6. per window and channel: mean, std, slope, peak-to-peak,
     positive area, negative area  -> 36 features

See eog_grid.md for the pre-registered settings.
"""

from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt

FS = 2500
WINDOW = 3 * FS
CLAB = ["hEOG_L", "hEOG_R", "vEOG_U", "vEOG_D"]
CHANNELS = CLAB + ["hEOG", "vEOG"]
FEATURES = ["mean", "std", "slope", "ptp", "pos_area", "neg_area"]
FEATURE_NAMES = [f"{c}_{f}" for f in FEATURES for c in CHANNELS]


def load_recording(path):
    """Return (signal (6, n) float64 in microvolts, markers dict)."""
    mat = loadmat(path)
    dat = mat["dat"][0, 0]
    fs = int(np.asarray(dat["fs"]).squeeze())
    assert fs == FS, f"{Path(path).name}: fs={fs}"
    clab = [str(np.squeeze(c)) for c in dat["clab"].ravel()]
    assert clab == CLAB, f"{Path(path).name}: clab={clab}"
    res = np.asarray(dat["resolution"], dtype=np.float64).ravel()
    assert res.shape == (4,)

    raw = np.vstack([mat[f"ch{i + 1}"].squeeze().astype(np.float64) * res[i]
                     for i in range(4)])
    L, R, U, D = raw
    x = np.vstack([raw, L - R, U - D])

    mrk = mat["mrk"][0, 0]
    markers = dict(
        pos=np.asarray(mrk["pos"]).ravel().astype(np.int64),
        y=np.argmax(np.asarray(mrk["y"]), axis=0).astype(np.int64),
        class_names=[str(np.squeeze(c)).replace("Twist_", "")
                     for c in mrk["className"].ravel()],
    )
    return x, markers


def preprocess(x, low, high):
    """Band-pass (zero-phase) then z-score per channel over the whole recording."""
    sos = butter(4, [low, high], btype="bandpass", fs=FS, output="sos")
    x = sosfiltfilt(sos, x, axis=1)
    sd = x.std(axis=1, keepdims=True)
    sd[sd < 1e-12] = 1.0
    return (x - x.mean(axis=1, keepdims=True)) / sd


def kept_trials(markers, n_samples, drop_rest):
    """Same rules as EEG/EMG: window in bounds; Rest dropped only for reaching MI."""
    pos, y = markers["pos"], markers["y"]
    keep = pos + WINDOW <= n_samples
    if drop_rest:
        keep &= y != markers["class_names"].index("Rest")
    return np.where(keep)[0]


def window_features(w):
    """w: (n_windows, channels, samples) -> (n_windows, 36), feature-major."""
    t = np.arange(w.shape[-1]) / FS
    tc = t - t.mean()
    mean = w.mean(axis=-1)
    std = w.std(axis=-1)
    slope = ((w - mean[..., None]) * tc).sum(axis=-1) / (tc ** 2).sum()
    ptp = w.max(axis=-1) - w.min(axis=-1)
    pos_area = np.clip(w, 0, None).sum(axis=-1) / FS
    neg_area = np.clip(w, None, 0).sum(axis=-1) / FS
    return np.concatenate([mean, std, slope, ptp, pos_area, neg_area], axis=1)


def recording_features(path, trial_index, bands):
    """Features for the given trials of one recording, for each band.

    trial_index: mrk indices to extract (e.g. the split-key rows).
    bands: list of (low, high). Returns ({band: (n_trials, 36)}, markers).
    """
    x, markers = load_recording(path)
    pos = markers["pos"][np.asarray(trial_index)]
    assert (pos + WINDOW <= x.shape[1]).all(), f"{Path(path).name}: window out of bounds"
    out = {}
    for band in bands:
        xf = preprocess(x, *band)
        w = np.stack([xf[:, p:p + WINDOW] for p in pos])
        F = window_features(w)
        assert np.isfinite(F).all(), f"{Path(path).name} {band}: non-finite features"
        out[band] = F
    return out, markers
