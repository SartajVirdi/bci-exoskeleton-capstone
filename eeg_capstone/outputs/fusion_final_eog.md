# Four- vs five-branch fusion (VAL only; weights tuned on VAL, so optimistic)

No test predictions were read. Within-movement = balanced accuracy on non-Rest trials, argmax over movement classes.


## twist_MI  (VAL 3000 trials; classes Left, Right, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.445 | 0.439 | 0.554 | 0.750 |
| five-branch | 0.514 | 0.515 | 0.559 | 0.788 |
| eeg_cnn | 0.415 | 0.362 | 0.500 | 0.699 |
| eeg_feat | 0.434 | 0.428 | 0.502 | 0.750 |
| emg_cnn | 0.340 | 0.328 | 0.496 | 0.523 |
| emg_feat | 0.336 | 0.246 | 0.537 | 0.538 |
| eog_feat | 0.470 | 0.465 | 0.519 | 0.754 |

four-branch weights: movement {'eeg_cnn': 0.2, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.6}; rest {'eeg_cnn': 0.0, 'eeg_feat': 1.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.1, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.1, 'eeg_feat': 0.2, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}

## twist_realMove  (VAL 2308 trials; classes Left, Right, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.628 | 0.655 | 0.771 | 0.887 |
| five-branch | 0.665 | 0.684 | 0.773 | 0.880 |
| eeg_cnn | 0.394 | 0.345 | 0.506 | 0.766 |
| eeg_feat | 0.455 | 0.455 | 0.494 | 0.790 |
| emg_cnn | 0.608 | 0.613 | 0.655 | 0.844 |
| emg_feat | 0.540 | 0.563 | 0.762 | 0.766 |
| eog_feat | 0.409 | 0.400 | 0.509 | 0.663 |

four-branch weights: movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.3, 'emg_cnn': 0.7, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4, 'eog_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.4, 'emg_feat': 0.0, 'eog_feat': 0.5}

## multigrasp_MI  (VAL 4500 trials; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.440 | 0.440 | 0.544 | 0.732 |
| five-branch | 0.578 | 0.557 | 0.636 | 0.790 |
| eeg_cnn | 0.332 | 0.317 | 0.543 | 0.777 |
| eeg_feat | 0.346 | 0.341 | 0.375 | 0.775 |
| emg_cnn | 0.252 | 0.186 | 0.337 | 0.497 |
| emg_feat | 0.255 | 0.184 | 0.348 | 0.552 |
| eog_feat | 0.562 | 0.519 | 0.627 | 0.777 |

four-branch weights: movement {'eeg_cnn': 0.8, 'eeg_feat': 0.0, 'emg_cnn': 0.2, 'emg_feat': 0.0}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.4, 'emg_cnn': 0.6, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.1, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.3, 'eog_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.0, 'eog_feat': 0.7}

## multigrasp_realMove  (VAL 3750 trials; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.766 | 0.781 | 0.811 | 0.964 |
| five-branch | 0.774 | 0.788 | 0.818 | 0.962 |
| eeg_cnn | 0.371 | 0.372 | 0.611 | 0.781 |
| eeg_feat | 0.419 | 0.416 | 0.440 | 0.867 |
| emg_cnn | 0.640 | 0.630 | 0.653 | 0.870 |
| emg_feat | 0.694 | 0.707 | 0.716 | 0.939 |
| eog_feat | 0.479 | 0.424 | 0.576 | 0.665 |

four-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.4}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.5, 'emg_feat': 0.4}

five-branch weights: movement {'eeg_cnn': 0.3, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3, 'eog_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.4, 'eog_feat': 0.3}

## reaching_MI  (VAL 2100 trials; classes Forward, Backward, Left, Right, Up, Down)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.218 | 0.207 | 0.218 | n/a |
| five-branch | 0.246 | 0.229 | 0.246 | n/a |
| eeg_cnn | 0.218 | 0.207 | 0.218 | n/a |
| eeg_feat | 0.185 | 0.184 | 0.185 | n/a |
| emg_cnn | 0.171 | 0.116 | 0.171 | n/a |
| emg_feat | 0.170 | 0.167 | 0.170 | n/a |
| eog_feat | 0.237 | 0.221 | 0.237 | n/a |

four-branch weights: movement {'eeg_cnn': 1.0, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.3, 'eeg_feat': 0.0, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.7}

## reaching_realMove  (VAL 6600 trials; classes Forward, Backward, Left, Right, Up, Down, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.523 | 0.514 | 0.500 | 0.970 |
| five-branch | 0.537 | 0.524 | 0.513 | 0.971 |
| eeg_cnn | 0.143 | 0.095 | 0.178 | 0.723 |
| eeg_feat | 0.204 | 0.201 | 0.206 | 0.833 |
| emg_cnn | 0.480 | 0.429 | 0.438 | 0.970 |
| emg_feat | 0.420 | 0.423 | 0.439 | 0.927 |
| eog_feat | 0.232 | 0.206 | 0.236 | 0.689 |

four-branch weights: movement {'eeg_cnn': 0.6, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 1.0, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.1, 'emg_feat': 0.2, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.0, 'eog_feat': 0.4}
