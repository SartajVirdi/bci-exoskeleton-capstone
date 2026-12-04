"""
dataset.py

Loads EEG recordings from the recovered GigaDB dataset.

Author: Sartaj Singh Virdi
"""

from pathlib import Path
from scipy.io import loadmat
import numpy as np


class EEGRecording:
    """
    Stores one recording.
    """

    def __init__(
        self,
        signals,
        event_positions,
        labels,
        class_names,
        fs,
        channel_names,
        filename,
    ):

        self.signals = signals
        self.event_positions = event_positions
        self.labels = labels
        self.class_names = class_names
        self.fs = fs
        self.channel_names = channel_names
        self.filename = filename


class EEGDataset:

    def __init__(self, root):

        self.root = Path(root)

        self.files = sorted(self.root.glob("*.mat"))

    def __len__(self):

        return len(self.files)

    def _decode_strings(self, arr):

        names = []

        for x in arr[0]:
            try:
                names.append(str(x[0]))
            except Exception:
                names.append(str(x))

        return names

    def load_recording(self, index):

        file = self.files[index]

        mat = loadmat(file)

        ###########################################
        # EEG channels
        ###########################################

        channels = []

        for i in range(1, 61):

            channels.append(
                mat[f"ch{i}"].astype(np.float32).squeeze()
            )

        signals = np.stack(channels)

        ###########################################
        # Marker structure
        ###########################################

        mrk = mat["mrk"][0, 0]

        pos = mrk["pos"].squeeze()

        y = mrk["y"]

        labels = np.argmax(y, axis=0)

        class_names = self._decode_strings(
            mrk["className"]
        )

        ###########################################
        # Info
        ###########################################

        nfo = mat["nfo"][0, 0]

        fs = int(nfo["fs"][0, 0])

        channel_names = self._decode_strings(
            nfo["clab"]
        )

        return EEGRecording(

            signals=signals,

            event_positions=pos,

            labels=labels,

            class_names=class_names,

            fs=fs,

            channel_names=channel_names,

            filename=file.name,
        )


if __name__ == "__main__":

    DATASET = "/Users/taz/Projects/EEG_Capstone/data/EEG_ConvertedData"

    dataset = EEGDataset(DATASET)

    print("=" * 60)

    print("Number of recordings:", len(dataset))

    print("=" * 60)

    rec = dataset.load_recording(0)

    print("Recording:", rec.filename)

    print("Signals shape:", rec.signals.shape)

    print("Sampling rate:", rec.fs)

    print("Events:", len(rec.event_positions))

    print("Classes:", rec.class_names)

    print("First 10 labels:", rec.labels[:10])

    print("First 10 positions:", rec.event_positions[:10])

    print("First 10 channels:")

    print(rec.channel_names[:10])
