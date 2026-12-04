import os
import numpy as np
from sklearn.model_selection import train_test_split

from eeg_dataset import EEGTorchDataset

tasks = ["multigrasp", "twist", "reaching"]
paradigms = ["MI", "realMove"]

for task in tasks:
    for paradigm in paradigms:

        print("=" * 60)
        print(task, paradigm)
        print("=" * 60)

        dataset = EEGTorchDataset(
            "../data/processed",
            task=task,
            paradigm=paradigm
        )

        indices = np.arange(len(dataset))

        train_idx, temp_idx = train_test_split(
            indices,
            test_size=0.30,
            random_state=42,
            shuffle=True
        )

        val_idx, test_idx = train_test_split(
            temp_idx,
            test_size=0.50,
            random_state=42,
            shuffle=True
        )

        save_path = f"../data/splits_{task}_{paradigm}.npz"

        np.savez(
            save_path,
            train=train_idx,
            val=val_idx,
            test=test_idx
        )

        print("Saved:", save_path)
        print("Train:", len(train_idx))
        print("Validation:", len(val_idx))
        print("Test:", len(test_idx))
        print()
