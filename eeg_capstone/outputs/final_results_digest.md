# Final results digest

Built by `outputs/make_results_digest.py` from existing files only: no training, no new scoring, no test re-runs. All metrics are on the TEST split of the shared recording-level split unless stated otherwise. Fusion weights and EOG band/C were chosen on VAL only.

Source tags used in the tables:

- **[FF]** `outputs/fusion_final.json` (four-branch run; test scored once)
- **[EX]** `outputs/fusion_final_extra.md` (analysis of the same frozen predictions: subject CIs, within-movement balanced accuracy, P(Rest) AUC)
- **[ET]** `outputs/fusion_final_eog_test.json` (EOG extension; test scored once)
- **[AB]** `outputs/fusion_ablation.json` (post-hoc ablations)
- **[SP]** `splits/<task>_<paradigm>.csv` (counts only)

## 1. Final test results

balAcc = balanced accuracy; WM balAcc = within-movement balanced accuracy (non-Rest trials, argmax over movement classes); AUC = ROC AUC of P(Rest), Rest vs movement. CIs: 95% percentile bootstrap, B=2000, seed 42; 'rec' resamples test recordings, 'subj' resamples test subjects. Each test subject has exactly one test recording per task, so rec and subj clusters coincide and the two CIs differ only by bootstrap noise. 'n/a (not saved)' = the number was never computed in a saved file and is not computed here.

### twist_MI

Test: 2600 trials, 13 recordings, 13 subjects; classes Left, Right, Rest [SP]. Chance: balanced accuracy 1/3 = 0.333; majority-class accuracy 0.500 (Rest) [SP].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn | 2600 | 0.435 | [0.384, 0.485] | [0.386, 0.488] | 0.375 | 0.501 | 0.742 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat | 2600 | 0.441 | [0.403, 0.481] | [0.401, 0.482] | 0.430 | 0.519 | 0.765 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn | 2600 | 0.337 | [0.322, 0.354] | [0.322, 0.355] | 0.302 | 0.505 | 0.517 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat | 2600 | 0.334 | [0.331, 0.337] | [0.331, 0.337] | 0.233 | 0.503 | 0.532 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eog_feat | 2600 | 0.486 | [0.438, 0.535] | [0.437, 0.535] | 0.480 | 0.528 | 0.774 | [ET] |
| 4-branch fusion | 2600 | 0.428 | [0.391, 0.470] | [0.390, 0.473] | 0.413 | 0.509 | 0.765 | [ET] |
| 5-branch fusion | 2600 | 0.498 | [0.446, 0.552] | [0.447, 0.556] | 0.498 | 0.511 | 0.807 | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.071 rec [+0.033, +0.109] subj [+0.036, +0.113]; macro-F1 +0.085 rec [+0.043, +0.127]; WM balAcc +0.002 rec [-0.022, +0.030]; AUC +0.042 rec [-0.013, +0.095].

4-branch fusion minus val-best branch (eeg_feat), full set, paired [FF]: -0.013 rec [-0.036, +0.011].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 0.2, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.6}, rest {'eeg_cnn': 0.0, 'eeg_feat': 1.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}; 5-branch movement {'eeg_cnn': 0.1, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.2}, rest {'eeg_cnn': 0.1, 'eeg_feat': 0.2, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}.

### twist_realMove

Test: 2001 trials, 10 recordings, 10 subjects; classes Left, Right, Rest [SP]. Chance: balanced accuracy 1/3 = 0.333; majority-class accuracy 0.500 (Rest) [SP].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn | 2001 | 0.386 | [0.352, 0.433] | [0.353, 0.432] | 0.317 | 0.507 | 0.792 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat | 2001 | 0.496 | [0.469, 0.524] | [0.468, 0.523] | 0.493 | 0.495 | 0.856 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn | 2001 | 0.500 | [0.426, 0.569] | [0.430, 0.571] | 0.489 | 0.613 | 0.753 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat | 2001 | 0.548 | [0.466, 0.622] | [0.469, 0.628] | 0.564 | 0.754 | 0.788 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eog_feat | 2001 | 0.443 | [0.377, 0.513] | [0.376, 0.510] | 0.441 | 0.505 | 0.720 | [ET] |
| 4-branch fusion | 2001 | 0.581 | [0.459, 0.699] | [0.468, 0.703] | 0.604 | 0.760 | 0.849 | [ET] |
| 5-branch fusion | 2001 | 0.607 | [0.513, 0.695] | [0.518, 0.696] | 0.624 | 0.734 | 0.849 | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.026 rec [-0.028, +0.086] subj [-0.033, +0.080]; macro-F1 +0.020 rec [-0.041, +0.098]; WM balAcc -0.026 rec [-0.044, -0.009]; AUC -0.000 rec [-0.050, +0.043].

