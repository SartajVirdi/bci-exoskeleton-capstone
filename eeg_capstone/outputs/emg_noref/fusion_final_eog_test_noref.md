# EOG extension: TEST scoring with frozen VAL weights

Methods: eog_feat alone, four-branch and five-branch hierarchical fusion. 95% CIs: percentile bootstrap, B=2000, seed 42, resampling recordings (rec) or subjects (subj). Paired: five-branch minus four-branch on the same resamples.


## twist_MI  (2600 trials, 13 recordings, 13 subjects; classes Left, Right, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.486 | [0.438, 0.535] | [0.437, 0.535] |
| eog_feat | macro_f1 | 0.480 | [0.428, 0.531] | [0.429, 0.530] |
| eog_feat | within_movement_balanced_accuracy | 0.528 | [0.498, 0.555] | [0.499, 0.555] |
| eog_feat | rest_auc | 0.774 | [0.671, 0.868] | [0.674, 0.869] |
| four-branch | balanced_accuracy | 0.484 | [0.428, 0.541] | [0.429, 0.545] |
| four-branch | macro_f1 | 0.484 | [0.426, 0.540] | [0.427, 0.545] |
| four-branch | within_movement_balanced_accuracy | 0.511 | [0.481, 0.540] | [0.481, 0.540] |
| four-branch | rest_auc | 0.782 | [0.686, 0.869] | [0.691, 0.874] |
| five-branch | balanced_accuracy | 0.496 | [0.439, 0.551] | [0.442, 0.557] |
| five-branch | macro_f1 | 0.496 | [0.439, 0.550] | [0.441, 0.556] |
| five-branch | within_movement_balanced_accuracy | 0.511 | [0.481, 0.540] | [0.481, 0.540] |
| five-branch | rest_auc | 0.812 | [0.715, 0.895] | [0.721, 0.898] |
| five minus four | balanced_accuracy | +0.012 | [-0.002, +0.029] | [-0.002, +0.029] |
| five minus four | macro_f1 | +0.012 | [-0.002, +0.030] | [-0.002, +0.030] |
| five minus four | within_movement_balanced_accuracy | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] |
| five minus four | rest_auc | +0.030 | [+0.011, +0.048] | [+0.011, +0.049] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.4, 'emg_feat': 0.6}; rest {'eeg_cnn': 0.3, 'eeg_feat': 0.2, 'emg_cnn': 0.5, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.4, 'emg_feat': 0.6, 'eog_feat': 0.0}; rest {'eeg_cnn': 0.2, 'eeg_feat': 0.2, 'emg_cnn': 0.3, 'emg_feat': 0.0, 'eog_feat': 0.3}

## twist_realMove  (2001 trials, 10 recordings, 10 subjects; classes Left, Right, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.443 | [0.377, 0.513] | [0.376, 0.510] |
| eog_feat | macro_f1 | 0.441 | [0.374, 0.510] | [0.373, 0.506] |
| eog_feat | within_movement_balanced_accuracy | 0.505 | [0.472, 0.542] | [0.472, 0.541] |
| eog_feat | rest_auc | 0.720 | [0.598, 0.838] | [0.601, 0.833] |
| four-branch | balanced_accuracy | 0.582 | [0.478, 0.683] | [0.485, 0.682] |
| four-branch | macro_f1 | 0.594 | [0.477, 0.692] | [0.485, 0.689] |
| four-branch | within_movement_balanced_accuracy | 0.733 | [0.674, 0.794] | [0.678, 0.790] |
| four-branch | rest_auc | 0.806 | [0.771, 0.868] | [0.772, 0.869] |
| five-branch | balanced_accuracy | 0.619 | [0.540, 0.707] | [0.544, 0.699] |
| five-branch | macro_f1 | 0.626 | [0.541, 0.710] | [0.547, 0.706] |
| five-branch | within_movement_balanced_accuracy | 0.726 | [0.672, 0.783] | [0.673, 0.780] |
| five-branch | rest_auc | 0.833 | [0.756, 0.911] | [0.757, 0.908] |
| five minus four | balanced_accuracy | +0.037 | [-0.031, +0.106] | [-0.034, +0.105] |
| five minus four | macro_f1 | +0.032 | [-0.032, +0.109] | [-0.034, +0.109] |
| five minus four | within_movement_balanced_accuracy | -0.007 | [-0.023, +0.008] | [-0.022, +0.007] |
| five minus four | rest_auc | +0.027 | [-0.040, +0.085] | [-0.042, +0.083] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.3, 'emg_cnn': 0.7, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.2, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.1, 'eog_feat': 0.6}

