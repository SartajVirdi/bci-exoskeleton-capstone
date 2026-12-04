"""
combine_dataset.py

Combine processed EEG recordings into one dataset per
(task, paradigm).

Output:
processed_combined/
    multigrasp_realMove.npz
    multigrasp_MI.npz
    twist_realMove.npz
    twist_MI.npz
    reaching_realMove.npz
    reaching_MI.npz
"""

from pathlib import Path
import numpy as np

INPUT = Path("../data/processed")
OUTPUT = Path("../data/processed_combined")

OUTPUT.mkdir(exist_ok=True)

groups = {
    "multigrasp_realMove": [],
    "multigrasp_MI": [],
    "twist_realMove": [],
    "twist_MI": [],
    "reaching_realMove": [],
    "reaching_MI": [],
}

for file in sorted(INPUT.glob("*.npz")):

    name = file.stem

    for key in groups:
        if key in name:
            groups[key].append(file)

print()

for key, files in groups.items():

    print("=" * 60)
    print(key)
    print("Files:", len(files))

    X_all = []
    y_all = []
    subject_all = []

    for f in files:

        d = np.load(f)

        X = d["X"]
        y = d["y"]

        # Extract subject number from filename
        # Example:
        # EEG_session2_sub14_twist_MI

        parts = f.stem.split("_")

        subject = None

        for p in parts:
            if p.startswith("sub"):
                subject = int(p[3:])
                break

        X_all.append(X)
        y_all.append(y)

        subject_all.append(
            np.full(len(y), subject)
        )

    if len(X_all) == 0:
        continue

    X_all = np.concatenate(X_all)
    y_all = np.concatenate(y_all)
    subject_all = np.concatenate(subject_all)

    outfile = OUTPUT / f"{key}.npz"

    np.savez_compressed(
        outfile,
        X=X_all,
        y=y_all,
        subject=subject_all,
    )

    print("Saved:", outfile.name)
    print("Trials :", len(y_all))
    print("Shape  :", X_all.shape)

print("\nFinished.")
