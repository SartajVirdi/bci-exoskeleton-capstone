"""
eog_predict_test.py

Writes EOG TEST probabilities from the frozen models/eog_<tp>.pkl
(fit on TRAIN, band and C chosen on VAL by eog_train.py). No refitting,
no tuning, and no metric is computed or printed.

  outputs/preds/eogfeat_<tp>.npz   (probs, labels, recording, trial_index;
                                    split-key order of the test rows)

session1_sub3_reaching_MI is damaged in the source archive (unreadable EOG
file), so it is skipped: eogfeat_reaching_MI.npz holds the other test rows.
Usage (EEG venv): python eog_predict_test.py
"""

import json
import pickle
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from eog_features import FEATURE_NAMES, recording_features
from eog_train import band_key, save_preds

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data_eog" / "EOG_ConvertedData"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
UNREADABLE = {"session1_sub3_reaching_MI"}

warnings.filterwarnings("ignore", category=RuntimeWarning, module="sklearn")


def main():
    for tp in TPS:
        with open(PROJECT / "models" / f"eog_{tp}.pkl", "rb") as f:
            saved = pickle.load(f)
        grid = json.load(open(PROJECT / "outputs" / "eog_runs" / f"eogfeat_{tp}_grid.json"))
        band, C = saved["band"], saved["C"]
        assert band_key(band) == grid["selected"]["band"] and C == grid["selected"]["C"], tp
        assert saved["features"] == FEATURE_NAMES, tp

        key = pd.read_csv(PROJECT / "splits" / f"{tp}.csv")
        key = key[key["split"] == "test"]
        skipped = sorted(set(key["recording"]) & UNREADABLE)
        key = key[~key["recording"].isin(UNREADABLE)].reset_index(drop=True)

        F = np.empty((len(key), len(FEATURE_NAMES)))
        for rec, g in key.groupby("recording", sort=False):
            t = g["trial_index"].to_numpy()
            feats, markers = recording_features(DATA / f"EOG_{rec}.mat", t, [band])
            assert np.array_equal(markers["pos"][t], g["mrk_pos"]), rec
            assert np.array_equal(markers["y"][t], g["label"]), rec
            F[g.index] = feats[band]

        probs = saved["model"].predict_proba(F)
        assert np.isfinite(probs).all() and probs.shape[1] == len(saved["classes"]), tp
        out = PROJECT / "outputs" / "preds" / f"eogfeat_{tp}.npz"
        save_preds(out, probs, key["label"].to_numpy(), key)
        print(f"{tp}: band {band_key(band)} C={C:g}, {len(key)} test trials, "
              f"{key['recording'].nunique()} recordings, skipped {skipped or 'none'} -> {out.name}",
              flush=True)


if __name__ == "__main__":
    main()
