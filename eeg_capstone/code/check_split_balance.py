import numpy as np

split = np.load("../data/splits_reaching_realMove.npz")

for name in split.files:
    arr = split[name]
    print(name, arr.shape)
