# EMG re-run on 6 electrodes (tag "noref"), declared in advance

**Design, declared before running.** Both EMG branches use only EMG_1..EMG_6. EMG_ref (channel 7) is dropped because it is the reference electrode, not a signal. Everything else follows the frozen "final" recipe: 50 Hz notch, 20-450 Hz band-pass, per-recording z-score, SMOTE on train, seed 42, and for the CNN early stopping with patience 10 and restore_best_weights (30 epochs max). Fusion weights are tuned on VAL only, using the same 0.1 grid and tie rule. TEST is scored once, here, as a declared second look.
The frozen 7-channel results were not modified. Nothing was written to `models/` or `outputs/preds/`: after the runs neither directory has any file newer than the start of this run, and the file counts are unchanged.

## How it was run
- **emg_feat**: `scripts/emgfeat_noref.py`. It refits on the frozen feature cache with the EMG_ref columns (6, 13, 20, 27) removed. As a check, the same code on all 28 columns reproduces the frozen VAL and TEST probabilities exactly (max abs diff 0.0, all 6 tasks).
- **emg_cnn**: `scripts/emgcnn_noref.py` calls the unmodified `emg_pipeline/scripts/train.py::train_one`. `PROJECT` points to `cnn_sandbox/`, and `load_split_key` is wrapped to slice X to 6 channels (each log shows `X (N, 7, 7500) -> (N, 6, 7500)`). The queue is `scripts/run_cnn_all.sh`; all six tasks exited 0 (10:52-14:15).
- **fusion**: `scripts/run_fusion_noref.sh` runs **verbatim copies** (checked with `cmp`) of fusion_final.py, fusion_final_extra.py, fusion_final_eog.py, fusion_final_eog_test.py and fusion_ablation.py in `fusion_sandbox/fusion/`. In that sandbox, `preds/` symlinks the noref EMG files under the frozen file names, and the EEG and EOG files point to the frozen ones. To validate the sandbox, it was first run in "frozen" mode, which reproduced all 9 frozen fusion outputs byte-for-byte.
- **comparison**: `scripts/compare_noref.py` produces `compare_noref.json` and `compare_noref.md`. Every point estimate is asserted equal to the value stored in its json.

## EMG CNN runs (noref)
| task | stopped at | best epoch | VAL balAcc 7ch -> noref | TEST balAcc 7ch -> noref |
|---|---|---|---|---|
| twist_MI | 12 (ES) | 2 | 0.340 -> 0.343 | 0.337 -> 0.334 |
| twist_realMove | 30 | 24 | 0.608 -> 0.592 | 0.500 -> 0.479 |
| multigrasp_MI | 27 (ES) | 17 | 0.252 -> 0.260 | 0.251 -> 0.259 |
| multigrasp_realMove | 30 | 27 | 0.640 -> 0.712 | 0.689 -> 0.739 |
| reaching_MI | 12 (ES) | 2 | 0.171 -> 0.182 | 0.182 -> 0.174 |
| reaching_realMove | 30 | 28 | 0.480 -> 0.499 | 0.535 -> 0.528 |

The multigrasp realMove run reproduces the earlier emg_ablation noref run (best 0.7121 at epoch 27, final 0.6978).

## TEST balanced accuracy, 7ch (frozen) vs noref, with paired CIs
95% CIs: percentile bootstrap over test recordings, B=2000, seed 42; noref - 7ch is paired (same resamples).


## twist_MI

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 2600 | 0.435 [0.384, 0.485] | 0.435 [0.384, 0.485] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 2600 | 0.441 [0.403, 0.481] | 0.441 [0.403, 0.481] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 2600 | 0.337 [0.322, 0.354] | 0.334 [0.323, 0.342] | -0.003 [-0.021, +0.014] |
| emg_feat | 2600 | 0.334 [0.331, 0.337] | 0.334 [0.330, 0.338] | -0.001 [-0.003, +0.002] |
| eog_feat | 2600 | 0.486 [0.438, 0.535] | 0.486 [0.438, 0.535] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 2600 | 0.428 [0.391, 0.470] | 0.484 [0.428, 0.541] | +0.056 [+0.022, +0.092] |
| 5-branch fusion | 2600 | 0.498 [0.446, 0.552] | 0.496 [0.439, 0.551] | -0.002 [-0.021, +0.016] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs eeg_feat: -0.013 [-0.036, +0.011] | vs eeg_feat: +0.044 [+0.012, +0.075] |
| 5-branch - 4-branch [CI rec] | +0.071 [+0.033, +0.109] | +0.012 [-0.002, +0.029] |
| 5-branch - 4-branch [CI subj] | +0.071 [+0.036, +0.113] | +0.012 [-0.002, +0.029] |

