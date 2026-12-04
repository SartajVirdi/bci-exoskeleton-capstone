# EMG integrity check + reference-channel ablation (2026-11-21)

VALIDATION only. No test rows were loaded: the scripts drop test rows from the split key before reading any signal or feature. No test predictions were read, scored or written. Nothing in `models/`, `outputs/preds/`, `splits/` or `outputs/emg_runs/` was modified (file counts unchanged, no file newer than this run). All outputs are under `outputs/emg_ablation/`.

## Part A: integrity (read-only)

### A1. EMG channel names (`dat.clab`, TRAIN recordings)

| recording | channels 1-7 |
|---|---|
| session1_sub12_twist_MI | EMG_1, EMG_2, EMG_3, EMG_4, EMG_5, EMG_6, EMG_ref |
| session1_sub14_twist_realMove | EMG_1, EMG_2, EMG_3, EMG_4, EMG_5, EMG_6, EMG_ref |
| session1_sub13_multigrasp_MI | EMG_1, EMG_2, EMG_3, EMG_4, EMG_5, EMG_6, EMG_ref |

Channel 7 is the reference channel, spelled `EMG_ref` in the files. It is part of the 7-channel input of both EMG branches.

### A2. Line noise (Welch)

Six TRAIN recordings, one per task/paradigm, six different subjects: session1_sub12_twist_MI, session1_sub14_twist_realMove, session1_sub13_multigrasp_MI, session1_sub17_multigrasp_realMove, session1_sub22_reaching_MI, session1_sub11_reaching_realMove.

Settings: first 300 s of each recording, fs 2500, nperseg 5000 (0.5 Hz bins), PSD averaged over channels (EEG 60, EOG 4 raw, EMG 7). Values were scaled by `resolution` where the file provides it.

Two measures per frequency:
- **dB**: 10·log10 of the PSD.
- **prom**: line prominence, i.e. the dB at that frequency minus the median dB of the bins 2-5 Hz away on either side. A positive prom means a peak.

All values are in `part_a_line_noise.csv` (which also has 150/180 Hz and EMG_1-6 vs EMG_ref separately), `part_a.json`, and `part_a_psd.png`.

| recording | modality | 50 Hz dB (prom) | 60 Hz dB (prom) | 100 Hz dB (prom) | 120 Hz dB (prom) | 180 Hz prom |
|---|---|---|---|---|---|---|
| s1_sub12 twist_MI | EEG | -60.5 (-12.8) | -29.1 (**+28.1**) | -64.2 (-0.0) | -62.6 (-0.1) | **+18.6** |
| | EOG | -57.3 (-11.5) | -30.4 (**+25.7**) | -62.2 (-0.2) | -61.1 (+0.1) | **+17.9** |
| | EMG | -24.2 (-1.1) | -22.9 (+1.3) | -24.1 (+0.5) | -24.9 (+0.1) | +0.2 |
| | EMG_1-6 | -38.1 (-3.3) | -29.4 (**+14.4**) | -46.5 (-0.0) | -46.4 (-0.1) | +5.4 |
| s1_sub14 twist_realMove | EEG | -69.5 (-12.6) | -82.1 (-11.1) | -79.7 (+0.1) | -79.8 (+0.2) | **+20.7** |
| | EOG | -62.5 (-10.7) | -64.8 (-2.2) | -65.6 (-0.3) | -65.4 (-0.1) | +6.7 |
| | EMG | -26.0 (-8.4) | -28.2 (-1.3) | -28.1 (-0.3) | -28.2 (-0.1) | -0.0 |
| s1_sub13 multigrasp_MI | EEG | -57.1 (-12.1) | -80.4 (-24.8) | -63.1 (+1.1) | -63.9 (+0.1) | +9.3 |
| | EOG | -54.7 (-12.0) | -70.4 (-16.9) | -60.9 (+1.4) | -62.5 (+0.8) | +6.1 |
| | EMG | -39.0 (-3.3) | -46.3 (-1.7) | -46.3 (+0.1) | -46.1 (-0.0) | +2.0 |
| s1_sub17 multigrasp_realMove | EEG | -57.3 (-12.8) | -71.6 (-15.2) | -66.4 (-0.6) | -67.0 (-0.7) | **+14.9** |
| | EOG | -57.4 (-11.3) | -62.0 (-5.2) | -61.8 (-0.8) | -61.3 (+0.0) | +6.2 |
| | EMG | -41.5 (-12.1) | -60.6 (-19.0) | -46.5 (+0.4) | -45.0 (+0.2) | +2.6 |
| s1_sub22 reaching_MI | EEG | -54.1 (-12.7) | -69.4 (-15.1) | -62.7 (+0.4) | -63.6 (+0.1) | +9.4 |
| | EOG | -53.4 (-12.4) | -65.1 (-11.4) | -61.8 (-0.0) | -62.3 (+0.0) | +7.4 |
| | EMG | -40.7 (-6.6) | -47.6 (-3.5) | -45.7 (-0.0) | -44.7 (+0.1) | **+10.8** |
| s1_sub11 reaching_realMove | EEG | -59.7 (-12.4) | -78.1 (-17.6) | -71.8 (+0.3) | -73.2 (+0.0) | **+21.3** |
| | EOG | -56.0 (-12.5) | -68.3 (-12.1) | -65.1 (+0.0) | -66.0 (+0.3) | **+13.3** |
| | EMG | -36.0 (-12.3) | -49.8 (-13.7) | -39.3 (+1.0) | -39.2 (-0.2) | +2.5 |

