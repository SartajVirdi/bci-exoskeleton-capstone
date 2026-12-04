"""
make_shared_splits.py

Build one shared split key per (task, paradigm) for EEG + EMG fusion.

- Recordings: only those with an EEG processed .npz AND an EMG .mat.
- Trials: keyed by (recording, trial_index), where trial_index is the
  0-based index into mrk.pos (identical in EEG and EMG files).
- Window: 3 s for both modalities (7500 samples @ 2500 Hz). A trial is
  usable only if it fits in BOTH recordings and EEG preprocessing kept it.
- Reaching MI: Rest dropped -> 6 classes.
- Split by recording: per subject, its 3 sessions are assigned to
  train/val/test by a permutation seeded with (SEED, subject).
  Subjects with fewer than 3 usable recordings (rule B):
    2 recordings -> one to train (seeded), the other to val or test,
                    alternating across subjects (first such subject -> val)
    1 recording  -> train

Output: ../splits/{task}_{paradigm}.csv and ../splits/summary.json
Read-only on all existing data; writes only to ../splits/.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

EEG_RAW = Path("../data/EEG_ConvertedData")
EEG_NPZ = Path("../data/processed")
EMG_RAW = Path.home() / "Downloads/emg_pipeline/data/EMG_ConvertedData"
OUT = Path("../splits")

SEED = 42
FS = 2500
WINDOW = 3 * FS
TASKS = ["multigrasp", "twist", "reaching"]
PARADIGMS = ["MI", "realMove"]
SPLITS = ["train", "val", "test"]


def read_markers(path):
    d = loadmat(path, variable_names=["mrk", "nfo", "ch1"])
    mrk = d["mrk"][0, 0]
    fs = int(np.asarray(d["nfo"][0, 0]["fs"]).squeeze())
    assert fs == FS, f"{path.name}: fs={fs}"
    pos = np.asarray(mrk["pos"]).squeeze().astype(np.int64)
    y = np.argmax(np.asarray(mrk["y"]), axis=0).astype(np.int64)
    # Some twist_MI files say "Twist_Left"/"Twist_Right"; same label order
    names = [str(np.array(c).squeeze()).replace("Twist_", "")
             for c in mrk["className"].squeeze()]
    return pos, y, names, d["ch1"].shape[0]


def eeg_kept_indices(raw_path, npz_path, drop_rest):
    """Reconstruct which mrk indices preprocess_dataset.py kept."""
    pos, y, names, n = read_markers(raw_path)
    cand = [i for i in range(len(pos))
            if not (drop_rest and y[i] == 6) and pos[i] + WINDOW <= n]
    n_kept = len(np.load(npz_path)["y"])

    if n_kept != len(cand):
        # Some trials were dropped for NaN/Inf: redo the check on raw signals
        mat = loadmat(raw_path)
        sig = np.vstack([mat[f"ch{i+1}"].squeeze() for i in range(60)])
        cand = [i for i in cand
                if np.isfinite(sig[:, pos[i]:pos[i] + WINDOW]).all()]
        assert len(cand) == n_kept, f"{raw_path.name}: cannot reconstruct kept trials"

    return np.array(cand, dtype=np.int64), pos, y, names


def main():
    OUT.mkdir(exist_ok=True)
    summary = {}

    for task in TASKS:
        for paradigm in PARADIGMS:
            tp = f"{task}_{paradigm}"
            drop_rest = tp == "reaching_MI"

            rows = []
            excluded = []

            for npz in sorted(EEG_NPZ.glob(f"EEG_session*_sub*_{tp}.npz")):
                rec = npz.stem[len("EEG_"):]
                emg_path = EMG_RAW / f"EMG_{rec}.mat"
                if not emg_path.exists():
                    excluded.append((rec, "no EMG file"))
                    continue

                eeg_idx, pos, y, names = eeg_kept_indices(
                    EEG_RAW / f"EEG_{rec}.mat", npz, drop_rest)
                pos_m, y_m, names_m, n_m = read_markers(emg_path)
                assert np.array_equal(pos, pos_m) and np.array_equal(y, y_m), rec

                emg_ok = set(np.where(pos_m + WINDOW <= n_m)[0])
                idx = [i for i in eeg_idx if i in emg_ok]
                if not idx:
                    excluded.append((rec, "no usable trials"))
                    continue

                session = int(rec.split("_")[0].replace("session", ""))
                subject = int(rec.split("_")[1].replace("sub", ""))
                npz_row = {int(t): k for k, t in enumerate(eeg_idx)}
                for i in idx:
                    rows.append(dict(recording=rec, session=session, subject=subject,
                                     trial_index=int(i), eeg_npz_index=npz_row[int(i)],
                                     mrk_pos=int(pos[i]),
                                     label=int(y[i]), class_name=names[y[i]]))

            df = pd.DataFrame(rows)

            # Assign sessions -> splits per subject
            split_of = {}
            n_recs = {}
            alternate = 0
            for subject, g in df.groupby("subject"):
                recs = sorted(g["recording"].unique())
                n_recs[int(subject)] = len(recs)
                perm = np.random.default_rng([SEED, subject]).permutation(len(recs))
                if len(recs) == 3:
                    names_ = SPLITS
                elif len(recs) == 2:
                    names_ = ["train", ["val", "test"][alternate % 2]]
                    alternate += 1
                else:
                    names_ = ["train"]
                for r, k in zip(recs, perm):
                    split_of[r] = names_[k]
            df["split"] = df["recording"].map(split_of)

            df = df.sort_values(["recording", "trial_index"]).reset_index(drop=True)
            df.to_csv(OUT / f"{tp}.csv", index=False)

            # Report
            n_classes = df["label"].nunique()
            print("=" * 72)
            print(f"{tp}   classes={n_classes} {sorted(df['class_name'].unique())}")
            print("=" * 72)
            ct = (df.groupby(["split", "class_name"]).size()
                    .unstack(fill_value=0))
            ct.insert(0, "trials", ct.sum(axis=1))
            ct.insert(0, "subjects", df.groupby("split")["subject"].nunique())
            ct.insert(0, "recordings", df.groupby("split")["recording"].nunique())
            print(ct.reindex([s for s in SPLITS + ["unassigned"] if s in ct.index]).to_string())

            k = pd.Series(n_recs).value_counts()
            print(f"Subjects with 3/2/1 recordings: "
                  f"{k.get(3, 0)}/{k.get(2, 0)}/{k.get(1, 0)}")
            assert set(df["split"]) <= set(SPLITS)
            per_rec = df.groupby("recording")["split"].nunique()
            assert (per_rec == 1).all()
            assigned = df[df["split"] != "unassigned"]
            sets = {s: set(assigned.loc[assigned["split"] == s, "recording"]) for s in SPLITS}
            overlap = any(sets[a] & sets[b] for a in SPLITS for b in SPLITS if a < b)
            print(f"Recording in >1 split: {'YES' if overlap else 'none'}")

            short = (df[df["split"] == "unassigned"].groupby("subject")["recording"]
                       .apply(lambda r: sorted(r.unique())).to_dict())
            if short:
                print("Subjects with <3 usable recordings (unassigned):")
                for s, r in short.items():
                    print(f"  sub{s}: {r}")
            for rec, why in excluded:
                print(f"Excluded {rec}: {why}")

            summary[tp] = dict(
                classes=sorted(df["class_name"].unique()),
                split_of_recording=split_of,
                unassigned_subjects={int(k): v for k, v in short.items()},
                excluded=excluded,
                counts=json.loads(ct.to_json(orient="index")),
            )

    with open(OUT / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print("\nSaved to", OUT.resolve())


if __name__ == "__main__":
    main()
