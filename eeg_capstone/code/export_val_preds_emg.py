"""
export_val_preds_emg.py

Load saved EMG checkpoints (shared split key) and save VAL-set softmax
probs to ../outputs/preds/emg_<task>_<paradigm>_val.npz.
Also recomputes test probs and checks them against the saved test .npz.

Run with the EMG venv:
  ~/Downloads/emg_pipeline/venv/bin/python export_val_preds_emg.py --task twist --paradigm MI realMove

Reuses load_split_key / preprocessing from the EMG pipeline's train.py,
loaded by file path (this folder has its own, unrelated train.py).
"""

import argparse
import importlib.util
import os
import sys
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

EMG_SCRIPTS = Path.home() / "Downloads/emg_pipeline/scripts"
sys.path.insert(0, str(EMG_SCRIPTS))

import numpy as np  # noqa: E402

spec = importlib.util.spec_from_file_location("emg_train", EMG_SCRIPTS / "train.py")
emg_train = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emg_train)

from lmda_net import build_lmda_net  # noqa: E402
from preprocess import preprocess_pipeline  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="twist")
parser.add_argument("--paradigm", nargs="+", default=["MI", "realMove"])
args = parser.parse_args()

DATA = EMG_SCRIPTS.parent / "data/EMG_ConvertedData"
PROJECT = emg_train.PROJECT
PREDS = PROJECT / "outputs/preds"

for paradigm in args.paradigm:
    tp = f"{args.task}_{paradigm}"
    print("=" * 60, "\n", tp)

    X, y, key, class_names = emg_train.load_split_key(DATA, args.task, paradigm)
    X = preprocess_pipeline(X, downsample=True, normalize=True)

    model = build_lmda_net(n_channels=X.shape[1], n_samples=X.shape[-1],
                           n_classes=len(class_names))
    model.load_weights(str(PROJECT / "models" / f"emg_{tp}_best.weights.h5"))

    s = key["split"].to_numpy()

    # Sanity check: reproduce the saved test probs
    saved = np.load(PREDS / f"emg_{tp}.npz")
    assert np.array_equal(saved["recording"], key.loc[s == "test", "recording"].to_numpy().astype(str))
    assert np.array_equal(saved["trial_index"], key.loc[s == "test", "trial_index"].to_numpy())
    test_probs = model.predict(X[s == "test"], batch_size=32, verbose=0).astype(np.float32)
    print(f"test probs reproduce saved file: max |diff| = "
          f"{np.abs(test_probs - saved['probs']).max():.2e}")
    assert np.allclose(test_probs, saved["probs"], atol=1e-4)

    val_probs = model.predict(X[s == "val"], batch_size=32, verbose=0).astype(np.float32)
    out = PREDS / f"emg_{tp}_val.npz"
    np.savez(out, probs=val_probs, labels=y[s == "val"],
             recording=key.loc[s == "val", "recording"].to_numpy().astype(str),
             trial_index=key.loc[s == "val", "trial_index"].to_numpy())
    print(f"saved {out}  probs={val_probs.shape}")