**Mains frequency: 60 Hz.**
- **60 Hz:** a 60 Hz line is present in 1 of 6 recordings (session1_sub12_twist_MI): EEG +28.1 dB, EOG +25.7 dB, EMG_1-6 +14.4 dB. In the EMG mean over all 7 channels it is only +1.3 dB, because EMG_ref (+0.4 dB) dominates that average.
- **180 Hz (3rd harmonic):** a peak in all 6 recordings in EEG (+9.3 to +21.3 dB) and EOG (+6.1 to +17.9 dB).
- **50 Hz:** no peak in any recording or modality. At 50 Hz the spectrum sits 11-13 dB *below* its neighbours in every EEG and EOG recording, and the fine spectrum also shows dips at 55 Hz and, in some recordings, at 60 Hz. These dips are in the source files, not added by any pipeline step.
- **100/120 Hz:** no peaks (|prom| ≤ 1.4 dB everywhere).
- **Context:** all signals are low-passed at ~45 Hz in the source, so the absolute power at 50/60 Hz is 50-80 dB below the 40 Hz level.

### A3. Notch filters in the pipelines

| branch | notch | where |
|---|---|---|
| EMG CNN (`emg_pipeline/scripts/train.py`) | **50 Hz** (`iirnotch(50, Q=30)`), plus a 20-`bp_high` Hz band-pass, applied only with `--norm recording` (which the `final` runs use) | `normalize_recording` |
| emg_feat (`outputs/feature_branches.py`) | **50 Hz** (`iirnotch(50, Q=30)`), plus a 20-450 Hz band-pass | `diag_twist_features.emg_filter` |
| EEG CNN (`code/preprocess_dataset.py`) | none (block-average /8 and per-epoch z-score only) | |
| eeg_feat (`outputs/feature_branches.py`) | none (Welch band power on the raw signal) | |
| EOG (`code/eog_features.py`) | none (Butterworth band-pass and z-score only) | |

## Part B: ablation (train + validation)

### B4 + B6. emg_feat: 7 channels vs EMG_1..6 vs EMG_1..6 + 60 Hz notch

The recipe is the same as `feature_branches.py`: RMS/MAV/WL/ZC per channel, 3 s windows, per-recording z-score, `LogisticRegression(max_iter=5000)` fit on TRAIN.