## twist_realMove

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 2001 | 0.386 [0.352, 0.433] | 0.386 [0.352, 0.433] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 2001 | 0.496 [0.469, 0.524] | 0.496 [0.469, 0.524] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 2001 | 0.500 [0.426, 0.569] | 0.479 [0.415, 0.545] | -0.020 [-0.067, +0.019] |
| emg_feat | 2001 | 0.548 [0.466, 0.622] | 0.512 [0.447, 0.566] | -0.035 [-0.074, +0.001] |
| eog_feat | 2001 | 0.443 [0.377, 0.513] | 0.443 [0.377, 0.513] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 2001 | 0.581 [0.459, 0.699] | 0.582 [0.478, 0.683] | +0.001 [-0.040, +0.035] |
| 5-branch fusion | 2001 | 0.607 [0.513, 0.695] | 0.619 [0.540, 0.707] | +0.012 [-0.045, +0.070] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs emg_cnn: +0.082 [+0.022, +0.148] | vs emg_cnn: +0.103 [+0.053, +0.155] |
| 5-branch - 4-branch [CI rec] | +0.026 [-0.028, +0.086] | +0.037 [-0.031, +0.106] |
| 5-branch - 4-branch [CI subj] | +0.026 [-0.033, +0.080] | +0.037 [-0.034, +0.105] |

## multigrasp_MI

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 4556 | 0.321 [0.274, 0.384] | 0.321 [0.274, 0.384] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 4556 | 0.336 [0.309, 0.369] | 0.336 [0.309, 0.369] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 4556 | 0.251 [0.235, 0.270] | 0.259 [0.245, 0.276] | +0.008 [-0.004, +0.021] |
| emg_feat | 4556 | 0.251 [0.249, 0.253] | 0.251 [0.249, 0.254] | +0.001 [+0.000, +0.002] |
| eog_feat | 4556 | 0.519 [0.413, 0.628] | 0.519 [0.413, 0.628] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 4556 | 0.438 [0.376, 0.515] | 0.360 [0.324, 0.406] | -0.078 [-0.112, -0.049] |
| 5-branch fusion | 4556 | 0.525 [0.419, 0.637] | 0.516 [0.412, 0.627] | -0.008 [-0.018, +0.000] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs eeg_feat: +0.102 [+0.058, +0.152] | vs eeg_feat: +0.024 [+0.003, +0.047] |
| 5-branch - 4-branch [CI rec] | +0.087 [+0.024, +0.150] | +0.156 [+0.078, +0.234] |
| 5-branch - 4-branch [CI subj] | +0.087 [+0.028, +0.149] | +0.156 [+0.080, +0.236] |

## multigrasp_realMove

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 3600 | 0.389 [0.341, 0.447] | 0.389 [0.341, 0.447] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 3600 | 0.442 [0.403, 0.479] | 0.442 [0.403, 0.479] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 3600 | 0.689 [0.620, 0.756] | 0.739 [0.673, 0.792] | +0.050 [-0.000, +0.101] |
| emg_feat | 3600 | 0.686 [0.610, 0.754] | 0.672 [0.592, 0.739] | -0.014 [-0.025, -0.005] |
| eog_feat | 3600 | 0.588 [0.497, 0.683] | 0.588 [0.497, 0.683] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 3600 | 0.763 [0.692, 0.823] | 0.784 [0.711, 0.844] | +0.022 [-0.004, +0.051] |
| 5-branch fusion | 3600 | 0.793 [0.720, 0.855] | 0.805 [0.726, 0.871] | +0.012 [-0.012, +0.038] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs emg_feat: +0.077 [+0.042, +0.118] | vs emg_cnn: +0.045 [+0.007, +0.084] |
| 5-branch - 4-branch [CI rec] | +0.030 [+0.020, +0.040] | +0.021 [+0.009, +0.032] |
| 5-branch - 4-branch [CI subj] | +0.030 [+0.019, +0.041] | +0.021 [+0.008, +0.032] |

