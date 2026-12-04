"""
emgcnn_ctrl7.py  (~/Downloads/emg_pipeline/venv/bin/python)  -- TRAIN + VAL only.

Control for emgcnn_noref.py: EMG CNN with all 7 channels (EMG_1..6 + EMG_ref), tag "ctrl7",
same recipe and same sandbox as the noref run:
  --split-key --norm recording --bp-high 450 --epochs 30 --seed 42 --no-mixed-precision --no-test
  - emg_train.PROJECT -> outputs/emg_ablation/sandbox (checkpoint + val probs stay there);
  - sandbox/splits/<tp>.csv = shared key with TEST rows removed;
  - EarlyStopping replaced by a no-op so all 30 epochs run. (In the noref run EarlyStopping
    was configured but never triggered, so it also ran 30 epochs; ES only acts when it stops.)
The checkpoint is still the best-on-VAL epoch (BalancedAccuracyCheckpoint, unchanged).
"""

import argparse
import importlib.util
import os
import sys
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
EMG_SCRIPTS = Path.home() / "Downloads/emg_pipeline/scripts"
sys.path.insert(0, str(EMG_SCRIPTS))

import pandas as pd  # noqa: E402

spec = importlib.util.spec_from_file_location("emg_train", EMG_SCRIPTS / "train.py")
emg_train = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emg_train)
tf = emg_train.tf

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


class NoEarlyStopping(tf.keras.callbacks.Callback):
    def __init__(self, **kwargs):
        super().__init__()
        self.monitor = kwargs.get("monitor")


tf.keras.callbacks.EarlyStopping = NoEarlyStopping   # in-process only

_orig = emg_train.load_split_key


def load_split_key_checked(*a, **k):
    X, y, key, names = _orig(*a, **k)
    assert X.shape[1] == 7 and "test" not in set(key["split"])
    print(f"  ctrl7: keeping all 7 channels; X {X.shape}")
    return X, y, key, names


emg_train.load_split_key = load_split_key_checked
emg_train.set_seeds(42)
r = emg_train.train_one(task=args.task, paradigm=args.paradigm,
                        data_dir=str(EMG_SCRIPTS.parent / "data/EMG_ConvertedData"),
                        output_dir=str(ABL / "emg_runs"), epochs=30, batch_size=32, lr=1e-3,
                        use_mixed_precision=False, split_key=True, norm="recording",
                        tag="ctrl7", no_test=True, bp_high=450)
print("VAL balanced accuracy (ctrl7, best epoch):", r["val_balanced_accuracy"])
