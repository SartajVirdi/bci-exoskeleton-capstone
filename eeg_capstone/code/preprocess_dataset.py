import numpy as np
import scipy.io as sio
from pathlib import Path

# ==========================================================
# Paths
# ==========================================================

RAW_DATA = Path("../data/EEG_ConvertedData")
OUTPUT = Path("../data/processed")

OUTPUT.mkdir(parents=True, exist_ok=True)

# ==========================================================
# Helper
# ==========================================================

def downsample_block_average(signal, factor=8):

    n_channels, n_samples = signal.shape

    usable = (n_samples // factor) * factor
    signal = signal[:, :usable]

    signal = signal.reshape(
        n_channels,
        usable // factor,
        factor
    )

    return signal.mean(axis=2)


def safe_zscore(epoch):

    mean = epoch.mean(axis=1, keepdims=True)
    std = epoch.std(axis=1, keepdims=True)

    std[std < 1e-8] = 1.0

    return (epoch - mean) / std


# ==========================================================
# Process
# ==========================================================

files = sorted(RAW_DATA.glob("*.mat"))

print(f"\nFound {len(files)} recordings\n")

processed = 0
failed = 0

for file in files:

    try:

        mat = sio.loadmat(file)

        fs = int(mat["nfo"]["fs"][0][0][0][0])

        ####################################################
        # Signals
        ####################################################

        channels = []

        for i in range(60):
            channels.append(
                mat[f"ch{i+1}"].squeeze()
            )

        signals = np.vstack(channels)

        ####################################################
        # Markers
        ####################################################

        pos = mat["mrk"]["pos"][0][0].flatten()

        labels = np.argmax(
            mat["mrk"]["y"][0][0],
            axis=0
        )

        ####################################################
        # Epoch extraction
        ####################################################

        epoch_len = 3 * fs

        epochs = []
        good_labels = []

        skipped = 0

        is_reaching_mi = (
            "reaching" in file.stem.lower()
            and "mi" in file.stem.lower()
        )

        for p, lab in zip(pos, labels):

            ################################################
            # Remove REST ONLY for Reaching MI
            ################################################

            if is_reaching_mi and lab == 6:
                continue

            if p + epoch_len > signals.shape[1]:
                continue

            epoch = signals[:, p:p + epoch_len]

            epoch = downsample_block_average(epoch, factor=8)

            epoch = safe_zscore(epoch)

            if np.isnan(epoch).any() or np.isinf(epoch).any():
                skipped += 1
                continue

            epochs.append(epoch.astype(np.float32))
            good_labels.append(lab)

        epochs = np.asarray(epochs, dtype=np.float32)
        good_labels = np.asarray(good_labels, dtype=np.int64)

        ####################################################
        # Remap labels for Reaching MI
        ####################################################

        if is_reaching_mi:

            unique = sorted(np.unique(good_labels))

            mapping = {
                old: new
                for new, old in enumerate(unique)
            }

            good_labels = np.array(
                [mapping[x] for x in good_labels],
                dtype=np.int64
            )

        ####################################################
        # Save
        ####################################################

        outfile = OUTPUT / (file.stem + ".npz")

        np.savez_compressed(
            outfile,
            X=epochs,
            y=good_labels
        )

        processed += 1

        print(
            f"{processed:3d}",
            file.name,
            epochs.shape,
            f"(Skipped {skipped})"
        )

    except Exception as e:

        failed += 1

        print("FAILED:", file.name)
        print(e)

print("\n==============================")
print("Finished")
print("==============================")
print("Processed :", processed)
print("Failed    :", failed)