4-branch fusion minus val-best branch (emg_cnn), full set, paired [FF]: +0.082 rec [+0.022, +0.148].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.3, 'emg_cnn': 0.7, 'emg_feat': 0.0}; 5-branch movement {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4, 'eog_feat': 0.4}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.4, 'emg_feat': 0.0, 'eog_feat': 0.5}.

### multigrasp_MI

Test: 4556 trials, 14 recordings, 14 subjects; classes Cylindrical, Spherical, Lumbrical, Rest [SP]. Chance: balanced accuracy 1/4 = 0.250; majority-class accuracy 0.528 (Rest) [SP].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn | 4556 | 0.321 | [0.274, 0.384] | [0.275, 0.382] | 0.302 | 0.534 | 0.798 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat | 4556 | 0.336 | [0.309, 0.369] | [0.308, 0.368] | 0.328 | 0.358 | 0.788 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn | 4556 | 0.251 | [0.235, 0.270] | [0.235, 0.269] | 0.194 | 0.328 | 0.514 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat | 4556 | 0.251 | [0.249, 0.253] | [0.249, 0.253] | 0.176 | 0.335 | 0.543 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eog_feat | 4556 | 0.519 | [0.413, 0.628] | [0.419, 0.635] | 0.477 | 0.610 | 0.748 | [ET] |
| 4-branch fusion | 4556 | 0.438 | [0.376, 0.515] | [0.375, 0.517] | 0.439 | 0.533 | 0.722 | [ET] |
| 5-branch fusion | 4556 | 0.525 | [0.419, 0.637] | [0.423, 0.641] | 0.502 | 0.601 | 0.772 | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.087 rec [+0.024, +0.150] subj [+0.028, +0.149]; macro-F1 +0.063 rec [-0.005, +0.130]; WM balAcc +0.068 rec [+0.031, +0.105]; AUC +0.050 rec [-0.034, +0.117].

4-branch fusion minus val-best branch (eeg_feat), full set, paired [FF]: +0.102 rec [+0.058, +0.152].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 0.8, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.0}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.4, 'emg_cnn': 0.6, 'emg_feat': 0.0}; 5-branch movement {'eeg_cnn': 0.1, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.3, 'eog_feat': 0.4}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.0, 'eog_feat': 0.7}.

### multigrasp_realMove

Test: 3600 trials, 12 recordings, 12 subjects; classes Cylindrical, Spherical, Lumbrical, Rest [SP]. Chance: balanced accuracy 1/4 = 0.250; majority-class accuracy 0.500 (Rest) [SP].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn | 3600 | 0.389 | [0.341, 0.447] | [0.341, 0.452] | 0.389 | 0.662 | 0.812 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat | 3600 | 0.442 | [0.403, 0.479] | [0.401, 0.482] | 0.438 | 0.465 | 0.877 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn | 3600 | 0.689 | [0.620, 0.756] | [0.623, 0.755] | 0.691 | 0.703 | 0.927 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat | 3600 | 0.686 | [0.610, 0.754] | [0.615, 0.754] | 0.692 | 0.666 | 0.966 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eog_feat | 3600 | 0.588 | [0.497, 0.683] | [0.501, 0.679] | 0.520 | 0.707 | 0.781 | [ET] |
| 4-branch fusion | 3600 | 0.763 | [0.692, 0.823] | [0.696, 0.823] | 0.775 | 0.768 | 0.976 | [ET] |
| 5-branch fusion | 3600 | 0.793 | [0.720, 0.855] | [0.726, 0.855] | 0.804 | 0.807 | 0.977 | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.030 rec [+0.020, +0.040] subj [+0.019, +0.041]; macro-F1 +0.029 rec [+0.018, +0.039]; WM balAcc +0.038 rec [+0.025, +0.052]; AUC +0.001 rec [-0.003, +0.004].

