from dataset import EEGDataset
import numpy as np

dataset = EEGDataset("/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData")

# Find the recording by filename
target = "EEG_session2_sub4_twist_MI.mat"

for i in range(len(dataset)):
    if dataset.files[i].name == target:
        rec = dataset.load_recording(i)

        ch = rec.signals[50]

        print("Channel 50")
        print("NaNs :", np.isnan(ch).sum())
        print("Infs :", np.isinf(ch).sum())
        print("Length:", len(ch))

        if np.isnan(ch).sum() > 0:
            idx = np.where(np.isnan(ch))[0]
            print("First NaN index:", idx[0])
            print("Last NaN index :", idx[-1])

        break
