# Final fusion: extra analysis (frozen weights, no re-tuning)

CIs: 95% bootstrap, B=2000, seed 42. 'rec' resamples test recordings, 'subj' resamples test subjects (cluster bootstrap).


## twist_MI

Test: 2600 trials, 13 recordings, 13 subjects. Classes: Left, Right, Rest.

Test class distribution: Left 650 (25.0%), Right 650 (25.0%), Rest 1300 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.333.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.435 | [0.384, 0.485] | [0.386, 0.488] | 0.501 |
| eeg_feat | 0.441 | [0.403, 0.481] | [0.401, 0.482] | 0.519 |
| emg_cnn | 0.334 | [0.323, 0.342] | [0.323, 0.343] | 0.495 |
| emg_feat | 0.334 | [0.330, 0.338] | [0.329, 0.338] | 0.512 |
| flat CNNs (equal) | 0.427 | [0.371, 0.486] | [0.374, 0.492] | 0.500 |
| flat all (equal) | 0.424 | [0.384, 0.467] | [0.383, 0.469] | 0.531 |
| hier uniform | 0.424 | [0.384, 0.466] | [0.383, 0.470] | 0.537 |
| hier tuned | 0.484 | [0.428, 0.541] | [0.429, 0.545] | 0.511 |

Paired difference, hier tuned - eeg_feat (val-best branch): +0.044  rec [0.012, 0.075]  subj [0.012, 0.080]

Predicted-class counts on test (branches):

| branch | Left | Right | Rest |
|---|---|---|---|
| true | 650 | 650 | 1300 |
| eeg_cnn | 713 | 0 | 1887 |
| eeg_feat | 333 | 397 | 1870 |
| emg_cnn | 2192 | 331 | 77 |
| emg_feat | 27 | 16 | 2557 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.742 |
| eeg_feat | 0.765 |
| emg_cnn | 0.512 |
| emg_feat | 0.531 |

## twist_realMove

Test: 2001 trials, 10 recordings, 10 subjects. Classes: Left, Right, Rest.

Test class distribution: Left 501 (25.0%), Right 500 (25.0%), Rest 1000 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.333.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.386 | [0.352, 0.433] | [0.353, 0.432] | 0.507 |
| eeg_feat | 0.496 | [0.469, 0.524] | [0.468, 0.523] | 0.495 |
| emg_cnn | 0.479 | [0.415, 0.545] | [0.420, 0.546] | 0.622 |
| emg_feat | 0.512 | [0.447, 0.566] | [0.451, 0.567] | 0.742 |
| flat CNNs (equal) | 0.517 | [0.420, 0.614] | [0.427, 0.613] | 0.641 |
| flat all (equal) | 0.539 | [0.451, 0.624] | [0.455, 0.624] | 0.681 |
| hier uniform | 0.543 | [0.457, 0.625] | [0.462, 0.625] | 0.693 |
| hier tuned | 0.582 | [0.478, 0.683] | [0.485, 0.682] | 0.733 |

Paired difference, hier tuned - emg_cnn (val-best branch): +0.103  rec [0.053, 0.155]  subj [0.053, 0.155]

Predicted-class counts on test (branches):

| branch | Left | Right | Rest |
|---|---|---|---|
| true | 501 | 500 | 1000 |
| eeg_cnn | 218 | 0 | 1783 |
| eeg_feat | 361 | 327 | 1313 |
| emg_cnn | 206 | 740 | 1055 |
| emg_feat | 276 | 188 | 1537 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.792 |
| eeg_feat | 0.856 |
| emg_cnn | 0.709 |
| emg_feat | 0.774 |

## multigrasp_MI

Test: 4556 trials, 14 recordings, 14 subjects. Classes: Cylindrical, Spherical, Lumbrical, Rest.

