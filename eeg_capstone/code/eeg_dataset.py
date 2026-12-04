"""
eeg_dataset.py

PyTorch Dataset for processed EEG recordings.
"""

from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset


class EEGTorchDataset(Dataset):

    def __init__(
        self,
        root,
        task=None,
        paradigm=None,
    ):

        self.samples = []
        self.cache = {}

        root = Path(root)

        files = sorted(root.glob("*.npz"))

        for file in files:

            name = file.stem

            if task is not None and task not in name:
                continue

            if paradigm is not None and paradigm not in name:
                continue

            data = np.load(file)

            X = data["X"].astype(np.float32)
            y = data["y"].astype(np.int64)

            # Cache this file in RAM
            self.cache[file] = (X, y)

            for idx in range(len(y)):
                self.samples.append((file, idx))

        print(f"Loaded {len(self.samples)} trials.")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):

        file, trial = self.samples[index]

        X, y = self.cache[file]

        x = torch.from_numpy(X[trial])
        label = torch.tensor(y[trial], dtype=torch.long)

        return x, label

    def get_labels(self):

        labels = []

        for _, y in self.cache.values():
            labels.extend(y.tolist())

        return np.array(labels)