## reaching_MI

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 1800 | 0.196 [0.173, 0.223] | 0.196 [0.173, 0.223] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 1800 | 0.184 [0.169, 0.204] | 0.184 [0.169, 0.204] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 1800 | 0.182 [0.171, 0.194] | 0.174 [0.159, 0.189] | -0.008 [-0.016, -0.001] |
| emg_feat | 1800 | 0.174 [0.154, 0.197] | 0.188 [0.175, 0.205] | +0.014 [+0.006, +0.023] |
| eog_feat | 1500 | 0.206 [0.176, 0.236] | 0.206 [0.176, 0.236] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 1800 | 0.196 [0.173, 0.223] | 0.200 [0.177, 0.229] | +0.004 [-0.001, +0.009] |
| 5-branch fusion | 1500 | 0.203 [0.162, 0.245] | 0.213 [0.171, 0.254] | +0.009 [-0.001, +0.019] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs eeg_cnn: +0.000 [+0.000, +0.000] | vs eeg_cnn: +0.004 [-0.001, +0.009] |
| 5-branch - 4-branch [CI rec] | +0.005 [-0.017, +0.028] | +0.008 [-0.023, +0.039] |
| 5-branch - 4-branch [CI subj] | +0.005 [-0.017, +0.027] | +0.008 [-0.023, +0.038] |

## reaching_realMove

| row | n test | 7ch balAcc [95% CI] | noref balAcc [95% CI] | noref - 7ch [95% CI] |
|---|---|---|---|---|
| eeg_cnn | 6600 | 0.143 [0.143, 0.143] | 0.143 [0.143, 0.143] | +0.000 [+0.000, +0.000] (identical preds) |
| eeg_feat | 6600 | 0.201 [0.183, 0.218] | 0.201 [0.183, 0.218] | +0.000 [+0.000, +0.000] (identical preds) |
| emg_cnn | 6600 | 0.535 [0.480, 0.590] | 0.528 [0.474, 0.579] | -0.007 [-0.031, +0.017] |
| emg_feat | 6600 | 0.415 [0.367, 0.463] | 0.415 [0.368, 0.466] | +0.000 [-0.014, +0.011] |
| eog_feat | 6600 | 0.225 [0.189, 0.263] | 0.225 [0.189, 0.263] | +0.000 [+0.000, +0.000] (identical preds) |
| 4-branch fusion | 6600 | 0.556 [0.501, 0.610] | 0.556 [0.496, 0.616] | +0.000 [-0.018, +0.016] |
| 5-branch fusion | 6600 | 0.566 [0.514, 0.617] | 0.564 [0.509, 0.617] | -0.002 [-0.027, +0.022] |

| paired comparison (re-run fusion code) | 7ch | noref |
|---|---|---|
| 4-branch - VAL-best branch [CI rec] | vs emg_cnn: +0.021 [-0.004, +0.046] | vs emg_cnn: +0.027 [+0.004, +0.053] |
| 5-branch - 4-branch [CI rec] | +0.010 [-0.007, +0.023] | +0.008 [-0.006, +0.025] |
| 5-branch - 4-branch [CI subj] | +0.010 [-0.007, +0.023] | +0.008 [-0.007, +0.026] |

## Calibration ablation (fusion_ablation.py re-run): 7ch vs noref
CIs are over test subjects, B=2000, seed 42. "Full - variant" is paired.