Test class distribution: Cylindrical 751 (16.5%), Spherical 700 (15.4%), Lumbrical 700 (15.4%), Rest 2405 (52.8%). Majority-class baseline accuracy: 0.528 (Rest); balanced accuracy of that baseline: 0.250.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.321 | [0.274, 0.384] | [0.275, 0.382] | 0.534 |
| eeg_feat | 0.336 | [0.309, 0.369] | [0.308, 0.368] | 0.358 |
| emg_cnn | 0.259 | [0.245, 0.276] | [0.244, 0.276] | 0.331 |
| emg_feat | 0.251 | [0.249, 0.254] | [0.250, 0.254] | 0.343 |
| flat CNNs (equal) | 0.337 | [0.290, 0.400] | [0.287, 0.402] | 0.552 |
| flat all (equal) | 0.278 | [0.260, 0.303] | [0.259, 0.302] | 0.482 |
| hier uniform | 0.276 | [0.259, 0.299] | [0.258, 0.299] | 0.482 |
| hier tuned | 0.360 | [0.324, 0.406] | [0.323, 0.408] | 0.529 |

Paired difference, hier tuned - eeg_feat (val-best branch): +0.024  rec [0.003, 0.047]  subj [0.004, 0.047]

Predicted-class counts on test (branches):

| branch | Cylindrical | Spherical | Lumbrical | Rest |
|---|---|---|---|---|
| true | 751 | 700 | 700 | 2405 |
| eeg_cnn | 104 | 0 | 124 | 4328 |
| eeg_feat | 326 | 271 | 532 | 3427 |
| emg_cnn | 847 | 4 | 710 | 2995 |
| emg_feat | 4 | 13 | 1 | 4538 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.798 |
| eeg_feat | 0.788 |
| emg_cnn | 0.540 |
| emg_feat | 0.544 |

## multigrasp_realMove

Test: 3600 trials, 12 recordings, 12 subjects. Classes: Cylindrical, Spherical, Lumbrical, Rest.

Test class distribution: Cylindrical 600 (16.7%), Spherical 600 (16.7%), Lumbrical 600 (16.7%), Rest 1800 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.250.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.389 | [0.341, 0.447] | [0.341, 0.452] | 0.662 |
| eeg_feat | 0.442 | [0.403, 0.479] | [0.401, 0.482] | 0.465 |
| emg_cnn | 0.739 | [0.673, 0.792] | [0.679, 0.792] | 0.736 |
| emg_feat | 0.672 | [0.592, 0.739] | [0.601, 0.741] | 0.653 |
| flat CNNs (equal) | 0.769 | [0.699, 0.824] | [0.707, 0.824] | 0.783 |
| flat all (equal) | 0.746 | [0.679, 0.805] | [0.684, 0.806] | 0.781 |
| hier uniform | 0.742 | [0.675, 0.804] | [0.677, 0.803] | 0.789 |
| hier tuned | 0.784 | [0.711, 0.844] | [0.718, 0.841] | 0.777 |

Paired difference, hier tuned - emg_cnn (val-best branch): +0.045  rec [0.007, 0.084]  subj [0.008, 0.086]

Predicted-class counts on test (branches):

| branch | Cylindrical | Spherical | Lumbrical | Rest |
|---|---|---|---|---|
| true | 600 | 600 | 600 | 1800 |
| eeg_cnn | 156 | 0 | 256 | 3188 |
| eeg_feat | 309 | 322 | 624 | 2345 |
| emg_cnn | 586 | 646 | 719 | 1649 |
| emg_feat | 492 | 475 | 666 | 1967 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.812 |
| eeg_feat | 0.877 |
| emg_cnn | 0.961 |
| emg_feat | 0.964 |

## reaching_MI

Test: 1800 trials, 6 recordings, 6 subjects. Classes: Forward, Backward, Left, Right, Up, Down.

