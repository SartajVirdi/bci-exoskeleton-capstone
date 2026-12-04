"""Settings for fusion-service. Every value can be overridden with an env var."""

import os
from pathlib import Path

# Default: <repo>/eeg_capstone (this file is <repo>/biomove/fusion-service/config.py).
_REPO_ROOT = Path(__file__).resolve().parents[2]
EEG_CAPSTONE_DIR = Path(
    os.environ.get("EEG_CAPSTONE_DIR", str(_REPO_ROOT / "eeg_capstone"))
).expanduser()

PORT = int(os.environ.get("FUSION_PORT", "5002"))

# Replay pacing: the real gap between consecutive trials (mrk_pos difference),
# capped at MAX_GAP_S, divided by REPLAY_SPEED. FIRST_WINDOW_DELAY_S is used
# for the first window of each recording (no previous trial).
REPLAY_SPEED = float(os.environ.get("REPLAY_SPEED", "1.0"))
MAX_GAP_S = float(os.environ.get("MAX_GAP_S", "5.0"))
FIRST_WINDOW_DELAY_S = float(os.environ.get("FIRST_WINDOW_DELAY_S", "1.0"))

# Frozen 5-branch test predictions with 6-electrode ("noref") EMG. This folder
# holds the exact files (symlinks) behind fusion_final_eog_test_noref.json:
# EEG and EOG point to outputs/preds/, both EMG branches to the noref runs.
PREDS_DIR = EEG_CAPSTONE_DIR / "outputs" / "emg_noref" / "fusion_sandbox" / "fusion" / "preds"
WEIGHTS_JSON = EEG_CAPSTONE_DIR / "outputs" / "emg_noref" / "fusion_final_eog_test_noref.json"
SPLITS_DIR = EEG_CAPSTONE_DIR / "splits"

FS = 2500  # raw sample rate; mrk_pos / FS = seconds into the recording
