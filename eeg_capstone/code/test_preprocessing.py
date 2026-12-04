from dataset import EEGDataset
from preprocessing import extract_epochs

DATASET = "/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData"

ds = EEGDataset(DATASET)

rec = ds.load_recording(0)

X, y = extract_epochs(rec)

print("=" * 60)
print("Recording:", rec.filename)
print("=" * 60)

print("Epoch tensor shape:", X.shape)
print("Labels shape:", y.shape)

print("First label:", y[0])

print("First epoch shape:", X[0].shape)

print("Sampling rate:", rec.fs)
print("Channels:", X.shape[1])
print("Samples per epoch:", X.shape[2])
