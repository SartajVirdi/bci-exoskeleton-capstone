from scipy.io import loadmat
from pathlib import Path
import numpy as np

DATASET = Path("/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData")

# Pick the first valid file automatically
for file in sorted(DATASET.glob("*.mat")):
    try:
        mat = loadmat(file)
        print("=" * 80)
        print("Inspecting:", file.name)
        print("=" * 80)
        break
    except Exception:
        continue


def inspect(obj, name, depth=0):
    indent = "    " * depth

    print(f"{indent}{name}")

    if isinstance(obj, np.ndarray):
        print(f"{indent}shape : {obj.shape}")
        print(f"{indent}dtype : {obj.dtype}")

        # MATLAB struct
        if obj.dtype.names is not None:
            s = obj[0, 0]

            print(f"{indent}FIELDS")

            for field in s.dtype.names:
                value = s[field]
                inspect(value, field, depth + 1)

        else:
            if obj.size < 20:
                print(obj)

    else:
        print(type(obj))


for key in mat.keys():

    if key.startswith("__"):
        continue

    print("\n")
    inspect(mat[key], key)
