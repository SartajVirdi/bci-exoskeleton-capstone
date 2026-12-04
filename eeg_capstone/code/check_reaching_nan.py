import numpy as np
from eeg_dataset import EEGTorchDataset

dataset = EEGTorchDataset(
    "../data/processed",
    task="reaching",
    paradigm="MI"
)

print("Loaded", len(dataset), "trials")

nan_count = 0
inf_count = 0

for i in range(len(dataset)):
    x, y = dataset[i]

    nan_count += np.isnan(x.numpy()).sum()
    inf_count += np.isinf(x.numpy()).sum()

print("=" * 60)
print("NaNs :", nan_count)
print("Infs :", inf_count)
