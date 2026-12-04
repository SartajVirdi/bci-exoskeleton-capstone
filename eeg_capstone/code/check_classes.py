from dataset import EEGDataset

dataset = EEGDataset("../data/EEG_ConvertedData")

for i in range(len(dataset)):
    try:
        rec = dataset.load_recording(i)

        if "reaching" in rec.filename.lower() and "MI" in rec.filename:
            print("=" * 60)
            print("File:", rec.filename)
            print("Classes:", rec.class_names)
            break

    except Exception:
        continue
