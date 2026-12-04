import scipy.io as sio
import numpy as np
import glob

# Change this path if your raw data is elsewhere
files = glob.glob("../data/raw/*twist*MI*.mat")

if len(files) == 0:
    print("No Twist MI files found.")
    exit()

print("Found", len(files), "files\n")

for file in files:

    print("=" * 70)
    print(file)

    mat = sio.loadmat(file)

    total_nan = 0
    total_inf = 0

    for key in mat:

        if key.startswith("__"):
            continue

        obj = mat[key]

        if isinstance(obj, np.ndarray):

            if np.issubdtype(obj.dtype, np.number):

                nan = np.isnan(obj).sum()
                inf = np.isinf(obj).sum()

                total_nan += nan
                total_inf += inf

                if nan > 0 or inf > 0:
                    print(
                        f"{key:15s} "
                        f"shape={obj.shape} "
                        f"NaN={nan} "
                        f"Inf={inf}"
                    )

    print(f"TOTAL NaNs : {total_nan}")
    print(f"TOTAL Infs : {total_inf}")