- **7ch control:** refit from the existing feature cache. Its VAL probs reproduce `outputs/preds/emgfeat_<tp>_val.npz` to ≤ 3e-08 for all 6 tasks, so the existing and control values are identical.
- **6ch noref:** the same cached features with the EMG_ref columns (6, 13, 20, 27) dropped. The filter and all four features are computed per channel, so this equals recomputing from EMG_1..6.
- **6ch + 60 Hz notch:** recomputed from the .mat files with the unchanged recipe (20-450 Hz band-pass, 50 Hz notch) plus an added 60 Hz notch (Q=30), on EMG_1..6. The only differences from the 6ch row are the extra notch and the fresh feature computation.

| task / paradigm | n VAL | chance | 7ch existing | 6ch noref | Δ | 6ch + 60 Hz notch | Δ vs 7ch |
|---|---|---|---|---|---|---|---|
| twist MI | 3000 | 0.333 | 0.3362 | 0.3367 | +0.0005 | 0.3369 | +0.0007 |
| twist realMove | 2308 | 0.333 | 0.5402 | 0.5073 | **-0.0330** | 0.5070 | **-0.0332** |
| multigrasp MI | 4500 | 0.25 | 0.2547 | 0.2552 | +0.0005 | 0.2562 | +0.0015 |
| multigrasp realMove | 3750 | 0.25 | 0.6942 | 0.6960 | +0.0018 | 0.6936 | -0.0006 |
| reaching MI | 2100 | 0.167 | 0.1705 | 0.1776 | +0.0071 | 0.1824 | +0.0119 |
| reaching realMove | 6600 | 0.143 | 0.4204 | 0.4163 | -0.0041 | 0.4149 | -0.0055 |

Files: `emgfeat_noref_val.csv` / `.json`, VAL probs `emgfeat_<tp>_{7ch_control,6ch_noref,6ch_noref_n60}_val.npz`, 60 Hz features in `cache/`.

### B5. emg_cnn, tag `noref`, multigrasp realMove only

The recipe matches `outputs/logs/run_final.sh` (`--split-key --norm recording --bp-high 450 --epochs 30 --seed 42 --no-mixed-precision`) plus `--no-test`. The unmodified `train.train_one` was called by `scripts/emgcnn_noref.py`, with three changes:
- the project root was redirected to `sandbox/`, so the checkpoint and val probs were written there;
- the split key copy had test rows removed;
- channel 7 was dropped after per-channel recording normalisation.

| model | channels | VAL bal acc | best epoch / epochs run |
|---|---|---|---|
| existing `emg_multigrasp_realMove_final` (from `outputs/preds/emg_multigrasp_realMove_final_val.npz`) | 7 | 0.6396 | 7 / 17 (early stop, patience 10) |
| `noref` | 6 | **0.7121** | 27 / 30 (no early stop) |
| Δ | | **+0.0725** | |

noref VAL confusion (rows true, cols pred; Cylindrical/Spherical/Lumbrical/Rest): [[297, 248, 35, 20], [100, 464, 9, 27], [47, 61, 464, 28], [36, 101, 240, 1573]].

Within one run, VAL balanced accuracy moves a lot from epoch to epoch: 0.44-0.64 in the 7-channel run (epochs 3-17) and 0.56-0.71 in the noref run (epochs 3-30). The checkpoint is the best epoch on this same VAL set. Changing the input from 7 to 6 channels also changes the weight initialisation and the training path, even with seed 42. The +0.0725 therefore includes run-to-run variation as well as the channel change. No 7-channel rerun under identical conditions was made to separate the two.

Files: `emg_runs/emg_multigrasp_realMove_noref/results.json`, `sandbox/models/emg_multigrasp_realMove_noref_best.weights.h5`, `sandbox/outputs/preds/emg_multigrasp_realMove_noref_val.npz`, log `emgcnn_noref_multigrasp_realMove.log`.

