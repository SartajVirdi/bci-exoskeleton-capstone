import numpy as np
from pathlib import Path

folder = Path("../data/processed")

for file in sorted(folder.glob("*twist_MI*.npz")):
    data = np.load(file)

    X = data["X"]

    n_nan = np.isnan(X).sum()

    if n_nan > 0:
        print("=" * 60)
        print(file.name)
        print("Shape:", X.shape)
        print("NaNs :", n_nan)
