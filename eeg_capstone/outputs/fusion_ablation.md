# Post-hoc ablations (interpretation only; tuned on VAL, TEST scored once each)

Main results in fusion_final_table.md are unchanged. CIs: 95% bootstrap over test subjects, B=2000, seed 42. 'Full - variant' is paired (same resamples).


## twist_MI  (test 2600 trials, 13 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 1.0, 0.0, 0.0], move [0.2, 0.0, 0.2, 0.6] | 0.445 | 0.428 [0.390, 0.473] | — |
| EEG only | rest [0.4, 0.6, 0.0, 0.0], move [0.6, 0.4, 0.0, 0.0] | 0.432 | 0.438 [0.397, 0.484] | -0.010 [-0.031, 0.009] |
| EMG only | rest [0.0, 0.0, 1.0, 0.0], move [0.0, 0.0, 0.8, 0.2] | 0.354 | 0.334 [0.314, 0.355] | +0.094 [0.059, 0.138] |
| eeg_cnn | uncalibrated | 0.415 | 0.435 [0.386, 0.488] | -0.007 [-0.051, 0.035] |
| eeg_cnn + Rest bias | b = -0.2 | 0.423 | 0.450 [0.397, 0.508] | -0.022 [-0.065, 0.018] |
| eeg_feat | uncalibrated | 0.434 | 0.441 [0.401, 0.482] | -0.013 [-0.036, 0.012] |
| eeg_feat + Rest bias | b = -1.1 | 0.456 | 0.468 [0.426, 0.514] | -0.040 [-0.069, -0.011] |
| emg_cnn | uncalibrated | 0.340 | 0.337 [0.322, 0.355] | +0.091 [0.052, 0.138] |
| emg_cnn + Rest bias | b = -0.5 | 0.350 | 0.336 [0.320, 0.352] | +0.092 [0.053, 0.136] |
| emg_feat | uncalibrated | 0.336 | 0.334 [0.331, 0.337] | +0.094 [0.055, 0.137] |
| emg_feat + Rest bias | b = -0.8 | 0.375 | 0.348 [0.329, 0.366] | +0.080 [0.045, 0.125] |

## twist_realMove  (test 2001 trials, 10 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.3, 0.7, 0.0], move [0.6, 0.1, 0.1, 0.2] | 0.628 | 0.581 [0.468, 0.703] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.8, 0.2, 0.0, 0.0] | 0.457 | 0.496 [0.473, 0.520] | +0.085 [-0.025, 0.202] |
| EMG only | rest [0.0, 0.0, 0.7, 0.3], move [0.0, 0.0, 0.3, 0.7] | 0.648 | 0.590 [0.483, 0.708] | -0.009 [-0.030, 0.012] |
| eeg_cnn | uncalibrated | 0.394 | 0.386 [0.353, 0.432] | +0.196 [0.080, 0.316] |
| eeg_cnn + Rest bias | b = -0.9 | 0.454 | 0.474 [0.437, 0.508] | +0.107 [-0.003, 0.228] |
| eeg_feat | uncalibrated | 0.455 | 0.496 [0.468, 0.523] | +0.085 [-0.027, 0.204] |
| eeg_feat + Rest bias | b = -0.9 | 0.480 | 0.516 [0.487, 0.552] | +0.065 [-0.052, 0.192] |
| emg_cnn | uncalibrated | 0.608 | 0.500 [0.430, 0.571] | +0.082 [0.024, 0.149] |
| emg_cnn + Rest bias | b = -0.4 | 0.625 | 0.521 [0.455, 0.589] | +0.061 [-0.034, 0.167] |
| emg_feat | uncalibrated | 0.540 | 0.548 [0.469, 0.628] | +0.033 [-0.042, 0.103] |
| emg_feat + Rest bias | b = -0.7 | 0.629 | 0.620 [0.533, 0.698] | -0.039 [-0.110, 0.029] |

## multigrasp_MI  (test 4556 trials, 14 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.4, 0.6, 0.0], move [0.8, 0.0, 0.2, 0.0] | 0.440 | 0.438 [0.375, 0.517] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.9, 0.1, 0.0, 0.0] | 0.411 | 0.395 [0.347, 0.456] | +0.043 [0.023, 0.065] |
| EMG only | rest [0.0, 0.0, 1.0, 0.0], move [0.0, 0.0, 0.8, 0.2] | 0.253 | 0.247 [0.231, 0.266] | +0.190 [0.126, 0.270] |
| eeg_cnn | uncalibrated | 0.332 | 0.321 [0.275, 0.382] | +0.117 [0.083, 0.153] |
| eeg_cnn + Rest bias | b = -1.1 | 0.502 | 0.483 [0.415, 0.561] | -0.045 [-0.084, -0.007] |
| eeg_feat | uncalibrated | 0.346 | 0.336 [0.308, 0.368] | +0.102 [0.059, 0.155] |
| eeg_feat + Rest bias | b = -0.9 | 0.379 | 0.376 [0.342, 0.417] | +0.062 [0.027, 0.102] |
| emg_cnn | uncalibrated | 0.252 | 0.251 [0.235, 0.269] | +0.186 [0.124, 0.267] |
| emg_cnn + Rest bias | b = +0.2 | 0.259 | 0.250 [0.234, 0.268] | +0.188 [0.124, 0.270] |
| emg_feat | uncalibrated | 0.255 | 0.251 [0.249, 0.253] | +0.187 [0.124, 0.267] |
| emg_feat + Rest bias | b = -1.1 | 0.279 | 0.263 [0.252, 0.275] | +0.175 [0.111, 0.256] |

