import numpy as np
from collections import Counter
from dataset import EEGTorchDataset

tasks = ["multigrasp", "reaching"]

for task in tasks:
    print("=" * 70)
    print(f"TASK: {task.upper()} | PARADIGM: MI")
    print("=" * 70)

    dataset = EEGTorchDataset(
        "../data/processed",
        task=task,
        paradigm="MI"
    )

    print(f"Total samples : {len(dataset)}")

    X, y = dataset[0]

    print(f"Input shape   : {tuple(X.shape)}")
    print(f"Data type     : {X.dtype}")
    print(f"Label type    : {type(y)}")

    labels = []

    for i in range(len(dataset)):
        x, label = dataset[i]

        labels.append(int(label))

        if np.isnan(x.numpy()).any():
            print(f"NaN found in sample {i}")
            break

        if np.isinf(x.numpy()).any():
            print(f"Inf found in sample {i}")
            break

    labels = np.array(labels)

    print("\nUnique classes :", np.unique(labels))
    print("Number classes :", len(np.unique(labels)))
    print("Class counts   :")

    for k, v in sorted(Counter(labels).items()):
        print(f"  Class {k}: {v}")

    print("\nStatistics")
    print("Mean :", float(X.mean()))
    print("Std  :", float(X.std()))
    print("Min  :", float(X.min()))
    print("Max  :", float(X.max()))

    print()
