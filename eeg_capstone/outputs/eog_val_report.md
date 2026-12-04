# EOG feature branch: VAL-only report

All numbers are on VAL. No test predictions were produced or opened for EOG.


## twist_MI  (VAL: 3000 trials, 14 recordings; classes Left, Right, Rest)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.464 | 0.467 | 0.464 | 0.468 |
| 0.5-20 | 0.458 | **0.470** | 0.467 | 0.464 |
| 0.1-30 | 0.464 | 0.463 | 0.467 | 0.463 |

Selected: band 0.5-20 Hz, C=0.1

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.470 | 0.754 |
| eeg_cnn | 0.415 | 0.699 |
| eeg_feat | 0.434 | 0.750 |
| emg_cnn | 0.340 | 0.523 |
| emg_feat | 0.336 | 0.538 |

eog_feat VAL confusion matrix (rows true, cols pred; Left/Right/Rest):

```
[[ 202  302  196]
 [ 197  322  181]
 [ 286  257 1057]]
```

## twist_realMove  (VAL: 2308 trials, 10 recordings; classes Left, Right, Rest)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.397 | 0.406 | **0.409** | 0.408 |
| 0.5-20 | 0.393 | 0.403 | 0.407 | 0.405 |
| 0.1-30 | 0.402 | 0.405 | 0.404 | 0.403 |

Selected: band 0.5-10 Hz, C=1

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.409 | 0.663 |
| eeg_cnn | 0.394 | 0.766 |
| eeg_feat | 0.455 | 0.790 |
| emg_cnn | 0.608 | 0.844 |
| emg_feat | 0.540 | 0.766 |

eog_feat VAL confusion matrix (rows true, cols pred; Left/Right/Rest):

```
[[157 191 154]
 [156 205 140]
 [389 256 660]]
```

## multigrasp_MI  (VAL: 4500 trials, 14 recordings; classes Cylindrical, Spherical, Lumbrical, Rest)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.548 | 0.547 | 0.539 | 0.534 |
| 0.5-20 | 0.544 | 0.546 | 0.536 | 0.532 |
| 0.1-30 | **0.562** | 0.561 | 0.561 | 0.559 |

Selected: band 0.1-30 Hz, C=0.01

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.562 | 0.777 |
| eeg_cnn | 0.332 | 0.777 |
| eeg_feat | 0.346 | 0.775 |
| emg_cnn | 0.252 | 0.497 |
| emg_feat | 0.255 | 0.552 |

eog_feat VAL confusion matrix (rows true, cols pred; Cylindrical/Spherical/Lumbrical/Rest):

```
[[ 430  156   64  100]
 [  91  419  112   78]
 [ 100  138  401   61]
 [ 333  550  281 1186]]
```

## multigrasp_realMove  (VAL: 3750 trials, 12 recordings; classes Cylindrical, Spherical, Lumbrical, Rest)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.474 | 0.471 | 0.471 | 0.471 |
| 0.5-20 | 0.474 | 0.471 | 0.471 | 0.471 |
| 0.1-30 | 0.472 | 0.478 | 0.477 | **0.479** |

Selected: band 0.1-30 Hz, C=10

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.479 | 0.665 |
| eeg_cnn | 0.371 | 0.781 |
| eeg_feat | 0.419 | 0.867 |
| emg_cnn | 0.640 | 0.870 |
| emg_feat | 0.694 | 0.939 |

eog_feat VAL confusion matrix (rows true, cols pred; Cylindrical/Spherical/Lumbrical/Rest):

```
[[367  78  85  70]
 [108 236 155 101]
 [ 69 107 335  89]
 [422 478 360 690]]
```

## reaching_MI  (VAL: 2100 trials, 7 recordings; classes Forward, Backward, Left, Right, Up, Down)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.207 | 0.204 | 0.208 | 0.202 |
| 0.5-20 | 0.205 | 0.207 | 0.210 | 0.209 |
| 0.1-30 | **0.237** | 0.231 | 0.225 | 0.221 |

Selected: band 0.1-30 Hz, C=0.01

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.237 | n/a |
| eeg_cnn | 0.218 | n/a |
| eeg_feat | 0.185 | n/a |
| emg_cnn | 0.171 | n/a |
| emg_feat | 0.170 | n/a |

eog_feat VAL confusion matrix (rows true, cols pred; Forward/Backward/Left/Right/Up/Down):

```
[[147  14  31  33  74  51]
 [132   7  41  71  60  39]
 [114  11  95  47  51  32]
 [128   7  43  89  53  30]
 [157   9  35  22  97  30]
 [132   6  40  55  54  63]]
```

## reaching_realMove  (VAL: 6600 trials, 11 recordings; classes Forward, Backward, Left, Right, Up, Down, Rest)

VAL balanced accuracy grid (rows band in Hz, columns C):

| band | C=0.01 | C=0.1 | C=1 | C=10 |
|---|---|---|---|---|
| 0.5-10 | 0.219 | 0.218 | 0.220 | 0.220 |
| 0.5-20 | 0.217 | 0.216 | 0.215 | 0.212 |
| 0.1-30 | **0.232** | 0.229 | 0.227 | 0.227 |

Selected: band 0.1-30 Hz, C=0.01

| branch | VAL balAcc | VAL P(Rest) AUC |
|---|---|---|
| eog_feat | 0.232 | 0.689 |
| eeg_cnn | 0.143 | 0.723 |
| eeg_feat | 0.204 | 0.833 |
| emg_cnn | 0.480 | 0.970 |
| emg_feat | 0.420 | 0.927 |

eog_feat VAL confusion matrix (rows true, cols pred; Forward/Backward/Left/Right/Up/Down/Rest):

```
[[ 118   22  113  126   26   13  132]
 [  62   19  105  164   29   42  129]
 [  55   24  197   96   17   18  143]
 [  58   18  129  199   12   20  114]
 [  63   21  118  129   42   30  147]
 [  73   31  106  125   26   41  148]
 [ 440  140  397  423  140   88 1672]]
```
