# Final fusion: extra analysis (frozen weights, no re-tuning)

CIs: 95% bootstrap, B=2000, seed 42. 'rec' resamples test recordings, 'subj' resamples test subjects (cluster bootstrap).


## twist_MI

Test: 2600 trials, 13 recordings, 13 subjects. Classes: Left, Right, Rest.

Test class distribution: Left 650 (25.0%), Right 650 (25.0%), Rest 1300 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.333.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.435 | [0.384, 0.485] | [0.386, 0.488] | 0.501 |
| eeg_feat | 0.441 | [0.403, 0.481] | [0.401, 0.482] | 0.519 |
| emg_cnn | 0.337 | [0.322, 0.354] | [0.322, 0.355] | 0.505 |
| emg_feat | 0.334 | [0.331, 0.337] | [0.331, 0.337] | 0.503 |
| flat CNNs (equal) | 0.400 | [0.360, 0.442] | [0.358, 0.443] | 0.501 |
| flat all (equal) | 0.374 | [0.350, 0.401] | [0.350, 0.402] | 0.528 |
| hier uniform | 0.369 | [0.348, 0.394] | [0.347, 0.394] | 0.535 |
| hier tuned | 0.428 | [0.391, 0.470] | [0.390, 0.473] | 0.509 |

Paired difference, hier tuned - eeg_feat (val-best branch): -0.013  rec [-0.036, 0.011]  subj [-0.036, 0.012]

Predicted-class counts on test (branches):

| branch | Left | Right | Rest |
|---|---|---|---|
| true | 650 | 650 | 1300 |
| eeg_cnn | 713 | 0 | 1887 |
| eeg_feat | 333 | 397 | 1870 |
| emg_cnn | 561 | 107 | 1932 |
| emg_feat | 29 | 17 | 2554 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.742 |
| eeg_feat | 0.765 |
| emg_cnn | 0.517 |
| emg_feat | 0.532 |

## twist_realMove

Test: 2001 trials, 10 recordings, 10 subjects. Classes: Left, Right, Rest.

Test class distribution: Left 501 (25.0%), Right 500 (25.0%), Rest 1000 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.333.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.386 | [0.352, 0.433] | [0.353, 0.432] | 0.507 |
| eeg_feat | 0.496 | [0.469, 0.524] | [0.468, 0.523] | 0.495 |
| emg_cnn | 0.500 | [0.426, 0.569] | [0.430, 0.571] | 0.613 |
| emg_feat | 0.548 | [0.466, 0.622] | [0.469, 0.628] | 0.754 |
| flat CNNs (equal) | 0.500 | [0.402, 0.591] | [0.408, 0.595] | 0.609 |
| flat all (equal) | 0.530 | [0.448, 0.610] | [0.451, 0.613] | 0.702 |
| hier uniform | 0.535 | [0.452, 0.616] | [0.455, 0.618] | 0.723 |
| hier tuned | 0.581 | [0.459, 0.699] | [0.468, 0.703] | 0.760 |

Paired difference, hier tuned - emg_cnn (val-best branch): +0.082  rec [0.022, 0.148]  subj [0.024, 0.149]

Predicted-class counts on test (branches):

| branch | Left | Right | Rest |
|---|---|---|---|
| true | 501 | 500 | 1000 |
| eeg_cnn | 218 | 0 | 1783 |
| eeg_feat | 361 | 327 | 1313 |
| emg_cnn | 119 | 537 | 1345 |
| emg_feat | 265 | 253 | 1483 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.792 |
| eeg_feat | 0.856 |
| emg_cnn | 0.753 |
| emg_feat | 0.788 |

## multigrasp_MI

Test: 4556 trials, 14 recordings, 14 subjects. Classes: Cylindrical, Spherical, Lumbrical, Rest.

Test class distribution: Cylindrical 751 (16.5%), Spherical 700 (15.4%), Lumbrical 700 (15.4%), Rest 2405 (52.8%). Majority-class baseline accuracy: 0.528 (Rest); balanced accuracy of that baseline: 0.250.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.321 | [0.274, 0.384] | [0.275, 0.382] | 0.534 |
| eeg_feat | 0.336 | [0.309, 0.369] | [0.308, 0.368] | 0.358 |
| emg_cnn | 0.251 | [0.235, 0.270] | [0.235, 0.269] | 0.328 |
| emg_feat | 0.251 | [0.249, 0.253] | [0.249, 0.253] | 0.335 |
| flat CNNs (equal) | 0.377 | [0.315, 0.459] | [0.314, 0.459] | 0.525 |
| flat all (equal) | 0.293 | [0.267, 0.338] | [0.266, 0.338] | 0.470 |
| hier uniform | 0.294 | [0.266, 0.343] | [0.266, 0.342] | 0.481 |
| hier tuned | 0.438 | [0.376, 0.515] | [0.375, 0.517] | 0.533 |

Paired difference, hier tuned - eeg_feat (val-best branch): +0.102  rec [0.058, 0.152]  subj [0.059, 0.155]

Predicted-class counts on test (branches):

| branch | Cylindrical | Spherical | Lumbrical | Rest |
|---|---|---|---|---|
| true | 751 | 700 | 700 | 2405 |
| eeg_cnn | 104 | 0 | 124 | 4328 |
| eeg_feat | 326 | 271 | 532 | 3427 |
| emg_cnn | 22 | 170 | 2468 | 1896 |
| emg_feat | 5 | 14 | 1 | 4536 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.798 |
| eeg_feat | 0.788 |
| emg_cnn | 0.514 |
| emg_feat | 0.543 |

## multigrasp_realMove

Test: 3600 trials, 12 recordings, 12 subjects. Classes: Cylindrical, Spherical, Lumbrical, Rest.