| task | variant | 7ch test | 7ch Full-variant [CI subj] | noref test | noref Full-variant [CI subj] |
|---|---|---|---|---|---|
| twist_MI | Full | 0.428 | — | 0.484 | — |
| twist_MI | EEG only | 0.438 | [-0.031, +0.009] | 0.438 | [+0.021, +0.073] |
| twist_MI | EMG only | 0.334 | [+0.059, +0.138] | 0.352 | [+0.090, +0.178] |
| twist_MI | eeg_cnn | 0.435 | [-0.051, +0.035] | 0.435 | [+0.006, +0.084] |
| twist_MI | eeg_cnn + Rest bias | 0.450 | [-0.065, +0.018] | 0.450 | [+0.007, +0.061] |
| twist_MI | eeg_feat | 0.441 | [-0.036, +0.012] | 0.441 | [+0.012, +0.080] |
| twist_MI | eeg_feat + Rest bias | 0.468 | [-0.069, -0.011] | 0.468 | [-0.017, +0.057] |
| twist_MI | emg_cnn | 0.337 | [+0.052, +0.138] | 0.334 | [+0.099, +0.207] |
| twist_MI | emg_cnn + Rest bias | 0.336 | [+0.053, +0.136] | 0.340 | [+0.092, +0.203] |
| twist_MI | emg_feat | 0.334 | [+0.055, +0.137] | 0.334 | [+0.095, +0.211] |
| twist_MI | emg_feat + Rest bias | 0.348 | [+0.045, +0.125] | 0.343 | [+0.090, +0.199] |
| twist_realMove | Full | 0.581 | — | 0.582 | — |
| twist_realMove | EEG only | 0.496 | [-0.025, +0.202] | 0.496 | [-0.006, +0.184] |
| twist_realMove | EMG only | 0.590 | [-0.030, +0.012] | 0.574 | [-0.013, +0.029] |
| twist_realMove | eeg_cnn | 0.386 | [+0.080, +0.316] | 0.386 | [+0.099, +0.299] |
| twist_realMove | eeg_cnn + Rest bias | 0.474 | [-0.003, +0.228] | 0.474 | [+0.013, +0.205] |
| twist_realMove | eeg_feat | 0.496 | [-0.027, +0.204] | 0.496 | [-0.008, +0.184] |
| twist_realMove | eeg_feat + Rest bias | 0.516 | [-0.052, +0.192] | 0.516 | [-0.033, +0.170] |
| twist_realMove | emg_cnn | 0.500 | [+0.024, +0.149] | 0.479 | [+0.053, +0.155] |
| twist_realMove | emg_cnn + Rest bias | 0.521 | [-0.034, +0.167] | 0.488 | [+0.020, +0.169] |
| twist_realMove | emg_feat | 0.548 | [-0.042, +0.103] | 0.512 | [-0.004, +0.137] |
| twist_realMove | emg_feat + Rest bias | 0.620 | [-0.110, +0.029] | 0.619 | [-0.105, +0.026] |
| multigrasp_MI | Full | 0.438 | — | 0.360 | — |
| multigrasp_MI | EEG only | 0.395 | [+0.023, +0.065] | 0.395 | [-0.050, -0.021] |
| multigrasp_MI | EMG only | 0.247 | [+0.126, +0.270] | 0.259 | [+0.063, +0.147] |
| multigrasp_MI | eeg_cnn | 0.321 | [+0.083, +0.153] | 0.321 | [+0.014, +0.062] |
| multigrasp_MI | eeg_cnn + Rest bias | 0.483 | [-0.084, -0.007] | 0.483 | [-0.166, -0.080] |
| multigrasp_MI | eeg_feat | 0.336 | [+0.059, +0.155] | 0.336 | [+0.004, +0.047] |
| multigrasp_MI | eeg_feat + Rest bias | 0.376 | [+0.027, +0.102] | 0.376 | [-0.032, -0.002] |
| multigrasp_MI | emg_cnn | 0.251 | [+0.124, +0.267] | 0.259 | [+0.063, +0.147] |
| multigrasp_MI | emg_cnn + Rest bias | 0.250 | [+0.124, +0.270] | 0.268 | [+0.051, +0.141] |
| multigrasp_MI | emg_feat | 0.251 | [+0.124, +0.267] | 0.251 | [+0.071, +0.157] |
| multigrasp_MI | emg_feat + Rest bias | 0.263 | [+0.111, +0.256] | 0.266 | [+0.054, +0.145] |
| multigrasp_realMove | Full | 0.763 | — | 0.784 | — |
| multigrasp_realMove | EEG only | 0.541 | [+0.164, +0.276] | 0.541 | [+0.182, +0.298] |
| multigrasp_realMove | EMG only | 0.736 | [+0.008, +0.044] | 0.754 | [+0.005, +0.053] |
| multigrasp_realMove | eeg_cnn | 0.389 | [+0.302, +0.447] | 0.389 | [+0.324, +0.462] |
| multigrasp_realMove | eeg_cnn + Rest bias | 0.562 | [+0.140, +0.268] | 0.562 | [+0.162, +0.282] |
| multigrasp_realMove | eeg_feat | 0.442 | [+0.266, +0.370] | 0.442 | [+0.278, +0.398] |
| multigrasp_realMove | eeg_feat + Rest bias | 0.484 | [+0.227, +0.322] | 0.484 | [+0.239, +0.354] |
| multigrasp_realMove | emg_cnn | 0.689 | [+0.023, +0.126] | 0.739 | [+0.008, +0.086] |
| multigrasp_realMove | emg_cnn + Rest bias | 0.690 | [+0.024, +0.121] | 0.739 | [+0.008, +0.086] |
| multigrasp_realMove | emg_feat | 0.686 | [+0.042, +0.116] | 0.672 | [+0.075, +0.152] |
| multigrasp_realMove | emg_feat + Rest bias | 0.703 | [+0.031, +0.091] | 0.688 | [+0.064, +0.129] |
| reaching_MI | Full | 0.196 | — | 0.200 | — |
| reaching_MI | EEG only | 0.196 | [+0.000, +0.000] | 0.196 | [-0.001, +0.010] |
| reaching_MI | EMG only | 0.177 | [-0.019, +0.043] | 0.189 | [-0.012, +0.034] |
| reaching_MI | eeg_cnn | 0.196 | [+0.000, +0.000] | 0.196 | [-0.001, +0.010] |
| reaching_MI | eeg_feat | 0.184 | [-0.003, +0.022] | 0.184 | [+0.004, +0.027] |
| reaching_MI | emg_cnn | 0.182 | [-0.014, +0.038] | 0.174 | [-0.004, +0.053] |
| reaching_MI | emg_feat | 0.174 | [-0.015, +0.048] | 0.188 | [-0.018, +0.041] |
| reaching_realMove | Full | 0.556 | — | 0.556 | — |
| reaching_realMove | EEG only | 0.185 | [+0.321, +0.421] | 0.185 | [+0.316, +0.430] |
| reaching_realMove | EMG only | 0.545 | [-0.006, +0.026] | 0.550 | [-0.012, +0.020] |
| reaching_realMove | eeg_cnn | 0.143 | [+0.360, +0.467] | 0.143 | [+0.357, +0.474] |
| reaching_realMove | eeg_cnn + Rest bias | 0.203 | [+0.299, +0.412] | 0.203 | [+0.292, +0.418] |
| reaching_realMove | eeg_feat | 0.201 | [+0.309, +0.403] | 0.201 | [+0.302, +0.411] |
| reaching_realMove | eeg_feat + Rest bias | 0.253 | [+0.256, +0.356] | 0.253 | [+0.246, +0.365] |
| reaching_realMove | emg_cnn | 0.535 | [-0.004, +0.044] | 0.528 | [+0.004, +0.052] |
| reaching_realMove | emg_cnn + Rest bias | 0.535 | [-0.004, +0.045] | 0.529 | [+0.004, +0.051] |
| reaching_realMove | emg_feat | 0.415 | [+0.096, +0.183] | 0.415 | [+0.101, +0.179] |
| reaching_realMove | emg_feat + Rest bias | 0.476 | [+0.043, +0.118] | 0.477 | [+0.043, +0.117] |

## Files
- `preds/emgfeat_<tp>_noref{_val,}.npz`, `cnn_sandbox/outputs/preds/emg_<tp>_noref{_val,}.npz`: same format as the frozen preds (probs, labels, recording, trial_index).
- `cnn_sandbox/models/emg_<tp>_noref_best.weights.h5`, `emg_runs/emg_<tp>_noref/results.json`, `logs/`.
- `fusion_final_noref.json`, `fusion_final_table_noref.md`, `fusion_final_extra_noref.md`, `fusion_final_eog_noref.{json,md}`, `fusion_final_eog_test_noref.{json,md}`, `fusion_ablation_noref.{json,md}`.
- `compare_noref.{json,md}`, `emgfeat_noref_summary.json`.
