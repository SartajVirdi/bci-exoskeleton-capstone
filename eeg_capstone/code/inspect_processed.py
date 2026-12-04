from pathlib import Path
import numpy as np

root = Path("../data/processed")

for file in sorted(root.glob("*.npz")):
    print("=" * 80)
    print(file.name)

    d = np.load(file)

    X = d["X"]
    y = d["y"]

    print("X shape :", X.shape)
    print("y shape :", y.shape)

    print("dtype   :", X.dtype)

    print("Mean    :", float(X.mean()))
    print("Std     :", float(X.std()))
    print("Min     :", float(X.min()))
    print("Max     :", float(X.max()))

    print("Classes :", np.unique(y))
    print("Counts  :", np.bincount(y))

    print("NaNs    :", np.isnan(X).sum())
    print("Infs    :", np.isinf(X).sum())

    print()
