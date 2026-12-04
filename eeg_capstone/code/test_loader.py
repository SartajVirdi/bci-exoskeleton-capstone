from eeg_dataset import EEGTorchDataset

dataset = EEGTorchDataset(
    "../data/processed",
    task="multigrasp",
    paradigm="MI",
)

print()

print("Dataset size:", len(dataset))

x, y = dataset[0]

print()

print("Input shape:", x.shape)

print("Label:", y)
