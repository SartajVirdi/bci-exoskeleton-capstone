# EOG branch: pre-registered search grid

Written 2026-10-16, before any EOG training or validation run.

## Tuned (and nothing else)

| parameter | values |
|---|---|
| band-pass (Hz) | 0.5–10, 0.5–20, 0.1–30 |
| LogisticRegression C | 0.01, 0.1, 1, 10 |

12 combinations, evaluated per task/paradigm independently
(twist MI, twist realMove, multigrasp MI, multigrasp realMove, reaching MI,
reaching realMove).

## Selection rule

- Fit on TRAIN rows of `splits/<task>_<paradigm>.csv`, score on VAL rows.
- Pick the combination with the highest VAL balanced accuracy.
- Ties (equal to 1e-10): smaller C first, then band in the order listed above.
- One selected combination per task/paradigm. The selected model is the one
  fit on TRAIN only (no refit on train+val).
- TEST is never used for any choice. Test predictions are scored once, at the
  very end, in a separate command.

## Fixed settings (not tuned)

- Channels: ch1..ch4 scaled by `dat.resolution` to microvolts, order
  `hEOG_L, hEOG_R, vEOG_U, vEOG_D` (asserted from `dat.clab`), plus derived
  `hEOG = L - R`, `vEOG = U - D` -> 6 channels.
- Band-pass: Butterworth order 4, second-order sections, zero-phase
  (`sosfiltfilt`), on the whole continuous recording.
- Normalization: z-score per channel over the whole recording (no labels).
- Windows: 3 s (7500 samples at 2500 Hz) from `mrk.pos`; trials are exactly
  the split-key rows (same rules as EEG/EMG: window in bounds, Rest dropped
  only for reaching MI).
- Features per channel (6 x 6 = 36): mean, std, slope (least squares, per
  second), peak-to-peak, positive area (sum of max(x,0) / fs), negative area
  (sum of min(x,0) / fs).
- Feature scaling: StandardScaler fit on TRAIN only.
- Classifier: LogisticRegression (lbfgs, max_iter=5000,
  class_weight="balanced", random_state=seed), seed 42.

## Addendum A: cue-timing control (written 2026-10-17, before running it)

Purpose: check whether EOG class information is concentrated early in the
3 s window (consistent with a cue-locked eye response) or spread across it.
VAL only; no test rows are read.

- Tasks: all 6. For each, the band and C already selected above are reused
  as they are (no new tuning of any kind).
- Sub-windows of each 3 s trial window: 0-1 s, 1-2 s, 2-3 s
  (samples [pos + k*2500, pos + (k+1)*2500), k = 0, 1, 2).
- Same pipeline as the main branch: same 6 channels, same band-pass and
  whole-recording z-score, the same 36 features computed on the 1 s
  sub-window, StandardScaler + LogisticRegression (same settings, seed 42),
  fit on TRAIN, scored on VAL.
- Reported: VAL balanced accuracy per sub-window next to the full-window
  VAL balanced accuracy (also recomputed by the same script as a check).
- Outputs use the tag `eogsubwin` (outputs/eog_runs/eogsubwin_<tp>.json,
  outputs/preds/eogsubwin_<tp>_<window>_val.npz). The eogfeat files and
  models/eog_*.pkl are not modified.
- Descriptive control only: its result does not change the selected EOG
  model.
