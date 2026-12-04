"""
emgcnn_noref.py  (~/Downloads/emg_pipeline/venv/bin/python)  -- TRAIN + VAL only.

EMG CNN, tag "noref": EMG_1..EMG_6 (EMG_ref dropped), otherwise the run_final.sh recipe:
  --split-key --norm recording --bp-high 450 --epochs 30 --seed 42 --no-mixed-precision
plus --no-test. Calls the unmodified emg_pipeline train.train_one, with:
  - emg_train.PROJECT -> outputs/emg_ablation/sandbox, so the checkpoint
    (sandbox/models/emg_<tp>_noref_best.weights.h5) and val probs
    (sandbox/outputs/preds/emg_<tp>_noref_val.npz) never touch models/ or outputs/preds/;
  - sandbox/splits/<tp>.csv = copy of the shared key with TEST rows removed
    (test windows are never loaded);
  - load_split_key wrapped to drop channel 7 (EMG_ref). normalize_recording filters and
    z-scores each channel independently, so dropping after it equals dropping before it.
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
import pandas as pd  # noqa: E402

spec = importlib.util.spec_from_file_location("emg_train", EMG_SCRIPTS / "train.py")
emg_train = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emg_train)

REAL = Path(__file__).resolve().parents[3]
ABL = REAL / "outputs/emg_ablation"
SANDBOX = ABL / "sandbox"

parser = argparse.ArgumentParser()
parser.add_argument("--task", required=True)
parser.add_argument("--paradigm", required=True)
args = parser.parse_args()
tp = f"{args.task}_{args.paradigm}"

(SANDBOX / "splits").mkdir(parents=True, exist_ok=True)
key = pd.read_csv(REAL / "splits" / f"{tp}.csv")
key[key["split"] != "test"].to_csv(SANDBOX / "splits" / f"{tp}.csv", index=False)
emg_train.PROJECT = SANDBOX

_orig = emg_train.load_split_key


def load_split_key_noref(*a, **k):
    X, y, key, names = _orig(*a, **k)
    assert X.shape[1] == 7 and "test" not in set(key["split"])
    print(f"  noref: dropping channel 7 (EMG_ref); X {X.shape} -> {X[:, :6].shape}")
    return np.ascontiguousarray(X[:, :6]), y, key, names


emg_train.load_split_key = load_split_key_noref
emg_train.set_seeds(42)
r = emg_train.train_one(task=args.task, paradigm=args.paradigm,
                        data_dir=str(EMG_SCRIPTS.parent / "data/EMG_ConvertedData"),
                        output_dir=str(ABL / "emg_runs"), epochs=30, batch_size=32, lr=1e-3,
                        use_mixed_precision=False, split_key=True, norm="recording",
                        tag="noref", no_test=True, bp_high=450)
print("VAL balanced accuracy (noref):", r["val_balanced_accuracy"])
