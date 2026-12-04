from dataset import EEGDataset
import numpy as np

DATASET = "/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData"

ds = EEGDataset(DATASET)

rec = ds.load_recording(0)

print("=" * 70)
print("Recording:", rec.filename)
print("=" * 70)

print("Sampling rate:", rec.fs)
print("Number of events:", len(rec.event_positions))
print("Classes:", rec.class_names)

print("\nFirst 20 event positions:")
print(rec.event_positions[:20])

print("\nFirst 20 labels:")
print(rec.labels[:20])

# Distance between consecutive events
diff = np.diff(rec.event_positions)

print("\nMinimum distance:", diff.min(), "samples")
print("Maximum distance:", diff.max(), "samples")
print("Average distance:", diff.mean(), "samples")

print("\nAverage distance in seconds:")
print(diff.mean() / rec.fs)
