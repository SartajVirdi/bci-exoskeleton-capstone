from dataset import EEGDataset
import numpy as np

dataset = EEGDataset("/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData")

print("Total recordings:", len(dataset))

for i in range(len(dataset)):
    try:
        rec = dataset.load_recording(i)

        n_nan = np.isnan(rec.signals).sum()
        n_inf = np.isinf(rec.signals).sum()

        if n_nan > 0 or n_inf > 0:
            print("=" * 60)
            print("Recording:", rec.filename)
            print("NaNs :", n_nan)
            print("Infs :", n_inf)

    except Exception as e:
        print("=" * 60)
        print("FAILED:", dataset.files[i].name)
        print(e)