4-branch fusion minus val-best branch (emg_feat), full set, paired [FF]: +0.077 rec [+0.042, +0.118].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.5, 'emg_feat': 0.4}; 5-branch movement {'eeg_cnn': 0.3, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3, 'eog_feat': 0.1}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.3}.

### reaching_MI

Test: 1800 trials, 6 recordings, 6 subjects; classes Forward, Backward, Left, Right, Up, Down [SP]. Chance: balanced accuracy 1/6 = 0.167; majority-class accuracy 0.167 (all classes equal) [SP].

**Two trial sets.** Rows marked *full* use all 1800 test trials (6 recordings). Rows marked *subset* use the 1500 trials with EOG predictions (5 recordings; excluded: session1_sub3_reaching_MI, damaged EOG file). The 4-branch fusion is reported on both; the full-set number is unchanged from [FF].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn (full) | 1800 | 0.196 | [0.173, 0.223] | [0.173, 0.223] | 0.175 | 0.196 | n/a | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat (full) | 1800 | 0.184 | [0.169, 0.204] | [0.169, 0.205] | 0.182 | 0.184 | n/a | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn (full) | 1800 | 0.182 | [0.171, 0.194] | [0.171, 0.194] | 0.119 | 0.182 | n/a | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat (full) | 1800 | 0.174 | [0.154, 0.197] | [0.153, 0.197] | 0.165 | 0.174 | n/a | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| 4-branch fusion (full) | 1800 | 0.196 | [0.173, 0.223] | [0.173, 0.223] | 0.175 | 0.196 | n/a | [FF], CI subj and WM [EX] |
| eog_feat (subset) | 1500 | 0.206 | [0.176, 0.236] | [0.176, 0.236] | 0.197 | 0.206 | n/a | [ET] |
| 4-branch fusion (subset) | 1500 | 0.199 | [0.171, 0.229] | [0.171, 0.225] | 0.176 | 0.199 | n/a | [ET] |
| 5-branch fusion (subset) | 1500 | 0.203 | [0.162, 0.245] | [0.162, 0.245] | 0.192 | 0.203 | n/a | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.005 rec [-0.017, +0.028] subj [-0.017, +0.027]; macro-F1 +0.016 rec [+0.005, +0.042]; WM balAcc +0.005 rec [-0.017, +0.028]; AUC n/a rec n/a.

4-branch fusion minus val-best branch (eeg_cnn), full set, paired [FF]: +0.000 rec [+0.000, +0.000].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 1.0, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}; 5-branch movement {'eeg_cnn': 0.3, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}.

### reaching_realMove

Test: 6600 trials, 11 recordings, 11 subjects; classes Forward, Backward, Left, Right, Up, Down, Rest [SP]. Chance: balanced accuracy 1/7 = 0.143; majority-class accuracy 0.500 (Rest) [SP].

| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |
|---|---|---|---|---|---|---|---|---|
| eeg_cnn | 6600 | 0.143 | [0.143, 0.143] | [0.143, 0.143] | 0.095 | 0.178 | 0.730 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eeg_feat | 6600 | 0.201 | [0.183, 0.218] | [0.185, 0.219] | 0.199 | 0.228 | 0.804 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_cnn | 6600 | 0.535 | [0.480, 0.590] | [0.483, 0.591] | 0.488 | 0.495 | 0.977 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| emg_feat | 6600 | 0.415 | [0.367, 0.463] | [0.364, 0.462] | 0.416 | 0.459 | 0.907 | balAcc, CI rec, macro-F1 [FF]; CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |
| eog_feat | 6600 | 0.225 | [0.189, 0.263] | [0.189, 0.263] | 0.201 | 0.245 | 0.666 | [ET] |
| 4-branch fusion | 6600 | 0.556 | [0.501, 0.610] | [0.503, 0.610] | 0.544 | 0.526 | 0.977 | [ET] |
| 5-branch fusion | 6600 | 0.566 | [0.514, 0.617] | [0.514, 0.618] | 0.552 | 0.537 | 0.975 | [ET] |