Test class distribution: Forward 300 (16.7%), Backward 300 (16.7%), Left 300 (16.7%), Right 300 (16.7%), Up 300 (16.7%), Down 300 (16.7%). Majority-class baseline accuracy: 0.167 (Forward); balanced accuracy of that baseline: 0.167.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.196 | [0.173, 0.223] | [0.173, 0.223] | 0.196 |
| eeg_feat | 0.184 | [0.169, 0.204] | [0.169, 0.205] | 0.184 |
| emg_cnn | 0.174 | [0.159, 0.189] | [0.158, 0.189] | 0.174 |
| emg_feat | 0.188 | [0.175, 0.205] | [0.175, 0.204] | 0.188 |
| flat CNNs (equal) | 0.207 | [0.189, 0.228] | [0.189, 0.228] | 0.207 |
| flat all (equal) | 0.199 | [0.173, 0.229] | [0.173, 0.229] | 0.199 |
| hier uniform | 0.199 | [0.173, 0.229] | [0.173, 0.229] | 0.199 |
| hier tuned | 0.200 | [0.177, 0.229] | [0.177, 0.229] | 0.200 |

Paired difference, hier tuned - eeg_cnn (val-best branch): +0.004  rec [-0.001, 0.009]  subj [-0.001, 0.010]

Predicted-class counts on test (branches):

| branch | Forward | Backward | Left | Right | Up | Down |
|---|---|---|---|---|---|---|
| true | 300 | 300 | 300 | 300 | 300 | 300 |
| eeg_cnn | 73 | 108 | 629 | 493 | 281 | 216 |
| eeg_feat | 259 | 300 | 360 | 311 | 323 | 247 |
| emg_cnn | 416 | 0 | 0 | 0 | 41 | 1343 |
| emg_feat | 149 | 260 | 276 | 208 | 465 | 442 |

No Rest class: P(Rest) AUC not applicable.

## reaching_realMove

Test: 6600 trials, 11 recordings, 11 subjects. Classes: Forward, Backward, Left, Right, Up, Down, Rest.

Test class distribution: Forward 550 (8.3%), Backward 550 (8.3%), Left 550 (8.3%), Right 550 (8.3%), Up 550 (8.3%), Down 550 (8.3%), Rest 3300 (50.0%). Majority-class baseline accuracy: 0.500 (Rest); balanced accuracy of that baseline: 0.143.

| method | test balAcc | 95% CI rec | 95% CI subj | test within-movement balAcc |
|---|---|---|---|---|
| eeg_cnn | 0.143 | [0.143, 0.143] | [0.143, 0.143] | 0.178 |
| eeg_feat | 0.201 | [0.183, 0.218] | [0.185, 0.219] | 0.228 |
| emg_cnn | 0.528 | [0.474, 0.579] | [0.480, 0.582] | 0.491 |
| emg_feat | 0.415 | [0.368, 0.466] | [0.365, 0.465] | 0.461 |
| flat CNNs (equal) | 0.472 | [0.411, 0.530] | [0.411, 0.529] | 0.491 |
| flat all (equal) | 0.406 | [0.347, 0.468] | [0.346, 0.469] | 0.522 |
| hier uniform | 0.379 | [0.325, 0.432] | [0.325, 0.434] | 0.527 |
| hier tuned | 0.556 | [0.496, 0.616] | [0.500, 0.617] | 0.525 |

Paired difference, hier tuned - emg_cnn (val-best branch): +0.027  rec [0.004, 0.053]  subj [0.004, 0.052]

Predicted-class counts on test (branches):

| branch | Forward | Backward | Left | Right | Up | Down | Rest |
|---|---|---|---|---|---|---|---|
| true | 550 | 550 | 550 | 550 | 550 | 550 | 3300 |
| eeg_cnn | 0 | 0 | 0 | 0 | 0 | 0 | 6600 |
| eeg_feat | 249 | 147 | 253 | 158 | 236 | 189 | 5368 |
| emg_cnn | 378 | 879 | 736 | 212 | 864 | 752 | 2779 |
| emg_feat | 343 | 681 | 639 | 238 | 368 | 144 | 4187 |

Test ROC AUC of P(Rest), Rest vs movement:

| branch | AUC |
|---|---|
| eeg_cnn | 0.730 |
| eeg_feat | 0.804 |
| emg_cnn | 0.973 |
| emg_feat | 0.907 |
