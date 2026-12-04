"""
eog_check_files.py

Read-only integrity check of the extracted EOG files (no training, nothing
modified except the report files written to ../outputs/).

For every EOG_*.mat in ../data_eog/EOG_ConvertedData:
  - full scipy load (all variables, all samples) inside try/except;
    any zlib / decompression / read error -> "corrupted/unreadable"
  - structure: ch1..ch4 present, each length == nfo.T, dat.fs == 2500,
    dat.clab == hEOG_L, hEOG_R, vEOG_U, vEOG_D, dat.resolution has 4 values
  - data: non-finite count, samples at the int16 rail (|x| >= 32767)
  - vs the matching EMG file: same sample count, identical mrk.pos and mrk.y
  - vs the matching EEG file (extra): same sample count, identical mrk.pos/mrk.y
  - file size: bytes per sample compared with the median of the same
    task/paradigm; flagged if outside 0.8x-1.25x (possible truncation)
Also checks that every recording in ../splits/*.csv has an EOG file.

Writes ../outputs/eog_file_check.json and prints a summary.
Usage (EEG venv): python eog_check_files.py
"""

import json
import re
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

PROJECT = Path(__file__).resolve().parent.parent
EOG = PROJECT / "data_eog" / "EOG_ConvertedData"
EEG = PROJECT / "data" / "EEG_ConvertedData"
EMG = Path.home() / "Downloads" / "emg_pipeline" / "data" / "EMG_ConvertedData"
CLAB = ["hEOG_L", "hEOG_R", "vEOG_U", "vEOG_D"]
NAME = re.compile(r"^EOG_(session\d+_sub\d+_(\w+?)_(\w+))\.mat$")


def markers(path, with_len=True):
    d = loadmat(path, variable_names=["mrk", "nfo"])
    mrk, nfo = d["mrk"][0, 0], d["nfo"][0, 0]
    return dict(pos=np.asarray(mrk["pos"]).ravel().astype(np.int64),
                y=np.asarray(mrk["y"]),
                T=int(np.asarray(nfo["T"]).squeeze()),
                fs=int(np.asarray(nfo["fs"]).squeeze()))


def check_eog(path):
    r = dict(file=path.name, size_bytes=path.stat().st_size, problems=[])
    try:
        d = loadmat(path)  # full load: all variables, all samples
    except (zlib.error, ValueError, OSError, EOFError, TypeError, NotImplementedError) as e:
        r["problems"].append(f"UNREADABLE: {type(e).__name__}: {e}")
        return r, None
    except Exception as e:  # anything else is also a failed read
        r["problems"].append(f"UNREADABLE: {type(e).__name__}: {e}")
        return r, None

    try:
        dat, nfo, mrk = d["dat"][0, 0], d["nfo"][0, 0], d["mrk"][0, 0]
        T = int(np.asarray(nfo["T"]).squeeze())
        fs = int(np.asarray(dat["fs"]).squeeze())
        clab = [str(np.squeeze(c)) for c in dat["clab"].ravel()]
        res = np.asarray(dat["resolution"]).ravel()
        r.update(T=T, fs=fs)
        if fs != 2500:
            r["problems"].append(f"fs={fs}")
        if clab != CLAB:
            r["problems"].append(f"clab={clab}")
        if res.size != 4:
            r["problems"].append(f"resolution has {res.size} values")
        n_nonfinite = n_rail = 0
        for i in range(1, 5):
            if f"ch{i}" not in d:
                r["problems"].append(f"missing ch{i}")
                continue
            x = np.asarray(d[f"ch{i}"]).ravel()
            if x.size != T:
                r["problems"].append(f"ch{i} length {x.size} != nfo.T {T}")
            xf = x.astype(np.float64)
            n_nonfinite += int((~np.isfinite(xf)).sum())
            n_rail += int((np.abs(xf) >= 32767).sum())
        r.update(nonfinite=n_nonfinite, rail_samples=n_rail)
        if n_nonfinite:
            r["problems"].append(f"{n_nonfinite} non-finite samples")
        eog = dict(pos=np.asarray(mrk["pos"]).ravel().astype(np.int64),
                   y=np.asarray(mrk["y"]), T=T, fs=fs)
        r["n_triggers"] = int(eog["pos"].size)
    except Exception as e:
        r["problems"].append(f"STRUCTURE: {type(e).__name__}: {e}")
        return r, None
    return r, eog