5-branch minus 4-branch (paired, same trials) [ET]: balAcc +0.010 rec [-0.007, +0.023] subj [-0.007, +0.023]; macro-F1 +0.008 rec [-0.010, +0.023]; WM balAcc +0.011 rec [-0.008, +0.027]; AUC -0.003 rec [-0.008, +0.001].

4-branch fusion minus val-best branch (emg_cnn), full set, paired [FF]: +0.021 rec [-0.004, +0.046].

Frozen VAL weights [ET]: 4-branch movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 1.0, 'emg_feat': 0.0}; 5-branch movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2, 'eog_feat': 0.2}, rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.0, 'eog_feat': 0.4}.

## 2. Ablations: where the 4-branch fusion gain comes from [AB]

All values: test balanced accuracy, subject-cluster 95% CIs from [AB] (paired, same resamples). Definitions (chosen here for the digest; the components are differences of saved test numbers):

- **Gain** = Full 4-branch fusion minus the val-best *uncalibrated* single branch.
- **Calibration** = val-best *Rest-bias-calibrated* single branch (bias tuned on VAL) minus that same uncalibrated val-best branch. This is what a Rest threshold on one branch buys.
- **Residual** = Full minus the val-best calibrated branch. This is everything the fusion adds beyond a calibrated single branch: a Rest gate taken from different branches than the movement decision (decoupling) plus mixing of several branches. **Rest-gate decoupling on its own was not ablated in any saved run**, so it cannot be separated from multi-branch mixing; the residual is an upper bound for it.
- Shares (component / Gain) are given only when the Gain CI excludes 0; otherwise 'n/a'.

| task | val-best branch | Gain [CI] | val-best calibrated | Calibration | Residual = Full - calibrated [CI] | share calib / residual | Full - EEG only [CI] | Full - EMG only [CI] |
|---|---|---|---|---|---|---|---|---|
| twist_MI | eeg_feat | -0.013 [-0.036, +0.012] | eeg_feat + Rest bias (b = -1.1) | +0.027 | -0.040 [-0.069, -0.011] | n/a | -0.010 [-0.031, +0.009] | +0.094 [+0.059, +0.138] |
| twist_realMove | emg_cnn | +0.082 [+0.024, +0.149] | emg_feat + Rest bias (b = -0.7) | +0.120 | -0.039 [-0.110, +0.029] | 147% / -47% | +0.085 [-0.025, +0.202] | -0.009 [-0.030, +0.012] |
| multigrasp_MI | eeg_feat | +0.102 [+0.059, +0.155] | eeg_cnn + Rest bias (b = -1.1) | +0.147 | -0.045 [-0.084, -0.007] | 145% / -45% | +0.043 [+0.023, +0.065] | +0.190 [+0.126, +0.270] |
| multigrasp_realMove | emg_feat | +0.077 [+0.042, +0.116] | emg_feat + Rest bias (b = -0.9) | +0.017 | +0.059 [+0.031, +0.091] | 22% / 78% | +0.222 [+0.164, +0.276] | +0.027 [+0.008, +0.044] |
| reaching_MI | eeg_cnn | +0.000 [+0.000, +0.000] | n/a (no Rest class) | n/a | n/a n/a | n/a | +0.000 [+0.000, +0.000] | +0.018 [-0.019, +0.043] |
| reaching_realMove | emg_cnn | +0.021 [-0.004, +0.044] | emg_cnn + Rest bias (b = -0.1) | -0.000 | +0.021 [-0.004, +0.045] | n/a | +0.371 [+0.321, +0.421] | +0.011 [-0.006, +0.026] |

The calibration component has no saved CI of its own (only Full - variant CIs were saved). A share above 100% (and a negative residual) means the calibrated single branch scored higher on test than the Full fusion. multigrasp_realMove: draft inputs are rounded to 4 decimals, hence 0.7071 vs 0.7072 in Section 4.

## 3. Protocol

