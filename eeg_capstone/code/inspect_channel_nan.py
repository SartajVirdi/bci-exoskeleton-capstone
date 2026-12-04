import numpy as np

data = np.load("../data/processed/EEG_session2_sub4_twist_MI.npz")

X = data["X"]

bad_trials = [23,24,25,26,27,28,29,30,
              55,56,57,58,59,60,61,
              109,110,111,112,113,114,115,116]

for t in bad_trials:
    print("=" * 50)
    print("Trial", t)

    for ch in range(X.shape[1]):
        n = np.isnan(X[t, ch]).sum()

        if n > 0:
            print("Channel", ch, "NaNs:", n)
