# EOG extension: TEST scoring with frozen VAL weights

Methods: eog_feat alone, four-branch and five-branch hierarchical fusion. 95% CIs: percentile bootstrap, B=2000, seed 42, resampling recordings (rec) or subjects (subj). Paired: five-branch minus four-branch on the same resamples.


## twist_MI  (2600 trials, 13 recordings, 13 subjects; classes Left, Right, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.486 | [0.438, 0.535] | [0.437, 0.535] |
| eog_feat | macro_f1 | 0.480 | [0.428, 0.531] | [0.429, 0.530] |
| eog_feat | within_movement_balanced_accuracy | 0.528 | [0.498, 0.555] | [0.499, 0.555] |
| eog_feat | rest_auc | 0.774 | [0.671, 0.868] | [0.674, 0.869] |
| four-branch | balanced_accuracy | 0.428 | [0.391, 0.470] | [0.390, 0.473] |
| four-branch | macro_f1 | 0.413 | [0.368, 0.460] | [0.366, 0.464] |
| four-branch | within_movement_balanced_accuracy | 0.509 | [0.470, 0.546] | [0.468, 0.547] |
| four-branch | rest_auc | 0.765 | [0.689, 0.841] | [0.692, 0.845] |
| five-branch | balanced_accuracy | 0.498 | [0.446, 0.552] | [0.447, 0.556] |
| five-branch | macro_f1 | 0.498 | [0.445, 0.551] | [0.447, 0.555] |
| five-branch | within_movement_balanced_accuracy | 0.511 | [0.485, 0.538] | [0.484, 0.538] |
| five-branch | rest_auc | 0.807 | [0.709, 0.894] | [0.712, 0.895] |
| five minus four | balanced_accuracy | +0.071 | [+0.033, +0.109] | [+0.036, +0.113] |
| five minus four | macro_f1 | +0.085 | [+0.043, +0.127] | [+0.046, +0.130] |
| five minus four | within_movement_balanced_accuracy | +0.002 | [-0.022, +0.030] | [-0.022, +0.028] |
| five minus four | rest_auc | +0.042 | [-0.013, +0.095] | [-0.010, +0.097] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.2, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.6}; rest {'eeg_cnn': 0.0, 'eeg_feat': 1.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.1, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.1, 'eeg_feat': 0.2, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}

## twist_realMove  (2001 trials, 10 recordings, 10 subjects; classes Left, Right, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.443 | [0.377, 0.513] | [0.376, 0.510] |
| eog_feat | macro_f1 | 0.441 | [0.374, 0.510] | [0.373, 0.506] |
| eog_feat | within_movement_balanced_accuracy | 0.505 | [0.472, 0.542] | [0.472, 0.541] |
| eog_feat | rest_auc | 0.720 | [0.598, 0.838] | [0.601, 0.833] |
| four-branch | balanced_accuracy | 0.581 | [0.459, 0.699] | [0.468, 0.703] |
| four-branch | macro_f1 | 0.604 | [0.450, 0.719] | [0.462, 0.723] |
| four-branch | within_movement_balanced_accuracy | 0.760 | [0.686, 0.819] | [0.686, 0.820] |
| four-branch | rest_auc | 0.849 | [0.827, 0.893] | [0.828, 0.895] |
| five-branch | balanced_accuracy | 0.607 | [0.513, 0.695] | [0.518, 0.696] |
| five-branch | macro_f1 | 0.624 | [0.519, 0.705] | [0.524, 0.704] |
| five-branch | within_movement_balanced_accuracy | 0.734 | [0.662, 0.792] | [0.664, 0.792] |
| five-branch | rest_auc | 0.849 | [0.792, 0.908] | [0.796, 0.908] |
| five minus four | balanced_accuracy | +0.026 | [-0.028, +0.086] | [-0.033, +0.080] |
| five minus four | macro_f1 | +0.020 | [-0.041, +0.098] | [-0.043, +0.095] |
| five minus four | within_movement_balanced_accuracy | -0.026 | [-0.044, -0.009] | [-0.045, -0.008] |
| five minus four | rest_auc | -0.000 | [-0.050, +0.043] | [-0.050, +0.043] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.3, 'emg_cnn': 0.7, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4, 'eog_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.4, 'emg_feat': 0.0, 'eog_feat': 0.5}

