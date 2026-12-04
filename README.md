# Hybrid EEG–EMG–EOG Fusion for 6-DOF Exoskeleton Arm Control

Capstone project: decoding upper-limb movement intent for a 6-DOF exoskeleton arm
by fusing EEG, EMG and EOG at the decision level, with a **leak-free evaluation**.

- **Data:** the multimodal upper-limb dataset of Jeong et al. (2020): 25 subjects,
  3 sessions, three tasks (reaching, twist, multigrasp), each recorded as real
  movement (RM) and motor imagery (MI). The data is **not** included in this repo.
- **Model:** five branches, combined by a two-stage (Rest vs. movement, then
  movement class) weighted fusion:
  - EEG: LMDA-Net CNN and band-power features
  - EMG: CNN and time-domain features on the 6 signal electrodes
  - EOG: gaze features
- **Leak-free evaluation:**
  - The split is by recording, with whole sessions held out, so no trial from a
    test recording is ever seen in training.
  - Fusion weights and EOG settings are tuned on validation recordings only.
  - The test split is scored once.
  - Results are reported as balanced accuracy against chance, with bootstrap
    95% CIs.

## Repository layout

```
.
├── eeg_capstone/        Research code and results
│   ├── code/            EEG training/eval (train.py, trainer.py, dataset.py), EOG pipeline (eog_*.py), split builder
│   ├── models/          Final trained weights (EEG .pt, EMG .weights.h5, EOG .pkl)
│   ├── splits/          Shared recording-level train/val/test split per task × paradigm (labels and indices only)
│   ├── outputs/         Fusion scripts, result JSON/MD, XAI figures, results digest
│   │   ├── final_results_digest.md            ← start here: every final number with its source file
│   │   ├── emg_noref/fusion_final_eog_test_noref.json   ← final 5-branch test results (6-electrode EMG)
│   │   └── emg_noref/fusion_sandbox/fusion/preds/       ← frozen per-branch test predictions (used by the demo)
│   └── requirements.txt (pip freeze of the training venv, Python 3.9)
├── biomove/             Demo application
│   ├── client/          React Native (Expo) app
│   ├── server/          Node.js / Express API: auth, history, MongoDB
│   ├── flask-server/    Python Socket.IO server for the single-modality models (port 5001)
│   └── fusion-service/  Socket.IO replay of the 5-branch fusion on held-out test windows (port 5002)
└── paper/               LaTeX source of the paper (main.tex, refs.bib, figures, scripts/ to regenerate figures)
```

## Results

Five-branch fusion, 6-electrode EMG. Test-split **balanced accuracy**, scored
once (source: `eeg_capstone/outputs/emg_noref/fusion_final_eog_test_noref.json`).

| Task | Real movement (RM) | Motor imagery (MI) | Chance |
|---|---|---|---|
| Twist (3 classes) | **0.619** | **0.496** | 0.333 |
| Multigrasp (4 classes) | **0.805** | **0.516** | 0.250 |
| Reaching (RM 7 / MI 6 classes) | **0.564** | **0.213** | 0.143 / 0.167 |

`eeg_capstone/outputs/final_results_digest.md` has per-branch results,
confidence intervals, ablations and the frozen fusion weights.

## Running the research code (`eeg_capstone/`)

The raw dataset isn't included. To retrain, download the Jeong et al. data and
put it under `eeg_capstone/data/` (EEG/EMG) and `eeg_capstone/data_eog/` (EOG).
Without the data you can still read every result and rerun the fusion demo.

```bash
cd eeg_capstone
python3.9 -m venv code/venv
code/venv/bin/pip install -r requirements.txt

# Shared recording-level splits (already committed in splits/)
cd code && venv/bin/python make_shared_splits.py

# EEG CNN branch, one task × paradigm (repeat for twist|multigrasp|reaching × MI|realMove)
venv/bin/python train.py --task twist --paradigm realMove --split-key --epochs 20 --seed 42
venv/bin/python export_val_preds_eeg.py --task twist --paradigm realMove

# EOG feature branch
venv/bin/python eog_train.py --task twist --paradigm realMove --split-key --no-test --seed 42

# Feature branches, fusion, and the results digest (run from outputs/)
cd ../outputs
../code/venv/bin/python feature_branches.py
../code/venv/bin/python fusion_final.py
../code/venv/bin/python fusion_final_eog.py
../code/venv/bin/python fusion_final_eog_test.py
../code/venv/bin/python make_results_digest.py
```

The full sequences are in `outputs/logs/run_final.sh`, `outputs/logs/run_eog.sh` and
`outputs/emg_noref/scripts/`. A few of the scripts assume the original folder
location, so you may need to adjust paths. The 6-electrode EMG branch scripts are in
`outputs/emg_noref/scripts/` (`emgcnn_noref.py`, `emgfeat_noref.py`). They need
TensorFlow, which `requirements.txt` doesn't include. The original EMG CNN training
pipeline isn't included in this repo.

## Running the demo (`biomove/`)

> **Note:** the fusion mode **replays saved predictions** from held-out test
> recordings in the order they were recorded. It is **not live inference** on a
> signal stream. When it starts, fusion-service recomputes the test balanced
> accuracy from those saved predictions and refuses to run unless it matches the
> paper's numbers exactly.

### 1. API server (Node.js, port 5000)

Needs a running MongoDB (local `mongod` or an Atlas URI).

```bash
cd biomove/server
cp .env.example .env        # set MONGO_URI and a random JWT_SECRET
npm install
node server.js              # or: npm run dev (nodemon)
```

### 2. Fusion service (Python, port 5002)

```bash
cd biomove/fusion-service
python3 -m venv venv        # Python 3.9
venv/bin/pip install -r requirements.txt
venv/bin/python app.py      # prints a self-check line per task: 6× PASS
```

The service reads `eeg_capstone/` from this repo by default. To use another
location, set `EEG_CAPSTONE_DIR`. See `biomove/fusion-service/README.md` for the
Socket.IO protocol.

### 3. Single-modality model server (optional, port 5001)

```bash
cd biomove/flask-server
python3 -m venv venv && venv/bin/pip install -r requirements.txt
venv/bin/python app.py
```

### 4. Expo client

```bash
cd biomove/client
npm install
npx expo start              # open in Expo Go or an emulator
```

The client connects to the servers on the same host as the Expo dev server
(ports 5000, 5001 and 5002). Fusion mode is on the Prediction screen.

## Credits

- **BioMove app** (`biomove/client`, `biomove/server`, `biomove/flask-server`):
  built by **Nimish Agrawal**.
- **Fusion mode** in the client and **`biomove/fusion-service`**: added by
  **Sartaj Singh Virdi**.
- **Dataset:** J.-H. Jeong et al., "Multimodal signal dataset for 11 intuitive
  movement tasks from single upper extremity during multiple recording
  sessions", *GigaScience*, 2020.
