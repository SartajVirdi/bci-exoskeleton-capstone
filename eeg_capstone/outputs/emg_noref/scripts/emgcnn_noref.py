"""
emgcnn_noref.py  (~/Downloads/emg_pipeline/venv/bin/python)

Declared 6-electrode re-run of emg_cnn (tag "noref"): EMG_1..EMG_6, EMG_ref dropped.
Everything else = the frozen "final" recipe (outputs/logs/run_final.sh):
  --split-key --norm recording --bp-high 450 --epochs 30 --seed 42 --no-mixed-precision
  (50 Hz notch, 20-450 Hz, per-recording z-score, SMOTE on train, val-balanced-accuracy
  checkpoint, EarlyStopping patience 10 with restore_best_weights, ReduceLROnPlateau).
TEST is predicted once by train_one (declared second look).

Calls the unmodified emg_pipeline train.train_one with:
  - emg_train.PROJECT -> outputs/emg_noref/cnn_sandbox (its splits/ is a symlink to the shared
    key), so the checkpoint goes to cnn_sandbox/models/ and val/test probs to
    cnn_sandbox/outputs/preds/; nothing is written to models/ or outputs/preds/;
  - load_split_key wrapped to drop channel 7 (EMG_ref) after per-channel recording
    normalisation (filter + z-score are per channel, so this equals dropping before).
Usage: python emgcnn_noref.py --task multigrasp --paradigm realMove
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

REAL = Path(__file__).resolve().parents[3]
BASE = REAL / "outputs/emg_noref"
SANDBOX = BASE / "cnn_sandbox"

parser = argparse.ArgumentParser()
parser.add_argument("--task", required=True)
parser.add_argument("--paradigm", required=True)
args = parser.parse_args()

assert (SANDBOX / "splits").resolve() == (REAL / "splits").resolve()
emg_train.PROJECT = SANDBOX
_orig = emg_train.load_split_key


def load_split_key_noref(*a, **k):
    X, y, key, names = _orig(*a, **k)
    assert X.shape[1] == 7
    print(f"  noref: dropping channel 7 (EMG_ref); X {X.shape} -> {X[:, :6].shape}")
    return np.ascontiguousarray(X[:, :6]), y, key, names


emg_train.load_split_key = load_split_key_noref
emg_train.set_seeds(42)
emg_train.train_one(task=args.task, paradigm=args.paradigm,
                    data_dir=str(EMG_SCRIPTS.parent / "data/EMG_ConvertedData"),
                    output_dir=str(BASE / "emg_runs"), epochs=30, batch_size=32, lr=1e-3,
                    use_mixed_precision=False, split_key=True, norm="recording",
                    tag="noref", no_test=False, bp_high=450)