## multigrasp_MI  (4556 trials, 14 recordings, 14 subjects; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.519 | [0.413, 0.628] | [0.419, 0.635] |
| eog_feat | macro_f1 | 0.477 | [0.371, 0.591] | [0.376, 0.596] |
| eog_feat | within_movement_balanced_accuracy | 0.610 | [0.507, 0.719] | [0.513, 0.724] |
| eog_feat | rest_auc | 0.748 | [0.635, 0.852] | [0.642, 0.857] |
| four-branch | balanced_accuracy | 0.438 | [0.376, 0.515] | [0.375, 0.517] |
| four-branch | macro_f1 | 0.439 | [0.377, 0.514] | [0.376, 0.516] |
| four-branch | within_movement_balanced_accuracy | 0.533 | [0.454, 0.614] | [0.460, 0.617] |
| four-branch | rest_auc | 0.722 | [0.670, 0.783] | [0.668, 0.782] |
| five-branch | balanced_accuracy | 0.525 | [0.419, 0.637] | [0.423, 0.641] |
| five-branch | macro_f1 | 0.502 | [0.393, 0.617] | [0.398, 0.625] |
| five-branch | within_movement_balanced_accuracy | 0.601 | [0.495, 0.712] | [0.503, 0.716] |
| five-branch | rest_auc | 0.772 | [0.672, 0.864] | [0.680, 0.868] |
| five minus four | balanced_accuracy | +0.087 | [+0.024, +0.150] | [+0.028, +0.149] |
| five minus four | macro_f1 | +0.063 | [-0.005, +0.130] | [-0.005, +0.131] |
| five minus four | within_movement_balanced_accuracy | +0.068 | [+0.031, +0.105] | [+0.033, +0.108] |
| five minus four | rest_auc | +0.050 | [-0.034, +0.117] | [-0.032, +0.116] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.8, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.0}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.4, 'emg_cnn': 0.6, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.1, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.3, 'eog_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.0, 'eog_feat': 0.7}

## multigrasp_realMove  (3600 trials, 12 recordings, 12 subjects; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.588 | [0.497, 0.683] | [0.501, 0.679] |
| eog_feat | macro_f1 | 0.520 | [0.444, 0.600] | [0.442, 0.601] |
| eog_feat | within_movement_balanced_accuracy | 0.707 | [0.603, 0.813] | [0.609, 0.813] |
| eog_feat | rest_auc | 0.781 | [0.683, 0.864] | [0.679, 0.863] |
| four-branch | balanced_accuracy | 0.763 | [0.692, 0.823] | [0.696, 0.823] |
| four-branch | macro_f1 | 0.775 | [0.704, 0.831] | [0.707, 0.831] |
| four-branch | within_movement_balanced_accuracy | 0.768 | [0.678, 0.835] | [0.688, 0.834] |
| four-branch | rest_auc | 0.976 | [0.965, 0.988] | [0.964, 0.988] |
| five-branch | balanced_accuracy | 0.793 | [0.720, 0.855] | [0.726, 0.855] |
| five-branch | macro_f1 | 0.804 | [0.731, 0.862] | [0.736, 0.861] |
| five-branch | within_movement_balanced_accuracy | 0.807 | [0.717, 0.874] | [0.726, 0.873] |
| five-branch | rest_auc | 0.977 | [0.964, 0.988] | [0.963, 0.988] |
| five minus four | balanced_accuracy | +0.030 | [+0.020, +0.040] | [+0.019, +0.041] |
| five minus four | macro_f1 | +0.029 | [+0.018, +0.039] | [+0.018, +0.040] |
| five minus four | within_movement_balanced_accuracy | +0.038 | [+0.025, +0.052] | [+0.024, +0.053] |
| five minus four | rest_auc | +0.001 | [-0.003, +0.004] | [-0.004, +0.004] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.5, 'emg_feat': 0.4}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.3, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3, 'eog_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.3}