def compare(r, eog, other_path, label):
    if not other_path.exists():
        r[f"{label}_file"] = "missing"
        r["problems"].append(f"no {label} file")
        return
    try:
        o = markers(other_path)
    except Exception as e:
        r[f"{label}_file"] = f"unreadable: {e}"
        r["problems"].append(f"{label} file unreadable")
        return
    same = dict(T=o["T"] == eog["T"], pos=np.array_equal(o["pos"], eog["pos"]),
                y=np.array_equal(o["y"], eog["y"]), fs=o["fs"] == eog["fs"])
    r[f"vs_{label}"] = same
    for k, ok in same.items():
        if not ok:
            r["problems"].append(f"{k} differs from {label}"
                                 + (f" ({eog['T']} vs {o['T']})" if k == "T" else ""))


def main():
    files = sorted(EOG.glob("*.mat"))
    print(f"{len(files)} EOG .mat files in {EOG}", flush=True)
    results = []
    for n, path in enumerate(files):
        r, eog = check_eog(path)
        m = NAME.match(path.name)
        r["recording"] = m.group(1) if m else None
        r["task_paradigm"] = f"{m.group(2)}_{m.group(3)}" if m else None
        if eog is not None and m:
            compare(r, eog, EMG / f"EMG_{m.group(1)}.mat", "EMG")
            compare(r, eog, EEG / f"EEG_{m.group(1)}.mat", "EEG")
        results.append(r)
        status = "OK" if not r["problems"] else "; ".join(r["problems"])
        print(f"{n + 1:3d}/{len(files)} {path.name}: {status}", flush=True)

    # size check: bytes per sample vs task/paradigm median
    df = pd.DataFrame([dict(file=r["file"], tp=r["task_paradigm"], size=r["size_bytes"],
                            T=r.get("T")) for r in results])
    df["bps"] = df["size"] / df["T"]
    df["ratio"] = df["bps"] / df.groupby("tp")["bps"].transform("median")
    for r, ratio in zip(results, df["ratio"]):
        r["bytes_per_sample_ratio"] = None if pd.isna(ratio) else float(ratio)
        if pd.isna(ratio) or not (0.8 <= ratio <= 1.25):
            r["problems"].append(f"size outlier: bytes/sample ratio {ratio:.3f} vs task median"
                                 if not pd.isna(ratio) else "size check impossible (no nfo.T)")

    # split coverage
    have = {r["recording"] for r in results if r["recording"]}
    missing_for_split = {}
    for csv in sorted((PROJECT / "splits").glob("*.csv")):
        recs = set(pd.read_csv(csv)["recording"])
        miss = sorted(recs - have)
        if miss:
            missing_for_split[csv.stem] = miss

    bad = [r for r in results if r["problems"]]
    summary = dict(n_files=len(results), n_ok=len(results) - len(bad), n_flagged=len(bad),
                   flagged={r["file"]: r["problems"] for r in bad},
                   split_recordings_without_eog=missing_for_split,
                   bytes_per_sample_ratio_range=[float(df["ratio"].min()), float(df["ratio"].max())],
                   size_bytes_range=[int(df["size"].min()), int(df["size"].max())],
                   total_rail_samples=int(sum(r.get("rail_samples", 0) for r in results)),
                   files_with_rail_samples=int(sum(1 for r in results if r.get("rail_samples", 0))))
    with open(PROJECT / "outputs" / "eog_file_check.json", "w") as f:
        json.dump(dict(summary=summary, files=results), f, indent=2, default=str)

    print("\n" + "=" * 70)
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