## multigrasp_MI  (4556 trials, 14 recordings, 14 subjects; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.519 | [0.413, 0.628] | [0.419, 0.635] |
| eog_feat | macro_f1 | 0.477 | [0.371, 0.591] | [0.376, 0.596] |
| eog_feat | within_movement_balanced_accuracy | 0.610 | [0.507, 0.719] | [0.513, 0.724] |
| eog_feat | rest_auc | 0.748 | [0.635, 0.852] | [0.642, 0.857] |
| four-branch | balanced_accuracy | 0.360 | [0.324, 0.406] | [0.323, 0.408] |
| four-branch | macro_f1 | 0.366 | [0.319, 0.424] | [0.316, 0.425] |
| four-branch | within_movement_balanced_accuracy | 0.529 | [0.444, 0.621] | [0.445, 0.623] |
| four-branch | rest_auc | 0.788 | [0.727, 0.845] | [0.726, 0.846] |
| five-branch | balanced_accuracy | 0.516 | [0.412, 0.627] | [0.416, 0.634] |
| five-branch | macro_f1 | 0.505 | [0.396, 0.622] | [0.402, 0.628] |
| five-branch | within_movement_balanced_accuracy | 0.608 | [0.505, 0.716] | [0.510, 0.721] |
| five-branch | rest_auc | 0.776 | [0.670, 0.871] | [0.678, 0.876] |
| five minus four | balanced_accuracy | +0.156 | [+0.078, +0.234] | [+0.080, +0.236] |
| five minus four | macro_f1 | +0.139 | [+0.057, +0.219] | [+0.061, +0.222] |
| five minus four | within_movement_balanced_accuracy | +0.079 | [+0.053, +0.107] | [+0.053, +0.107] |
| five minus four | rest_auc | -0.012 | [-0.089, +0.057] | [-0.087, +0.056] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.2, 'eeg_feat': 0.0, 'emg_cnn': 0.7, 'emg_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 1.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.1, 'eog_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.9}

## multigrasp_realMove  (3600 trials, 12 recordings, 12 subjects; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.588 | [0.497, 0.683] | [0.501, 0.679] |
| eog_feat | macro_f1 | 0.520 | [0.444, 0.600] | [0.442, 0.601] |
| eog_feat | within_movement_balanced_accuracy | 0.707 | [0.603, 0.813] | [0.609, 0.813] |
| eog_feat | rest_auc | 0.781 | [0.683, 0.864] | [0.679, 0.863] |
| four-branch | balanced_accuracy | 0.784 | [0.711, 0.844] | [0.718, 0.841] |
| four-branch | macro_f1 | 0.787 | [0.714, 0.844] | [0.722, 0.843] |
| four-branch | within_movement_balanced_accuracy | 0.777 | [0.683, 0.848] | [0.693, 0.846] |
| four-branch | rest_auc | 0.981 | [0.973, 0.988] | [0.973, 0.988] |
| five-branch | balanced_accuracy | 0.805 | [0.726, 0.871] | [0.732, 0.868] |
| five-branch | macro_f1 | 0.809 | [0.730, 0.874] | [0.737, 0.871] |
| five-branch | within_movement_balanced_accuracy | 0.806 | [0.707, 0.887] | [0.714, 0.884] |
| five-branch | rest_auc | 0.982 | [0.975, 0.989] | [0.976, 0.990] |
| five minus four | balanced_accuracy | +0.021 | [+0.009, +0.032] | [+0.008, +0.032] |
| five minus four | macro_f1 | +0.021 | [+0.009, +0.033] | [+0.009, +0.033] |
| five minus four | within_movement_balanced_accuracy | +0.028 | [+0.014, +0.042] | [+0.014, +0.042] |
| five minus four | rest_auc | +0.002 | [+0.000, +0.003] | [+0.000, +0.003] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.5, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.4}; rest {'eeg_cnn': 0.1, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.3}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.3, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.6, 'emg_feat': 0.3, 'eog_feat': 0.0}

## reaching_MI  (1500 trials, 5 recordings, 5 subjects; classes Forward, Backward, Left, Right, Up, Down)