## reaching_MI  (1500 trials, 5 recordings, 5 subjects; classes Forward, Backward, Left, Right, Up, Down)

Excluded (no EOG predictions): session1_sub3_reaching_MI. All rows below use the remaining 1500 trials; the four-branch row is recomputed on this subset with its frozen weights. The full-set four-branch test balanced accuracy (1800 trials) is unchanged at 0.196.

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.206 | [0.176, 0.236] | [0.176, 0.236] |
| eog_feat | macro_f1 | 0.197 | [0.171, 0.213] | [0.171, 0.213] |
| eog_feat | within_movement_balanced_accuracy | 0.206 | [0.176, 0.236] | [0.176, 0.236] |
| eog_feat | rest_auc | n/a | n/a | n/a |
| four-branch | balanced_accuracy | 0.199 | [0.171, 0.229] | [0.171, 0.225] |
| four-branch | macro_f1 | 0.176 | [0.125, 0.209] | [0.123, 0.209] |
| four-branch | within_movement_balanced_accuracy | 0.199 | [0.171, 0.229] | [0.171, 0.225] |
| four-branch | rest_auc | n/a | n/a | n/a |
| five-branch | balanced_accuracy | 0.203 | [0.162, 0.245] | [0.162, 0.245] |
| five-branch | macro_f1 | 0.192 | [0.156, 0.219] | [0.156, 0.219] |
| five-branch | within_movement_balanced_accuracy | 0.203 | [0.162, 0.245] | [0.162, 0.245] |
| five-branch | rest_auc | n/a | n/a | n/a |
| five minus four | balanced_accuracy | +0.005 | [-0.017, +0.028] | [-0.017, +0.027] |
| five minus four | macro_f1 | +0.016 | [+0.005, +0.042] | [+0.006, +0.042] |
| five minus four | within_movement_balanced_accuracy | +0.005 | [-0.017, +0.028] | [-0.017, +0.027] |
| five minus four | rest_auc | n/a | n/a | n/a |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 1.0, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.3, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}

## reaching_realMove  (6600 trials, 11 recordings, 11 subjects; classes Forward, Backward, Left, Right, Up, Down, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.225 | [0.189, 0.263] | [0.189, 0.263] |
| eog_feat | macro_f1 | 0.201 | [0.168, 0.232] | [0.168, 0.233] |
| eog_feat | within_movement_balanced_accuracy | 0.245 | [0.214, 0.282] | [0.212, 0.283] |
| eog_feat | rest_auc | 0.666 | [0.553, 0.785] | [0.558, 0.780] |
| four-branch | balanced_accuracy | 0.556 | [0.501, 0.610] | [0.503, 0.610] |
| four-branch | macro_f1 | 0.544 | [0.490, 0.598] | [0.492, 0.600] |
| four-branch | within_movement_balanced_accuracy | 0.526 | [0.467, 0.580] | [0.471, 0.582] |
| four-branch | rest_auc | 0.977 | [0.958, 0.990] | [0.958, 0.990] |
| five-branch | balanced_accuracy | 0.566 | [0.514, 0.617] | [0.514, 0.618] |
| five-branch | macro_f1 | 0.552 | [0.500, 0.604] | [0.499, 0.606] |
| five-branch | within_movement_balanced_accuracy | 0.537 | [0.482, 0.590] | [0.485, 0.593] |
| five-branch | rest_auc | 0.975 | [0.952, 0.989] | [0.953, 0.989] |
| five minus four | balanced_accuracy | +0.010 | [-0.007, +0.023] | [-0.007, +0.023] |
| five minus four | macro_f1 | +0.008 | [-0.010, +0.023] | [-0.011, +0.022] |
| five minus four | within_movement_balanced_accuracy | +0.011 | [-0.008, +0.027] | [-0.008, +0.026] |
| five minus four | rest_auc | -0.003 | [-0.008, +0.001] | [-0.007, +0.001] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 1.0, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.0, 'eog_feat': 0.4}