**Split rule** (`code/make_shared_splits.py`, `splits/summary.json`): one shared key per task/paradigm, split by recording, never by trial. Recordings used: those with both an EEG processed file and an EMG file. Per subject, its 3 sessions are assigned to train/val/test by a permutation seeded with (42, subject). Subjects with 2 usable recordings: one to train (seeded), the other to val or test, alternating across subjects (first to val). Subjects with 1 recording: train. Test is never used for any choice.

**Window and trials**: 3 s from each `mrk.pos` (7500 samples at 2500 Hz); a trial is kept only if the window fits in both the EEG and EMG recording and EEG preprocessing kept it. Reaching MI drops Rest (6 classes); all other tasks keep Rest.

| task | train rec / subj / trials | val rec / subj / trials | test rec / subj / trials |
|---|---|---|---|
| twist_MI | 22 / 22 / 4700 | 14 / 14 / 3000 | 13 / 13 / 2600 |
| twist_realMove | 25 / 25 / 5500 | 10 / 10 / 2308 | 10 / 10 / 2001 |
| multigrasp_MI | 25 / 25 / 7600 | 14 / 14 / 4500 | 14 / 14 / 4556 |
| multigrasp_realMove | 25 / 25 / 7600 | 12 / 12 / 3750 | 12 / 12 / 3600 |
| reaching_MI | 21 / 21 / 6300 | 7 / 7 / 2100 | 6 / 6 / 1800 |
| reaching_realMove | 23 / 23 / 13800 | 11 / 11 / 6600 | 11 / 11 / 6600 |

Source: [SP]. A subject can appear in more than one split (different sessions), so the split is recording-level (session-held-out), not subject-held-out.

**Preprocessing and models per branch**

| branch | preprocessing | model / training | seed |
|---|---|---|---|
| eeg_cnn | 60 EEG channels, 3 s window, no filter, block-average downsample x8 (312.5 Hz), per-trial per-channel z-score (`code/preprocess_dataset.py`) | LMDA-Net v1, AdamW lr 1e-3, batch 64, cosine schedule, 20 epochs (`code/train.py`) | 42 |
| eeg_feat | raw continuous EEG; mu (8-13 Hz) and beta (13-30 Hz) log10 Welch power per channel (120 features); features z-scored per recording over its own trials | LogisticRegression (lbfgs, max_iter 5000), fit on train (`outputs/feature_branches.py`) | - (deterministic) |
| emg_cnn | 7 EMG channels; whole-recording 20-450 Hz Butterworth band-pass (sosfiltfilt) + 50 Hz notch + z-score over the whole recording, 3 s window, block-average x8; SMOTE on train only | LMDA-Net (TF), v2 recipe, 30 epochs, tag `final` (`~/Downloads/emg_pipeline/scripts/train.py --norm recording --bp-high 450`) | 42 |
| emg_feat | 20-450 Hz band-pass + 50 Hz notch on the continuous signal; RMS, MAV, WL, ZC per channel (28 features); features z-scored per recording | LogisticRegression (lbfgs, max_iter 5000), fit on train (variant c) | - |
| eog_feat | 4 EOG channels + hEOG = L - R, vEOG = U - D; zero-phase Butterworth band-pass (band chosen on val from 0.5-10 / 0.5-20 / 0.1-30 Hz); z-score per channel over the whole recording; 36 window features (mean, std, slope, ptp, positive/negative area) | StandardScaler + LogisticRegression (class_weight balanced, C chosen on val), fit on train (`code/eog_train.py`, grid pre-registered in `code/eog_grid.md`) | 42 |
| fusion | hierarchical: P(Rest) from a Rest-weighted mix, movement classes from a renormalized movement mix | weights on a 0.1 simplex grid, two stages tuned on val (movement weights by val within-movement accuracy, then Rest weights by val balanced accuracy); ties to the most uniform weights | bootstrap seed 42 |

**Damaged EOG recording**: `EOG_session1_sub3_reaching_MI.mat` (a reaching MI *test* recording, 300 trials) fails to decompress (zlib error -3). A second extraction was byte-identical (same MD5), so the damage is in the source archive. It has no EOG predictions; reaching MI EOG comparisons use the remaining 1,500 test trials, and the full-set 4-branch numbers are unchanged. `EOG_session2_sub3_reaching_MI.mat` is also damaged but is in no split.

