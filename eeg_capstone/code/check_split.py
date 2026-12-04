import numpy as np
from collections import Counter
from eeg_dataset import EEGTorchDataset

tasks = [
    ("multigrasp", "MI"),
    ("reaching", "MI"),
]

for task, paradigm in tasks:
    print("=" * 70)
    print(task, paradigm)

    ds = EEGTorchDataset("../data/processed", task=task, paradigm=paradigm)

    split = np.load(f"../data/splits_{task}_{paradigm}.npz")

    for name in ["train", "val", "test"]:
        idx = split[name]

        labels = []

        for i in idx:
            _, y = ds[i]
            labels.append(int(y))

        print(f"\n{name.upper()}")
        print("Samples:", len(labels))
        print(Counter(labels))
