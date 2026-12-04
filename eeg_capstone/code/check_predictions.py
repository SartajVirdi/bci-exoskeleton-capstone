import torch
import numpy as np
from collections import Counter
from torch.utils.data import DataLoader, Subset

from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet

device = "mps" if torch.backends.mps.is_available() else "cpu"

dataset = EEGTorchDataset("../data/processed",
                          task="reaching",
                          paradigm="realMove")

split = np.load("../data/splits_reaching_realMove.npz")

val_set = Subset(dataset, split["val"])

loader = DataLoader(val_set, batch_size=64, shuffle=False)

labels = []
for _, y in dataset:
    labels.append(int(y))

num_classes = len(set(labels))

model = LMDANet(channels=60, classes=num_classes).to(device)
model.load_state_dict(torch.load("../results/best_model.pt",
                                 map_location=device))

model.eval()

preds = []
truth = []

with torch.no_grad():

    for x, y in loader:

        x = x.to(device)

        out = model(x)

        p = torch.argmax(out, dim=1)

        preds.extend(p.cpu().numpy())
        truth.extend(y.numpy())

print("\nGround Truth")
print(Counter(truth))

print("\nPredictions")
print(Counter(preds))
