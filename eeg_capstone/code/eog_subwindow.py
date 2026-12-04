"""
eog_subwindow.py

Cue-timing control for the EOG branch (pre-registered in eog_grid.md,
Addendum A). VAL only: test rows are dropped from the key before any file
is read.

For each task, reuses the band and C selected by eog_train.py
(outputs/eog_runs/eogfeat_<tp>_grid.json) and refits the same pipeline on
TRAIN with features from the 0-1 s, 1-2 s and 2-3 s sub-windows of each
3 s window, plus the full 3 s window as a check. Scores VAL balanced accuracy.

Writes outputs/eog_runs/eogsubwin_<tp>.json and
outputs/preds/eogsubwin_<tp>_<window>_val.npz. Does not touch eogfeat files.
Usage (EEG venv): python eog_subwindow.py
"""

import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score

from eog_features import FS, WINDOW, load_recording, preprocess, window_features
from eog_train import fit, save_preds

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data_eog" / "EOG_ConvertedData"
RUNS = PROJECT / "outputs" / "eog_runs"
PREDS = PROJECT / "outputs" / "preds"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
WINDOWS = {"0-1s": (0, FS), "1-2s": (FS, 2 * FS), "2-3s": (2 * FS, 3 * FS), "full": (0, WINDOW)}
SEED = 42

warnings.filterwarnings("ignore", category=RuntimeWarning, module="sklearn")


def features(key, band):
    """{window: (len(key), 36)} in key order."""
    F = {w: np.empty((len(key), 36)) for w in WINDOWS}
    for rec, g in key.groupby("recording", sort=False):
        x, markers = load_recording(DATA / f"EOG_{rec}.mat")
        t = g["trial_index"].to_numpy()
        pos = markers["pos"][t]
        assert np.array_equal(pos, g["mrk_pos"]), rec
        assert np.array_equal(markers["y"][t], g["label"]), rec
        assert (pos + WINDOW <= x.shape[1]).all(), rec
        xf = preprocess(x, *band)
        for w, (s, e) in WINDOWS.items():
            Fw = window_features(np.stack([xf[:, p + s:p + e] for p in pos]))
            assert np.isfinite(Fw).all(), (rec, w)
            F[w][g.index] = Fw
    return F


def main():
    summary = {}
    for tp in TPS:
        t0 = time.time()
        g = json.load(open(RUNS / f"eogfeat_{tp}_grid.json"))
        band = tuple(float(v) for v in g["selected"]["band"].split("-"))
        C = g["selected"]["C"]
        ref = next(r["val_balanced_accuracy"] for r in g["grid"]
                   if r["band"] == g["selected"]["band"] and r["C"] == C)

        key = pd.read_csv(PROJECT / "splits" / f"{tp}.csv")
        key = key[key["split"] != "test"].reset_index(drop=True)
        y, split = key["label"].to_numpy(), key["split"].to_numpy()
        tr, va = split == "train", split == "val"
        F = features(key, band)

        res = {}
        for w in WINDOWS:
            m = fit(F[w][tr], y[tr], C, SEED)
            probs = m.predict_proba(F[w][va])
            assert np.isfinite(probs).all()
            res[w] = float(balanced_accuracy_score(y[va], probs.argmax(axis=1)))
            save_preds(PREDS / f"eogsubwin_{tp}_{w}_val.npz", probs, y[va], key[va])
        assert abs(res["full"] - ref) < 1e-9, (tp, res["full"], ref)
        summary[tp] = dict(band=g["selected"]["band"], C=C, val_balanced_accuracy=res,
                           eogfeat_val_balanced_accuracy=ref)
        with open(RUNS / f"eogsubwin_{tp}.json", "w") as f:
            json.dump(summary[tp], f, indent=2)
        print(f"{tp:20s} band {g['selected']['band']:>6} C={C:<5g} "
              + "  ".join(f"{w} {v:.3f}" for w, v in res.items())
              + f"  ({time.time() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
