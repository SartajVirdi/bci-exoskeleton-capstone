import os
import numpy as np
import torch
from collections import Counter
from eeg_dataset import EEGTorchDataset

print("=" * 70)
print("REACHING REAL MOVEMENT DATASET AUDIT")
print("=" * 70)

dataset = EEGTorchDataset(
    "../data/processed",
    task="reaching",
    paradigm="realMove"
)

print(f"\nTotal trials : {len(dataset)}")

# -------------------------------------------------------
# Basic statistics
# -------------------------------------------------------

labels = []
nan_total = 0
inf_total = 0

mins = []
maxs = []
means = []
stds = []

print("\nScanning dataset...")

for i in range(len(dataset)):
    x, y = dataset[i]

    if torch.is_tensor(x):
        x = x.numpy()

    labels.append(int(y))

    nan_total += np.isnan(x).sum()
    inf_total += np.isinf(x).sum()

    mins.append(np.min(x))
    maxs.append(np.max(x))
    means.append(np.mean(x))
    stds.append(np.std(x))

print("\nDone.")

print("\n" + "=" * 70)
print("DATA CHECK")
print("=" * 70)

print("NaNs           :", nan_total)
print("Infs           :", inf_total)

print("Global Min     :", np.min(mins))
print("Global Max     :", np.max(maxs))

print("Mean(mean)     :", np.mean(means))
print("Mean(std)      :", np.mean(stds))

# -------------------------------------------------------
# Labels
# -------------------------------------------------------

print("\n" + "=" * 70)
print("LABEL CHECK")
print("=" * 70)

counter = Counter(labels)

print("Unique labels :", sorted(counter.keys()))
print("Number classes:", len(counter))

print("\nDistribution")

for k in sorted(counter):
    print(f"Class {k:2d}: {counter[k]}")

# -------------------------------------------------------
# First sample
# -------------------------------------------------------

print("\n" + "=" * 70)
print("FIRST SAMPLE")
print("=" * 70)

x, y = dataset[0]

if torch.is_tensor(x):
    x = x.numpy()

print("Shape :", x.shape)
print("Label :", y)

print("Mean  :", np.mean(x))
print("Std   :", np.std(x))
print("Min   :", np.min(x))
print("Max   :", np.max(x))

# -------------------------------------------------------
# Zero variance channels
# -------------------------------------------------------

print("\n" + "=" * 70)
print("ZERO VARIANCE CHANNELS")
print("=" * 70)

bad_channels = []

for ch in range(x.shape[0]):
    s = np.std(x[ch])
    if s < 1e-8:
        bad_channels.append(ch)

if bad_channels:
    print("Zero variance channels:", bad_channels)
else:
    print("None")

# -------------------------------------------------------
# Random sample inspection
# -------------------------------------------------------

print("\n" + "=" * 70)
print("RANDOM SAMPLE CHECK")
print("=" * 70)

indices = np.random.choice(len(dataset), 5, replace=False)

for idx in indices:
    x, y = dataset[idx]

    if torch.is_tensor(x):
        x = x.numpy()

    print(f"\nSample {idx}")
    print("Label:", y)
    print("Shape:", x.shape)
    print("Mean :", np.mean(x))
    print("Std  :", np.std(x))
    print("NaNs :", np.isnan(x).sum())
    print("Infs :", np.isinf(x).sum())

print("\n" + "=" * 70)
print("PROCESSED FILES")
print("=" * 70)

root = "../data/processed"

count = 0

for file in sorted(os.listdir(root)):
    if "reaching" in file.lower() and "real" in file.lower():
        print(file)
        count += 1

print("\nFiles found:", count)

print("\n" + "=" * 70)
print("AUDIT COMPLETE")
print("=" * 70)
