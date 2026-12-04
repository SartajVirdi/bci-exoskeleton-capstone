import numpy as np
from collections import Counter
from eeg_dataset import EEGTorchDataset

dataset = EEGTorchDataset(
    "../data/processed",
    task="reaching",
    paradigm="realMove"
)

split = np.load("../data/splits_reaching_realMove.npz")

for split_name in ["train", "val", "test"]:
    print("\n" + "=" * 60)
    print(split_name.upper())
    print("=" * 60)

    indices = split[split_name]

    labels = []

    for idx in indices:
        _, y = dataset[int(idx)]
        labels.append(int(y))

    counter = Counter(labels)

    total = len(labels)

    print(f"Samples: {total}")

    for cls in sorted(counter):
        print(
            f"Class {cls}: {counter[cls]:5d} "
            f"({100*counter[cls]/total:6.2f}%)"
        )
