# Post-hoc ablations (interpretation only; tuned on VAL, TEST scored once each)

Main results in fusion_final_table.md are unchanged. CIs: 95% bootstrap over test subjects, B=2000, seed 42. 'Full - variant' is paired (same resamples).


## twist_MI  (test 2600 trials, 13 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.3, 0.2, 0.5, 0.0], move [0.0, 0.0, 0.4, 0.6] | 0.501 | 0.484 [0.429, 0.545] | — |
| EEG only | rest [0.4, 0.6, 0.0, 0.0], move [0.6, 0.4, 0.0, 0.0] | 0.432 | 0.438 [0.397, 0.484] | +0.046 [0.021, 0.073] |
| EMG only | rest [0.0, 0.0, 0.8, 0.2], move [0.0, 0.0, 0.4, 0.6] | 0.384 | 0.352 [0.330, 0.375] | +0.132 [0.090, 0.178] |
| eeg_cnn | uncalibrated | 0.415 | 0.435 [0.386, 0.488] | +0.049 [0.006, 0.084] |
| eeg_cnn + Rest bias | b = -0.2 | 0.423 | 0.450 [0.397, 0.508] | +0.034 [0.007, 0.061] |
| eeg_feat | uncalibrated | 0.434 | 0.441 [0.401, 0.482] | +0.044 [0.012, 0.080] |
| eeg_feat + Rest bias | b = -1.1 | 0.456 | 0.468 [0.426, 0.514] | +0.016 [-0.017, 0.057] |
| emg_cnn | uncalibrated | 0.343 | 0.334 [0.323, 0.343] | +0.150 [0.099, 0.207] |
| emg_cnn + Rest bias | b = +0.4 | 0.350 | 0.340 [0.328, 0.352] | +0.144 [0.092, 0.203] |
| emg_feat | uncalibrated | 0.337 | 0.334 [0.329, 0.338] | +0.151 [0.095, 0.211] |
| emg_feat + Rest bias | b = -0.9 | 0.383 | 0.343 [0.323, 0.362] | +0.141 [0.090, 0.199] |

## twist_realMove  (test 2001 trials, 10 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.3, 0.7, 0.0], move [0.4, 0.1, 0.2, 0.3] | 0.632 | 0.582 [0.485, 0.682] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.8, 0.2, 0.0, 0.0] | 0.457 | 0.496 [0.473, 0.520] | +0.086 [-0.006, 0.184] |
| EMG only | rest [0.0, 0.0, 0.6, 0.4], move [0.0, 0.0, 0.1, 0.9] | 0.622 | 0.574 [0.478, 0.673] | +0.008 [-0.013, 0.029] |
| eeg_cnn | uncalibrated | 0.394 | 0.386 [0.353, 0.432] | +0.197 [0.099, 0.299] |
| eeg_cnn + Rest bias | b = -0.9 | 0.454 | 0.474 [0.437, 0.508] | +0.108 [0.013, 0.205] |
| eeg_feat | uncalibrated | 0.455 | 0.496 [0.468, 0.523] | +0.086 [-0.008, 0.184] |
| eeg_feat + Rest bias | b = -0.9 | 0.480 | 0.516 [0.487, 0.552] | +0.066 [-0.033, 0.170] |
| emg_cnn | uncalibrated | 0.592 | 0.479 [0.420, 0.546] | +0.103 [0.053, 0.155] |
| emg_cnn + Rest bias | b = -0.4 | 0.602 | 0.488 [0.441, 0.537] | +0.094 [0.020, 0.169] |
| emg_feat | uncalibrated | 0.507 | 0.512 [0.451, 0.567] | +0.070 [-0.004, 0.137] |
| emg_feat + Rest bias | b = -0.9 | 0.606 | 0.619 [0.550, 0.686] | -0.037 [-0.105, 0.026] |

## multigrasp_MI  (test 4556 trials, 14 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 1.0, 0.0, 0.0], move [0.2, 0.0, 0.7, 0.1] | 0.381 | 0.360 [0.323, 0.408] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.9, 0.1, 0.0, 0.0] | 0.411 | 0.395 [0.347, 0.456] | -0.035 [-0.050, -0.021] |
| EMG only | rest [0.0, 0.0, 1.0, 0.0], move [0.0, 0.0, 1.0, 0.0] | 0.260 | 0.259 [0.244, 0.276] | +0.101 [0.063, 0.147] |
| eeg_cnn | uncalibrated | 0.332 | 0.321 [0.275, 0.382] | +0.039 [0.014, 0.062] |
| eeg_cnn + Rest bias | b = -1.1 | 0.502 | 0.483 [0.415, 0.561] | -0.123 [-0.166, -0.080] |
| eeg_feat | uncalibrated | 0.346 | 0.336 [0.308, 0.368] | +0.024 [0.004, 0.047] |
| eeg_feat + Rest bias | b = -0.9 | 0.379 | 0.376 [0.342, 0.417] | -0.016 [-0.032, -0.002] |
| emg_cnn | uncalibrated | 0.260 | 0.259 [0.244, 0.276] | +0.101 [0.063, 0.147] |
| emg_cnn + Rest bias | b = -0.4 | 0.282 | 0.268 [0.250, 0.288] | +0.092 [0.051, 0.141] |
| emg_feat | uncalibrated | 0.255 | 0.251 [0.250, 0.254] | +0.109 [0.071, 0.157] |
| emg_feat + Rest bias | b = -1.1 | 0.277 | 0.266 [0.255, 0.277] | +0.094 [0.054, 0.145] |

