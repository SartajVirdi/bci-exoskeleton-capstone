"""
preprocessing.py

Extract epochs from continuous EEG recordings.
"""

import numpy as np


def extract_epochs(recording, epoch_seconds=3.0):
    """
    Extract epochs beginning at each event marker.

    Parameters
    ----------
    recording : EEGRecording
    epoch_seconds : float

    Returns
    -------
    X : ndarray
        Shape = (trials, channels, samples)

    y : ndarray
        Integer labels
    """

    fs = recording.fs

    epoch_samples = int(epoch_seconds * fs)

    X = []
    y = []

    total_samples = recording.signals.shape[1]

    for pos, label in zip(recording.event_positions,
                          recording.labels):

        start = int(pos)
        end = start + epoch_samples

        if end > total_samples:
            continue

        epoch = recording.signals[:, start:end]

        X.append(epoch)
        y.append(label)

    X = np.asarray(X, dtype=np.float32)
    y = np.asarray(y, dtype=np.int64)

    return X, y