Excluded (no EOG predictions): session1_sub3_reaching_MI. All rows below use the remaining 1500 trials; the four-branch row is recomputed on this subset with its frozen weights. The full-set four-branch test balanced accuracy (1800 trials) is unchanged at 0.200.

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.206 | [0.176, 0.236] | [0.176, 0.236] |
| eog_feat | macro_f1 | 0.197 | [0.171, 0.213] | [0.171, 0.213] |
| eog_feat | within_movement_balanced_accuracy | 0.206 | [0.176, 0.236] | [0.176, 0.236] |
| eog_feat | rest_auc | n/a | n/a | n/a |
| four-branch | balanced_accuracy | 0.205 | [0.178, 0.237] | [0.178, 0.234] |
| four-branch | macro_f1 | 0.183 | [0.130, 0.216] | [0.128, 0.216] |
| four-branch | within_movement_balanced_accuracy | 0.205 | [0.178, 0.237] | [0.178, 0.234] |
| four-branch | rest_auc | n/a | n/a | n/a |
| five-branch | balanced_accuracy | 0.213 | [0.171, 0.254] | [0.167, 0.254] |
| five-branch | macro_f1 | 0.201 | [0.157, 0.233] | [0.154, 0.233] |
| five-branch | within_movement_balanced_accuracy | 0.213 | [0.171, 0.254] | [0.167, 0.254] |
| five-branch | rest_auc | n/a | n/a | n/a |
| five minus four | balanced_accuracy | +0.008 | [-0.023, +0.039] | [-0.023, +0.038] |
| five minus four | macro_f1 | +0.018 | [-0.003, +0.045] | [-0.003, +0.045] |
| five minus four | within_movement_balanced_accuracy | +0.008 | [-0.023, +0.039] | [-0.023, +0.038] |
| five minus four | rest_auc | n/a | n/a | n/a |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.9, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.0}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.0, 'eog_feat': 0.3}

## reaching_realMove  (6600 trials, 11 recordings, 11 subjects; classes Forward, Backward, Left, Right, Up, Down, Rest)

| method | metric | value | 95% CI rec | 95% CI subj |
|---|---|---|---|---|
| eog_feat | balanced_accuracy | 0.225 | [0.189, 0.263] | [0.189, 0.263] |
| eog_feat | macro_f1 | 0.201 | [0.168, 0.232] | [0.168, 0.233] |
| eog_feat | within_movement_balanced_accuracy | 0.245 | [0.214, 0.282] | [0.212, 0.283] |
| eog_feat | rest_auc | 0.666 | [0.553, 0.785] | [0.558, 0.780] |
| four-branch | balanced_accuracy | 0.556 | [0.496, 0.616] | [0.500, 0.617] |
| four-branch | macro_f1 | 0.534 | [0.475, 0.594] | [0.478, 0.596] |
| four-branch | within_movement_balanced_accuracy | 0.525 | [0.457, 0.585] | [0.464, 0.590] |
| four-branch | rest_auc | 0.971 | [0.945, 0.986] | [0.943, 0.987] |
| five-branch | balanced_accuracy | 0.564 | [0.509, 0.617] | [0.513, 0.618] |
| five-branch | macro_f1 | 0.538 | [0.483, 0.589] | [0.486, 0.592] |
| five-branch | within_movement_balanced_accuracy | 0.530 | [0.464, 0.587] | [0.470, 0.591] |
| five-branch | rest_auc | 0.971 | [0.940, 0.988] | [0.939, 0.988] |
| five minus four | balanced_accuracy | +0.008 | [-0.006, +0.025] | [-0.007, +0.026] |
| five minus four | macro_f1 | +0.004 | [-0.011, +0.022] | [-0.012, +0.023] |
| five minus four | within_movement_balanced_accuracy | +0.006 | [-0.010, +0.023] | [-0.010, +0.024] |
| five minus four | rest_auc | -0.000 | [-0.007, +0.003] | [-0.007, +0.003] |

four-branch weights (frozen from VAL): movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.9, 'emg_feat': 0.1}

five-branch weights (frozen from VAL): movement {'eeg_cnn': 0.1, 'eeg_feat': 0.2, 'emg_cnn': 0.3, 'emg_feat': 0.3, 'eog_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.5, 'emg_feat': 0.1, 'eog_feat': 0.4}