## multigrasp_realMove  (test 3600 trials, 12 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.1, 0.0, 0.6, 0.3], move [0.5, 0.0, 0.1, 0.4] | 0.802 | 0.784 [0.718, 0.841] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.8, 0.2, 0.0, 0.0] | 0.522 | 0.541 [0.482, 0.604] | +0.244 [0.182, 0.298] |
| EMG only | rest [0.0, 0.0, 0.5, 0.5], move [0.0, 0.0, 0.4, 0.6] | 0.759 | 0.754 [0.697, 0.808] | +0.030 [0.005, 0.053] |
| eeg_cnn | uncalibrated | 0.371 | 0.389 [0.341, 0.452] | +0.395 [0.324, 0.462] |
| eeg_cnn + Rest bias | b = -1.1 | 0.524 | 0.562 [0.509, 0.615] | +0.223 [0.162, 0.282] |
| eeg_feat | uncalibrated | 0.419 | 0.442 [0.401, 0.482] | +0.343 [0.278, 0.398] |
| eeg_feat + Rest bias | b = -1.1 | 0.459 | 0.484 [0.444, 0.522] | +0.301 [0.239, 0.354] |
| emg_cnn | uncalibrated | 0.712 | 0.739 [0.679, 0.792] | +0.045 [0.008, 0.086] |
| emg_cnn + Rest bias | b = -0.0 | 0.712 | 0.739 [0.679, 0.792] | +0.045 [0.008, 0.086] |
| emg_feat | uncalibrated | 0.696 | 0.672 [0.601, 0.741] | +0.112 [0.075, 0.152] |
| emg_feat + Rest bias | b = -0.8 | 0.722 | 0.688 [0.618, 0.753] | +0.096 [0.064, 0.129] |

## reaching_MI  (test 1800 trials, 6 subjects; Rest: none)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest -, move [0.9, 0.0, 0.1, 0.0] | 0.220 | 0.200 [0.177, 0.229] | — |
| EEG only | rest -, move [1.0, 0.0, 0.0, 0.0] | 0.218 | 0.196 [0.173, 0.223] | +0.004 [-0.001, 0.010] |
| EMG only | rest -, move [0.0, 0.0, 0.8, 0.2] | 0.189 | 0.189 [0.180, 0.200] | +0.011 [-0.012, 0.034] |
| eeg_cnn | uncalibrated | 0.218 | 0.196 [0.173, 0.223] | +0.004 [-0.001, 0.010] |
| eeg_feat | uncalibrated | 0.185 | 0.184 [0.169, 0.205] | +0.016 [0.004, 0.027] |
| emg_cnn | uncalibrated | 0.182 | 0.174 [0.158, 0.189] | +0.026 [-0.004, 0.053] |
| emg_feat | uncalibrated | 0.178 | 0.188 [0.175, 0.204] | +0.012 [-0.018, 0.041] |

No Rest class: Rest-bias calibration not applicable.

## reaching_realMove  (test 6600 trials, 11 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.0, 0.9, 0.1], move [0.4, 0.1, 0.2, 0.3] | 0.533 | 0.556 [0.500, 0.617] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.7, 0.3, 0.0, 0.0] | 0.189 | 0.185 [0.175, 0.197] | +0.371 [0.316, 0.430] |
| EMG only | rest [0.0, 0.0, 0.8, 0.2], move [0.0, 0.0, 0.5, 0.5] | 0.525 | 0.550 [0.499, 0.606] | +0.005 [-0.012, 0.020] |
| eeg_cnn | uncalibrated | 0.143 | 0.143 [0.143, 0.143] | +0.413 [0.357, 0.474] |
| eeg_cnn + Rest bias | b = -1.4 | 0.200 | 0.203 [0.188, 0.219] | +0.353 [0.292, 0.418] |
| eeg_feat | uncalibrated | 0.204 | 0.201 [0.185, 0.219] | +0.355 [0.302, 0.411] |
| eeg_feat + Rest bias | b = -1.5 | 0.249 | 0.253 [0.222, 0.284] | +0.303 [0.246, 0.365] |
| emg_cnn | uncalibrated | 0.499 | 0.528 [0.480, 0.582] | +0.027 [0.004, 0.052] |
| emg_cnn + Rest bias | b = +0.1 | 0.499 | 0.529 [0.480, 0.582] | +0.027 [0.004, 0.051] |
| emg_feat | uncalibrated | 0.416 | 0.415 [0.365, 0.465] | +0.140 [0.101, 0.179] |
| emg_feat + Rest bias | b = -1.7 | 0.464 | 0.477 [0.411, 0.544] | +0.079 [0.043, 0.117] |
