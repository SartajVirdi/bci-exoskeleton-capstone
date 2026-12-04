import numpy as np
from eeg_dataset import EEGTorchDataset

dataset = EEGTorchDataset(
    "../data/processed",
    task="twist",
    paradigm="MI"
)

print("=" * 60)
print("Dataset size:", len(dataset))
print("=" * 60)

X_all = []
y_all = []

for i in range(len(dataset)):
    x, y = dataset[i]
    X_all.append(x.numpy())
    y_all.append(int(y))

X = np.stack(X_all)
y = np.array(y_all)

print("Shape :", X.shape)
print("Labels:", np.unique(y))
print("NaNs  :", np.isnan(X).sum())
print("Infs  :", np.isinf(X).sum())
print("Min   :", X.min())
print("Max   :", X.max())
print("Mean  :", X.mean())
print("Std   :", X.std())
