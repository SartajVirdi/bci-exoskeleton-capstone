# Four- vs five-branch fusion (VAL only; weights tuned on VAL, so optimistic)

No test predictions were read. Within-movement = balanced accuracy on non-Rest trials, argmax over movement classes.


## twist_MI  (VAL 3000 trials; classes Left, Right, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.501 | 0.499 | 0.561 | 0.766 |
| five-branch | 0.517 | 0.517 | 0.561 | 0.797 |
| eeg_cnn | 0.415 | 0.362 | 0.500 | 0.699 |
| eeg_feat | 0.434 | 0.428 | 0.502 | 0.750 |
| emg_cnn | 0.343 | 0.177 | 0.501 | 0.518 |
| emg_feat | 0.337 | 0.244 | 0.553 | 0.539 |
| eog_feat | 0.470 | 0.465 | 0.519 | 0.754 |

four-branch weights: movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.4, 'emg_feat': 0.6}; rest {'eeg_cnn': 0.3, 'eeg_feat': 0.2, 'emg_cnn': 0.5, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.4, 'emg_feat': 0.6, 'eog_feat': 0.0}; rest {'eeg_cnn': 0.2, 'eeg_feat': 0.2, 'emg_cnn': 0.3, 'emg_feat': 0.0, 'eog_feat': 0.3}

## twist_realMove  (VAL 2308 trials; classes Left, Right, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.632 | 0.647 | 0.768 | 0.850 |
| five-branch | 0.646 | 0.653 | 0.768 | 0.830 |
| eeg_cnn | 0.394 | 0.345 | 0.506 | 0.766 |
| eeg_feat | 0.455 | 0.455 | 0.494 | 0.790 |
| emg_cnn | 0.592 | 0.589 | 0.711 | 0.794 |
| emg_feat | 0.507 | 0.520 | 0.763 | 0.747 |
| eog_feat | 0.409 | 0.400 | 0.509 | 0.663 |

four-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.3, 'emg_cnn': 0.7, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.2, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.1, 'eog_feat': 0.6}

## multigrasp_MI  (VAL 4500 trials; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.381 | 0.394 | 0.564 | 0.775 |
| five-branch | 0.576 | 0.566 | 0.645 | 0.795 |
| eeg_cnn | 0.332 | 0.317 | 0.543 | 0.777 |
| eeg_feat | 0.346 | 0.341 | 0.375 | 0.775 |
| emg_cnn | 0.260 | 0.221 | 0.353 | 0.541 |
| emg_feat | 0.255 | 0.184 | 0.345 | 0.550 |
| eog_feat | 0.562 | 0.519 | 0.627 | 0.777 |

four-branch weights: movement {'eeg_cnn': 0.2, 'eeg_feat': 0.0, 'emg_cnn': 0.7, 'emg_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 1.0, 'emg_cnn': 0.0, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.1, 'eog_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.0, 'emg_feat': 0.0, 'eog_feat': 0.9}

## multigrasp_realMove  (VAL 3750 trials; classes Cylindrical, Spherical, Lumbrical, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.802 | 0.801 | 0.808 | 0.976 |
| five-branch | 0.804 | 0.806 | 0.813 | 0.978 |
| eeg_cnn | 0.371 | 0.372 | 0.611 | 0.781 |
| eeg_feat | 0.419 | 0.416 | 0.440 | 0.867 |
| emg_cnn | 0.712 | 0.686 | 0.704 | 0.949 |
| emg_feat | 0.696 | 0.709 | 0.712 | 0.939 |
| eog_feat | 0.479 | 0.424 | 0.576 | 0.665 |

four-branch weights: movement {'eeg_cnn': 0.5, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.4}; rest {'eeg_cnn': 0.1, 'eeg_feat': 0.0, 'emg_cnn': 0.6, 'emg_feat': 0.3}

five-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.3, 'eog_feat': 0.2}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.1, 'emg_cnn': 0.6, 'emg_feat': 0.3, 'eog_feat': 0.0}

## reaching_MI  (VAL 2100 trials; classes Forward, Backward, Left, Right, Up, Down)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.220 | 0.210 | 0.220 | n/a |
| five-branch | 0.249 | 0.227 | 0.249 | n/a |
| eeg_cnn | 0.218 | 0.207 | 0.218 | n/a |
| eeg_feat | 0.185 | 0.184 | 0.185 | n/a |
| emg_cnn | 0.182 | 0.089 | 0.182 | n/a |
| emg_feat | 0.178 | 0.172 | 0.178 | n/a |
| eog_feat | 0.237 | 0.221 | 0.237 | n/a |

four-branch weights: movement {'eeg_cnn': 0.9, 'eeg_feat': 0.0, 'emg_cnn': 0.1, 'emg_feat': 0.0}

five-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.0, 'emg_cnn': 0.3, 'emg_feat': 0.0, 'eog_feat': 0.3}

## reaching_realMove  (VAL 6600 trials; classes Forward, Backward, Left, Right, Up, Down, Rest)

| method | balAcc | macro-F1 | within-mov balAcc | P(Rest) AUC |
|---|---|---|---|---|
| four-branch | 0.533 | 0.522 | 0.511 | 0.965 |
| five-branch | 0.543 | 0.527 | 0.520 | 0.967 |
| eeg_cnn | 0.143 | 0.095 | 0.178 | 0.723 |
| eeg_feat | 0.204 | 0.201 | 0.206 | 0.833 |
| emg_cnn | 0.499 | 0.464 | 0.468 | 0.957 |
| emg_feat | 0.416 | 0.418 | 0.438 | 0.926 |
| eog_feat | 0.232 | 0.206 | 0.236 | 0.689 |

four-branch weights: movement {'eeg_cnn': 0.4, 'eeg_feat': 0.1, 'emg_cnn': 0.2, 'emg_feat': 0.3}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.9, 'emg_feat': 0.1}

five-branch weights: movement {'eeg_cnn': 0.1, 'eeg_feat': 0.2, 'emg_cnn': 0.3, 'emg_feat': 0.3, 'eog_feat': 0.1}; rest {'eeg_cnn': 0.0, 'eeg_feat': 0.0, 'emg_cnn': 0.5, 'emg_feat': 0.1, 'eog_feat': 0.4}