**Other dataset note**: `session1_sub17_twist_MI` and `session1_sub17_twist_realMove` are one continuous recording in the source data (non-overlapping trial markers); both are in train, so no evaluation trial is affected.

## 4. Original draft vs. current protocol

Draft = `~/Downloads/October2026_EEG_EMG_Exo_Capstone.pdf`, Tables I (RM) and II (MI); metric: accuracy. Old protocol: random trial-level 70/15/15 split (seed 42) within each task/paradigm, so trials of the same recording sit in train and test.

**The draft's Fusion column is not a fused classifier.** It is FusionScore = (A_EEG^2 + A_EMG^2 + A_EOG^2) / (A_EEG + A_EMG + A_EOG) of the three single-modality accuracies (draft eqs. 47-49). Recomputed from the draft's own columns:

| task | draft Fusion | recomputed from draft columns |
|---|---|---|
| reaching_realMove | 0.6012 | 0.6012 |
| twist_realMove | 0.6213 | 0.6213 |
| multigrasp_realMove | 0.7072 | 0.7071 |
| reaching_MI | 0.5014 | 0.5014 |
| twist_MI | 0.5778 | 0.5778 |
| multigrasp_MI | 0.5804 | 0.5804 |

Because it is a weighted mean of accuracies, it cannot exceed the best single modality and has no test-set counterpart in the current protocol (the 4/5-branch fusions are actual classifiers).

**Single-modality draft numbers traced to existing outputs**

| task | modality | draft | old-protocol output found | value there | current protocol (test) |
|---|---|---|---|---|---|
| reaching_realMove | EMG | 0.7280 | `emg_pipeline/outputs/emg_reaching_realMove/results.json` (test split of the random split, n_test 6750, 1250 samples at 312.5 Hz = 4 s windows, 7 classes) | acc 0.7281; macro-F1 0.5822; balAcc 0.601 (derived from its saved confusion matrix) | emg_cnn acc 0.664, balAcc 0.535, macro-F1 0.488 [FF] |
| reaching_realMove | EEG | 0.5052 | not found | - | eeg_cnn acc 0.500, balAcc 0.143, macro-F1 0.095 [FF] |
| reaching_realMove | EOG | 0.5164 | not found | - | eog_feat balAcc 0.225; accuracy n/a (not saved) [ET] |
| twist_realMove | EMG | 0.6880 | `emg_pipeline/outputs/emg_twist_realMove/results.json` (test split of the random split, n_test 2372, 1250 samples at 312.5 Hz = 4 s windows, 3 classes) | acc 0.6880; macro-F1 0.6016; balAcc 0.583 (derived from its saved confusion matrix) | emg_cnn acc 0.587, balAcc 0.500, macro-F1 0.489 [FF] |
| twist_realMove | EEG | 0.6117 | `code/Twist_RealMove_Training_Report.docx` | 0.6118 (best val acc 61.18% (epoch 37); VALIDATION, not test) | eeg_cnn acc 0.534, balAcc 0.386, macro-F1 0.317 [FF] |
| twist_realMove | EOG | 0.5482 | not found | - | eog_feat balAcc 0.443; accuracy n/a (not saved) [ET] |
| multigrasp_realMove | EMG | 0.8060 | `emg_pipeline/outputs/emg_multigrasp_realMove/results.json` (test split of the random split, n_test 3420, 1250 samples at 312.5 Hz = 4 s windows, 4 classes) | acc 0.8064; macro-F1 0.7510; balAcc 0.742 (derived from its saved confusion matrix) | emg_cnn acc 0.762, balAcc 0.689, macro-F1 0.691 [FF] |
| multigrasp_realMove | EEG | 0.6178 | `code/Multigrasp_RealMove_Training_Report.docx` | 0.6178 (best val acc 61.78% (epoch 36); VALIDATION, not test) | eeg_cnn acc 0.585, balAcc 0.389, macro-F1 0.389 [FF] |
| multigrasp_realMove | EOG | 0.6706 | not found | - | eog_feat balAcc 0.588; accuracy n/a (not saved) [ET] |
| reaching_MI | EMG | 0.5000 | `emg_pipeline/outputs/emg_reaching_MI/results.json` (test split of the random split, n_test 6750, 1250 samples at 312.5 Hz = 4 s windows, 7 classes) | acc 0.5004; macro-F1 0.1023; balAcc 0.146 (derived from its saved confusion matrix) | emg_cnn acc 0.182, balAcc 0.182, macro-F1 0.119 [FF] |
| reaching_MI | EEG | 0.5204 | not found | - | eeg_cnn acc 0.196, balAcc 0.196, macro-F1 0.175 [FF] |
| reaching_MI | EOG | 0.4824 | not found | - | eog_feat balAcc 0.206 (subset); accuracy n/a (not saved) [ET] |
| twist_MI | EMG | 0.5590 | `emg_pipeline/outputs/emg_twist_MI/results.json` (test split of the random split, n_test 2340, 1250 samples at 312.5 Hz = 4 s windows, 3 classes) | acc 0.5585; macro-F1 0.3650; balAcc 0.412 (derived from its saved confusion matrix) | emg_cnn acc 0.440, balAcc 0.337, macro-F1 0.302 [FF] |
| twist_MI | EEG | 0.5981 | not found | - | eeg_cnn acc 0.545, balAcc 0.435, macro-F1 0.375 [FF] |
| twist_MI | EOG | 0.5750 | not found | - | eog_feat balAcc 0.486; accuracy n/a (not saved) [ET] |
| multigrasp_MI | EMG | 0.5260 | `emg_pipeline/outputs/emg_multigrasp_MI/results.json` (test split of the random split, n_test 3496, 1250 samples at 312.5 Hz = 4 s windows, 4 classes) | acc 0.5257; macro-F1 0.2373; balAcc 0.288 (derived from its saved confusion matrix) | emg_cnn acc 0.313, balAcc 0.251, macro-F1 0.194 [FF] |
| multigrasp_MI | EEG | 0.6313 | `code/Multigrasp_MI_Training_Report.docx` (does not match) | 0.6025 (best val acc 60.25% (epoch 40)) | eeg_cnn acc 0.571, balAcc 0.321, macro-F1 0.302 [FF] |
| multigrasp_MI | EOG | 0.5742 | not found | - | eog_feat balAcc 0.519; accuracy n/a (not saved) [ET] |

