"""
part_a_integrity.py  (code/venv/bin/python)  -- read-only, no training.

A1. EMG channel names (dat.clab) for 3 TRAIN recordings.
A2. Welch PSD (EMG, EEG, EOG) for 6 TRAIN recordings, one per task/paradigm, distinct subjects.
    First 300 s of each recording, nperseg = 2 s (0.5 Hz bins), Hann, mean over channels.
    Reported per frequency: absolute PSD in dB (10*log10, units^2/Hz after dat.resolution
    scaling) and line prominence = dB at f minus median dB of the bins 2-5 Hz either side.
Writes outputs/emg_ablation/part_a.json and part_a_psd.png.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import welch

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[3]
OUT = PROJECT / "outputs/emg_ablation"
EMG_DATA = Path.home() / "Downloads/emg_pipeline/data/EMG_ConvertedData"
EEG_DATA = PROJECT / "data/EEG_ConvertedData"
EOG_DATA = PROJECT / "data_eog/EOG_ConvertedData"
FS = 2500
FREQS = [50, 60, 100, 120, 150, 180]
CORRUPT_EOG = {"session1_sub3_reaching_MI", "session2_sub3_reaching_MI"}

# one TRAIN recording per task/paradigm, distinct subjects, present in all 3 modalities
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
chosen, used_sub = [], set()
for tp in TPS:
    k = pd.read_csv(PROJECT / f"splits/{tp}.csv")
    for rec in k.loc[k["split"] == "train", "recording"].unique():
        sub = rec.split("_")[1]
        if sub in used_sub or rec in CORRUPT_EOG:
            continue
        if all((d / f"{m}_{rec}.mat").exists() for d, m in
               [(EMG_DATA, "EMG"), (EEG_DATA, "EEG"), (EOG_DATA, "EOG")]):
            chosen.append(rec)
            used_sub.add(sub)
            break
print("recordings:", chosen)


def load(path, n_ch):
    m = loadmat(path)
    info = m["dat"][0, 0] if "dat" in m else m["nfo"][0, 0]
    clab = [str(np.squeeze(c)) for c in info["clab"].ravel()]
    res = np.ones(n_ch)
    for src in ("dat", "nfo"):
        if src in m and "resolution" in m[src][0, 0].dtype.names:
            r = np.asarray(m[src][0, 0]["resolution"], float).ravel()
            if r.size == n_ch:
                res = r
                break
    x = np.vstack([m[f"ch{i + 1}"].squeeze().astype(np.float64)[:300 * FS] * res[i]
                   for i in range(n_ch)])
    return x, clab


def line_stats(f, p_db):
    out = {}
    for f0 in FREQS:
        i = int(np.argmin(np.abs(f - f0)))
        nb = (np.abs(f - f0) >= 2) & (np.abs(f - f0) <= 5)
        out[f0] = dict(db=float(p_db[i]), prominence_db=float(p_db[i] - np.median(p_db[nb])))
    return out


res = {"recordings": chosen, "emg_clab": {}, "psd": {}}
fig, axes = plt.subplots(3, 1, figsize=(10, 10), sharex=True, constrained_layout=True)
for rec in chosen:
    res["psd"][rec] = {}
    for ax, (mod, d, n) in zip(axes, [("EMG", EMG_DATA, 7), ("EEG", EEG_DATA, 60),
                                      ("EOG", EOG_DATA, 4)]):
        x, clab = load(d / f"{mod}_{rec}.mat", n)
        if mod == "EMG":
            res["emg_clab"][rec] = clab
        f, p = welch(x, fs=FS, nperseg=2 * FS, axis=1)
        p_db = 10 * np.log10(p.mean(0) + 1e-30)
        res["psd"][rec][mod] = line_stats(f, p_db)
        if mod == "EMG":   # also EMG_1..6 and ref separately
            res["psd"][rec]["EMG_1-6"] = line_stats(f, 10 * np.log10(p[:6].mean(0) + 1e-30))
            res["psd"][rec]["EMG_ref"] = line_stats(f, 10 * np.log10(p[6] + 1e-30))
        sel = f <= 200
        ax.plot(f[sel], p_db[sel], lw=0.7, label=rec)
        ax.set_title(mod)
        ax.set_ylabel("dB")
    print("  done", rec, flush=True)
for ax in axes:
    for f0 in FREQS:
        ax.axvline(f0, color="k", lw=0.4, ls=":")
axes[0].legend(fontsize=6)
axes[-1].set_xlabel("Hz")
fig.savefig(OUT / "part_a_psd.png", dpi=120)
(OUT / "part_a.json").write_text(json.dumps(res, indent=2))

for rec in chosen[:3]:
    print(rec, res["emg_clab"][rec])
rows = []
for rec in chosen:
    for mod, st in res["psd"][rec].items():
        rows.append(dict(recording=rec, modality=mod,
                         **{f"{f0}Hz_dB": round(st[f0]["db"], 1) for f0 in FREQS},
                         **{f"{f0}Hz_prom": round(st[f0]["prominence_db"], 1) for f0 in FREQS}))
df = pd.DataFrame(rows)
df.to_csv(OUT / "part_a_line_noise.csv", index=False)
pd.set_option("display.width", 250)
print(df.to_string(index=False))
