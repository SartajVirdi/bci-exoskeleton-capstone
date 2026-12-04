from pathlib import Path
from scipy.io import loadmat
import numpy as np

DATASET = Path("/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData")

files = sorted(DATASET.glob("*.mat"))

print("=" * 80)
print(f"Found {len(files)} MAT files")
print("=" * 80)

good = 0
bad = 0


def inspect_struct(name, obj):
    """Pretty print MATLAB struct contents"""

    print(f"\n{name}")

    if not isinstance(obj, np.ndarray):
        print(type(obj))
        return

    if obj.dtype.names is None:
        print("shape:", obj.shape)
        print("dtype:", obj.dtype)
        return

    s = obj[0, 0]

    print("Fields:")

    for field in s.dtype.names:

        value = s[field]

        print(f"  {field:20s}", end=" ")

        if isinstance(value, np.ndarray):
            print(value.shape, value.dtype)
        else:
            print(type(value))


for file in files:

    print("\n" + "=" * 80)
    print(file.name)

    try:

        mat = loadmat(file)

        good += 1

        print("✓ Successfully loaded")

        # Only inspect first 3 good files in detail
        if good <= 3:

            print("\nTop-level variables:")

            for key in mat:

                if key.startswith("__"):
                    continue

                value = mat[key]

                print(f"{key:15s}", end=" ")

                if isinstance(value, np.ndarray):
                    print(value.shape, value.dtype)
                else:
                    print(type(value))

            if "mrk" in mat:
                inspect_struct("mrk", mat["mrk"])

            if "nfo" in mat:
                inspect_struct("nfo", mat["nfo"])

            if "mnt" in mat:
                inspect_struct("mnt", mat["mnt"])

            if "dat" in mat:
                inspect_struct("dat", mat["dat"])

    except Exception as e:

        bad += 1

        print("✗ Corrupted file")
        print(e)

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

print("Total files     :", len(files))
print("Valid files     :", good)
print("Corrupted files :", bad)

