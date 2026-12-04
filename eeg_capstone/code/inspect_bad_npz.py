import numpy as np

data = np.load("../data/processed/EEG_session2_sub4_twist_MI.npz")

X = data["X"]
y = data["y"]

print("Shape:", X.shape)

for i in range(len(X)):
    n = np.isnan(X[i]).sum()

    if n > 0:
        print(f"Trial {i}: {n} NaNs  Label={y[i]}")