Stopped here as instructed. No other task was run for the CNN.

### B5b. Control: emg_cnn, 7 channels, tag `ctrl7`, multigrasp realMove

Script: `scripts/emgcnn_ctrl7.py`. Same sandbox wrapper and recipe as noref (30 epochs, seed 42, `--norm recording --bp-high 450`, no mixed precision, test rows removed), with all 7 channels kept.

EarlyStopping was replaced by a no-op so that all 30 epochs run. In the noref run EarlyStopping was configured but never fired, so both runs trained 30 epochs. The checkpoint is still the best VAL epoch.

ctrl7 epochs 1-17 reproduce the original `final` run's per-epoch VAL balanced accuracy exactly (0.3225, 0.5161, ..., 0.5359). ctrl7 is therefore that run continued past its early stop at epoch 17.

| run | channels | best epoch | best VAL bal acc | final (epoch 30) VAL bal acc | mean VAL bal acc, epochs 21-30 |
|---|---|---|---|---|---|
| ctrl7 | 7 | 29 | 0.6715 | 0.6487 | 0.6336 |
| noref | 6 | 27 | 0.7121 | 0.6978 | 0.6901 |
| Δ (noref − ctrl7) | | | +0.0406 | +0.0491 | +0.0565 |

- In epochs 21-30, noref is higher than ctrl7 at every epoch (10 of 10).
- The existing frozen `final` model (0.6396) is the early-stopped version of ctrl7: its best is epoch 7 and it stopped at epoch 17.
- This is one seed per arm.

Per-epoch VAL balanced accuracy for epochs 18-30:
- ctrl7: 0.5194, 0.6518, 0.6233, 0.6242, 0.5945, 0.5864, 0.6338, 0.6312, 0.6327, 0.6581, 0.6550, 0.6715, 0.6487
- noref: 0.6676, 0.6509, 0.6993, 0.7072, 0.6976, 0.6682, 0.7048, 0.6461, 0.6808, 0.7121, 0.6946, 0.6921, 0.6978

ctrl7 VAL confusion matrix (rows true, columns predicted; Cylindrical/Spherical/Lumbrical/Rest): [[310, 242, 24, 24], [155, 398, 3, 44], [110, 37, 418, 35], [115, 113, 144, 1578]].

Files: `emg_runs/emg_multigrasp_realMove_ctrl7/results.json`, `sandbox/models/emg_multigrasp_realMove_ctrl7_best.weights.h5`, `sandbox/outputs/preds/emg_multigrasp_realMove_ctrl7_val.npz`, `emgcnn_ctrl7_multigrasp_realMove.log`.

## Pre-declared reading (drop threshold 0.02)

- **emg_feat, twist realMove: VAL balanced accuracy drops by 0.033 without EMG_ref (0.540 → 0.507), which is more than 0.02.** The reference channel contributes to the emg_feat result on this task. Adding the 60 Hz notch does not change this (-0.033).
- **emg_feat, the other 5 tasks:** changes range from -0.004 to +0.007 (with the 60 Hz notch, -0.006 to +0.012). These are all within 0.02, so the reference channel was not driving those results.
- **emg_cnn, multigrasp realMove:** no drop. Against the matched 30-epoch control (ctrl7), noref is higher by +0.041 at the best epoch and by +0.049 at the final epoch; against the early-stopped frozen model the gap is +0.073. By the pre-declared rule, the reference channel was not driving this result. One seed per arm.
- **60 Hz notch vs 6ch alone:** the largest change is +0.0048 (reaching MI); all other tasks are within ±0.0024.

## Scripts

`scripts/part_a_integrity.py`, `scripts/emgfeat_noref.py` (both `code/venv`), `scripts/emgcnn_noref.py` (`~/Downloads/emg_pipeline/venv`).