## multigrasp_realMove  (test 3600 trials, 12 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.1, 0.5, 0.4], move [0.4, 0.1, 0.1, 0.4] | 0.766 | 0.763 [0.696, 0.823] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.8, 0.2, 0.0, 0.0] | 0.522 | 0.541 [0.482, 0.604] | +0.222 [0.164, 0.276] |
| EMG only | rest [0.0, 0.0, 0.5, 0.5], move [0.0, 0.0, 0.4, 0.6] | 0.727 | 0.736 [0.675, 0.795] | +0.027 [0.008, 0.044] |
| eeg_cnn | uncalibrated | 0.371 | 0.389 [0.341, 0.452] | +0.374 [0.302, 0.447] |
| eeg_cnn + Rest bias | b = -1.1 | 0.524 | 0.562 [0.509, 0.615] | +0.201 [0.140, 0.268] |
| eeg_feat | uncalibrated | 0.419 | 0.442 [0.401, 0.482] | +0.321 [0.266, 0.370] |
| eeg_feat + Rest bias | b = -1.1 | 0.459 | 0.484 [0.444, 0.522] | +0.279 [0.227, 0.322] |
| emg_cnn | uncalibrated | 0.640 | 0.689 [0.623, 0.755] | +0.073 [0.023, 0.126] |
| emg_cnn + Rest bias | b = -0.6 | 0.650 | 0.690 [0.630, 0.750] | +0.073 [0.024, 0.121] |
| emg_feat | uncalibrated | 0.694 | 0.686 [0.615, 0.754] | +0.077 [0.042, 0.116] |
| emg_feat + Rest bias | b = -0.9 | 0.723 | 0.703 [0.635, 0.765] | +0.059 [0.031, 0.091] |

## reaching_MI  (test 1800 trials, 6 subjects; Rest: none)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest -, move [1.0, 0.0, 0.0, 0.0] | 0.218 | 0.196 [0.173, 0.223] | — |
| EEG only | rest -, move [1.0, 0.0, 0.0, 0.0] | 0.218 | 0.196 [0.173, 0.223] | +0.000 [0.000, 0.000] |
| EMG only | rest -, move [0.0, 0.0, 0.2, 0.8] | 0.173 | 0.177 [0.158, 0.199] | +0.018 [-0.019, 0.043] |
| eeg_cnn | uncalibrated | 0.218 | 0.196 [0.173, 0.223] | +0.000 [0.000, 0.000] |
| eeg_feat | uncalibrated | 0.185 | 0.184 [0.169, 0.205] | +0.012 [-0.003, 0.022] |
| emg_cnn | uncalibrated | 0.171 | 0.182 [0.171, 0.194] | +0.014 [-0.014, 0.038] |
| emg_feat | uncalibrated | 0.170 | 0.174 [0.153, 0.197] | +0.022 [-0.015, 0.048] |

No Rest class: Rest-bias calibration not applicable.

## reaching_realMove  (test 6600 trials, 11 subjects; Rest: yes)

| variant | VAL-tuned setting | val balAcc | test balAcc [95% CI subj] | Full - variant [95% CI subj] |
|---|---|---|---|---|
| Full | rest [0.0, 0.0, 1.0, 0.0], move [0.6, 0.1, 0.1, 0.2] | 0.523 | 0.556 [0.503, 0.610] | — |
| EEG only | rest [0.0, 1.0, 0.0, 0.0], move [0.7, 0.3, 0.0, 0.0] | 0.189 | 0.185 [0.175, 0.197] | +0.371 [0.321, 0.421] |
| EMG only | rest [0.0, 0.0, 0.9, 0.1], move [0.0, 0.0, 0.3, 0.7] | 0.516 | 0.545 [0.491, 0.602] | +0.011 [-0.006, 0.026] |
| eeg_cnn | uncalibrated | 0.143 | 0.143 [0.143, 0.143] | +0.413 [0.360, 0.467] |
| eeg_cnn + Rest bias | b = -1.4 | 0.200 | 0.203 [0.188, 0.219] | +0.352 [0.299, 0.412] |
| eeg_feat | uncalibrated | 0.204 | 0.201 [0.185, 0.219] | +0.355 [0.309, 0.403] |
| eeg_feat + Rest bias | b = -1.5 | 0.249 | 0.253 [0.222, 0.284] | +0.303 [0.256, 0.356] |
| emg_cnn | uncalibrated | 0.480 | 0.535 [0.483, 0.591] | +0.021 [-0.004, 0.044] |
| emg_cnn + Rest bias | b = -0.1 | 0.480 | 0.535 [0.483, 0.590] | +0.021 [-0.004, 0.045] |
| emg_feat | uncalibrated | 0.420 | 0.415 [0.364, 0.462] | +0.140 [0.096, 0.183] |
| emg_feat + Rest bias | b = -1.4 | 0.466 | 0.476 [0.412, 0.538] | +0.079 [0.043, 0.118] |
