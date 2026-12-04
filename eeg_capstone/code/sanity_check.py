import torch
from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet

dataset = EEGTorchDataset(
    "../data/processed",
    task="reaching",
    paradigm="realMove"
)

model = LMDANet(channels=60, classes=4)

# Find a sample with label >= 4
for i in range(len(dataset)):
    x, y = dataset[i]
    if y.item() >= 4:
        print("Found label:", y.item())
        x = x.unsqueeze(0)

        out = model(x)
        print("Output shape:", out.shape)

        loss = torch.nn.CrossEntropyLoss()(out, y.unsqueeze(0))
        print(loss)
        break

