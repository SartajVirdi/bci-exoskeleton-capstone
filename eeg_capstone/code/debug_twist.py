import numpy as np
import scipy.io as sio

FILE = "../data/EEG_ConvertedData/EEG_session2_sub4_twist_MI.mat"

mat = sio.loadmat(FILE)

channels = []

for i in range(60):
    channels.append(mat[f"ch{i+1}"].squeeze())

signals = np.vstack(channels)

print("Raw signal")
print("NaNs :", np.isnan(signals).sum())
print("Infs :", np.isinf(signals).sum())

fs = int(mat["nfo"]["fs"][0][0][0][0])

pos = mat["mrk"]["pos"][0][0].flatten()

epoch_len = 3 * fs

# Trial 23 (the first bad one)
p = pos[23]

epoch = signals[:, p:p+epoch_len]

print("\nEpoch")
print("NaNs :", np.isnan(epoch).sum())

usable = (epoch.shape[1] // 8) * 8

epoch = epoch[:, :usable]

epoch = epoch.reshape(60, usable // 8, 8)

epoch = epoch.mean(axis=2)

print("\nAfter downsampling")
print("NaNs :", np.isnan(epoch).sum())

print("Channel 50 NaNs:", np.isnan(epoch[50]).sum())

std = epoch.std(axis=1)

print("\nStd of channel 50:", std[50])
