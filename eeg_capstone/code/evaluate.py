import argparse
import torch
import numpy as np

from torch.utils.data import DataLoader, Subset
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
)

from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet

###########################################################
# Arguments
###########################################################

parser = argparse.ArgumentParser()

parser.add_argument(
    "--task",
    choices=["multigrasp", "twist", "reaching"],
    required=True,
)

parser.add_argument(
    "--paradigm",
    choices=["MI", "realMove"],
    required=True,
)

args = parser.parse_args()

###########################################################
# Device
###########################################################

if torch.backends.mps.is_available():
    device = torch.device("mps")
elif torch.cuda.is_available():
    device = torch.device("cuda")
else:
    device = torch.device("cpu")

print("Using device:", device)

###########################################################
# Dataset
###########################################################

dataset = EEGTorchDataset(
    "../data/processed",
    task=args.task,
    paradigm=args.paradigm,
)

split = np.load(
    f"../data/splits_{args.task}_{args.paradigm}.npz"
)

test_set = Subset(dataset, split["test"])

test_loader = DataLoader(
    test_set,
    batch_size=64,
    shuffle=False,
)

###########################################################
# Number of classes
###########################################################

labels = []

for _, y in dataset:
    labels.append(int(y))

num_classes = len(np.unique(labels))

###########################################################
# Model
###########################################################

model = LMDANet(
    channels=60,
    classes=num_classes,
)

###########################################################
# Load best model
###########################################################

model_path = f"../models/{args.task}_{args.paradigm}_best.pth"

print("Loading:", model_path)

model.load_state_dict(
    torch.load(
        model_path,
        map_location=device,
    )
)

model.to(device)
model.eval()

###########################################################
# Evaluation
###########################################################

predictions = []
targets = []

with torch.no_grad():

    for x, y in test_loader:

        x = x.to(device)

        output = model(x)

        pred = torch.argmax(output, dim=1).cpu().numpy()

        predictions.extend(pred)
        targets.extend(y.numpy())

###########################################################
# Metrics
###########################################################

accuracy = accuracy_score(targets, predictions)

print("=" * 60)
print("Task      :", args.task)
print("Paradigm  :", args.paradigm)
print("=" * 60)

print("\nOverall Accuracy")
print("=" * 60)
print(f"{accuracy*100:.2f}%")

print("\nClassification Report")
print("=" * 60)

print(
    classification_report(
        targets,
        predictions,
        digits=4,
        zero_division=0,
    )
)

print("\nConfusion Matrix")
print("=" * 60)

print(
    confusion_matrix(
        targets,
        predictions,
    )
)