Notes on comparability (facts, no estimates):
- Old EMG runs: random trial-level split, 4 s windows, reaching MI with 7 classes (Rest kept); the current protocol uses 3 s windows, recording-level split, reaching MI with 6 classes. The old reaching MI EMG model predicts Rest for nearly all trials (accuracy 0.500 equals the Rest share).
- Old EEG numbers that could be traced are best *validation* accuracies with the checkpoint selected on that same validation set; no old-protocol EEG *test* number was found.
- Accuracy is inflated by the Rest majority (about 50% of trials in all tasks except reaching MI); balanced accuracy is the primary metric in the current protocol.

## Not found / not available

- Draft EEG accuracies for reaching RM (0.5052), reaching MI (0.5204), twist MI (0.5981): no source output found. Draft multigrasp MI EEG 0.6313 does not match the only old report found (best val 0.6025). The only literal 0.5204 found is the epoch-1 validation accuracy in the multigrasp MI report (a different task); not treated as a source.
- Draft EOG accuracies (all six): no old-protocol EOG output found anywhere searched (`~/Projects/EEG_Capstone`, `~/eeg_capstone`, `~/Downloads/emg_pipeline`, `~/Documents`).
- Old-protocol test numbers for EEG: none saved (the twist realMove report states the test evaluation was not run).
- Current protocol: accuracy (plain) for eog_feat and the 5-branch fusion was not saved; CIs for macro-F1, within-movement balanced accuracy and P(Rest) AUC of the four original branches were not saved.
- Reaching MI: the four original branches on the 1,500-trial subset were not scored (only the 4-branch fusion was recomputed on it).
- An isolated ablation of Rest-gate decoupling (same branch mix for Rest and movement vs. separate) was never run.
