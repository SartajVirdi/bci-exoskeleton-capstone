from eeg_dataset import EEGTorchDataset
from sklearn.model_selection import train_test_split
import numpy as np

###########################################################
# Load Reaching MI dataset
###########################################################

dataset = EEGTorchDataset(
    "../data/processed",
    task="reaching",
    paradigm="MI"
)

labels = dataset.get_labels()

indices = np.arange(len(dataset))

###########################################################
# Stratified split
###########################################################

train_idx, temp_idx = train_test_split(
    indices,
    test_size=0.30,
    random_state=42,
    stratify=labels
)

temp_labels = labels[temp_idx]

val_idx, test_idx = train_test_split(
    temp_idx,
    test_size=0.50,
    random_state=42,
    stratify=temp_labels
)

###########################################################
# Summary
###########################################################

print("=" * 60)
print("Total      :", len(dataset))
print("Train      :", len(train_idx))
print("Validation :", len(val_idx))
print("Test       :", len(test_idx))
print("=" * 60)

###########################################################
# Save
###########################################################

np.savez(
    "../data/splits_reaching_MI.npz",
    train=train_idx,
    val=val_idx,
    test=test_idx,
)

print("Saved ../data/splits_reaching_MI.npz")