Test class distribution: Cylindrical 600 (16.7%), Spherical 600 (16.7%), Lumbrical 600 (16.7%), Rest 1800 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.250.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.389 | [0.341, 0.447] | [0.341, 0.452] | 0.662 |
| eeg_feat | 0.442 | [0.403, 0.479] | [0.401, 0.482] | 0.465 |
| emg_cnn | 0.689 | [0.620, 0.756] | [0.623, 0.755] | 0.703 |
| emg_feat | 0.686 | [0.610, 0.754] | [0.615, 0.754] | 0.666 |
| flat CNNs (equal) | 0.670 | [0.611, 0.724] | [0.611, 0.723] | 0.757 |
| flat all (equal) | 0.714 | [0.645, 0.780] | [0.646, 0.780] | 0.773 |
| hier uniform | 0.712 | [0.642, 0.777] | [0.643, 0.779] | 0.787 |
| hier tuned | 0.763 | [0.692, 0.823] | [0.696, 0.823] | 0.768 |

Paired difference, hier tuned - emg_feat (val-best branch): +0.077  rec [0.042, 0.118]  subj [0.042, 0.116]

Predicted-class counts on test (branches):

| branch | Cylindrical | Spherical | Lumbrical | Rest |
|---|---|---|---|---|
| true | 600 | 600 | 600 | 1800 |
| eeg_cnn | 156 | 0 | 256 | 3188 |
| eeg_feat | 309 | 322 | 624 | 2345 |
| emg_cnn | 481 | 558 | 658 | 1903 |
| emg_feat | 499 | 498 | 654 | 1949 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.812 |
| eeg_feat | 0.877 |
| emg_cnn | 0.927 |
| emg_feat | 0.966 |

## reaching_MI

Test: 1800 trials, 6 recordings, 6 subjects. Classes: Forward, Backward, Left, Right, Up, Down.

Test class distribution: Forward 300 (16.7%), Backward 300 (16.7%), Left 300 (16.7%), Right 300 (16.7%), Up 300 (16.7%), Down 300 (16.7%). Majority-class baseline accuracy: 0.167 (Forward); balanced accuracy of that baseline: 0.167.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.196 | [0.173, 0.223] | [0.173, 0.223] | 0.196 |
| eeg_feat | 0.184 | [0.169, 0.204] | [0.169, 0.205] | 0.184 |
| emg_cnn | 0.182 | [0.171, 0.194] | [0.171, 0.194] | 0.182 |
| emg_feat | 0.174 | [0.154, 0.197] | [0.153, 0.197] | 0.174 |
| flat CNNs (equal) | 0.200 | [0.189, 0.210] | [0.189, 0.210] | 0.200 |
| flat all (equal) | 0.196 | [0.165, 0.229] | [0.164, 0.231] | 0.196 |
| hier uniform | 0.196 | [0.165, 0.229] | [0.164, 0.231] | 0.196 |
| hier tuned | 0.196 | [0.173, 0.223] | [0.173, 0.223] | 0.196 |

Paired difference, hier tuned - eeg_cnn (val-best branch): +0.000  rec [0.000, 0.000]  subj [0.000, 0.000]

Predicted-class counts on test (branches):

| branch | Forward | Backward | Left | Right | Up | Down |
|---|---|---|---|---|---|---|
| true | 300 | 300 | 300 | 300 | 300 | 300 |
| eeg_cnn | 73 | 108 | 629 | 493 | 281 | 216 |
| eeg_feat | 259 | 300 | 360 | 311 | 323 | 247 |
| emg_cnn | 3 | 635 | 6 | 320 | 836 | 0 |
| emg_feat | 174 | 265 | 367 | 174 | 403 | 417 |

No Rest class: P(Rest) AUC not applicable.

## reaching_realMove

Test: 6600 trials, 11 recordings, 11 subjects. Classes: Forward, Backward, Left, Right, Up, Down, Rest.

Test class distribution: Forward 550 (8.3%), Backward 550 (8.3%), Left 550 (8.3%), Right 550 (8.3%), Up 550 (8.3%), Down 550 (8.3%), Rest 3300 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.143.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.143 | [0.143, 0.143] | [0.143, 0.143] | 0.178 |
| eeg_feat | 0.201 | [0.183, 0.218] | [0.185, 0.219] | 0.228 |
| emg_cnn | 0.535 | [0.480, 0.590] | [0.483, 0.591] | 0.495 |
| emg_feat | 0.415 | [0.367, 0.463] | [0.364, 0.462] | 0.459 |
| flat CNNs (equal) | 0.473 | [0.411, 0.535] | [0.410, 0.536] | 0.495 |
| flat all (equal) | 0.406 | [0.346, 0.465] | [0.346, 0.467] | 0.529 |
| hier uniform | 0.375 | [0.321, 0.426] | [0.320, 0.429] | 0.532 |
| hier tuned | 0.556 | [0.501, 0.610] | [0.503, 0.610] | 0.526 |

Paired difference, hier tuned - emg_cnn (val-best branch): +0.021  rec [-0.004, 0.046]  subj [-0.004, 0.044]

Predicted-class counts on test (branches):

| branch | Forward | Backward | Left | Right | Up | Down | Rest |
|---|---|---|---|---|---|---|---|
| true | 550 | 550 | 550 | 550 | 550 | 550 | 3300 |
| eeg_cnn | 0 | 0 | 0 | 0 | 0 | 0 | 6600 |
| eeg_feat | 249 | 147 | 253 | 158 | 236 | 189 | 5368 |
| emg_cnn | 433 | 890 | 895 | 376 | 266 | 842 | 2898 |
| emg_feat | 348 | 661 | 607 | 245 | 416 | 147 | 4176 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.730 |
| eeg_feat | 0.804 |
| emg_cnn | 0.977 |
| emg_feat | 0.907 |
