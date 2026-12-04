# XAI outputs (2026-11-21)

Read-only on data, splits, preds, models and frozen results. Only files under `outputs/xai/` were written.
All explanations use **VALIDATION** recordings of the shared split key (`splits/<task>_<paradigm>.csv`); no test rows were read (EOG script drops test rows from the key before loading anything).

## Load checks (all passed)

| Model | Checkpoint | MD5 | Framework | Check |
|---|---|---|---|---|
| EEG CNN (LMDA-Net), multigrasp MI | `models/eeg_multigrasp_MI_best.pt` | `30ffa555adef51706c9b4aea5fdf65d2` | torch 2.8.0 (CPU), `code/venv` | VAL probs vs `outputs/preds/eeg_multigrasp_MI_val.npz`: max \|diff\| 2.4e-07 |
| EMG CNN (LMDA-Net, tag `final`), multigrasp realMove | `models/emg_multigrasp_realMove_final_best.weights.h5` | `bbad89548c554e55df70ddea169a253c` | TF 2.18.0, `~/Downloads/emg_pipeline/venv` | VAL probs vs `outputs/preds/emg_multigrasp_realMove_final_val.npz`: max \|diff\| 0.0 |
| eog_feat (StandardScaler + LogReg), twist MI | `models/eog_twist_MI.pkl` (band 0.5-20 Hz, C=0.1) | `45de6bbd3948d150fb6ae82fbde25cf5` | sklearn 1.6.1 | VAL probs vs `outputs/preds/eogfeat_twist_MI_val.npz`: max \|diff\| 3.0e-08 |
| eog_feat, multigrasp MI | `models/eog_multigrasp_MI.pkl` (band 0.1-30 Hz, C=0.01) | `5c9effcaf61f0449f69205fd46aea4e4` | sklearn 1.6.1 | VAL probs vs `outputs/preds/eogfeat_multigrasp_MI_val.npz`: max \|diff\| 3.0e-08 |

No checkpoint was missing.

## Recordings

- multigrasp MI VAL (EEG and EOG), 14 recordings, 4500 trials (Cylindrical 750, Spherical 700, Lumbrical 700, Rest 2350): session1_sub{3,4,6,14,19}, session2_sub{7,10,11,12,15,17,24}, session3_sub{1,25}.
- multigrasp realMove VAL (EMG), 12 recordings, 3750 trials (Cylindrical 600, Spherical 600, Lumbrical 600, Rest 1950): session1_sub{10,14,18,19,20,21}, session2_sub{3,12,16,24}, session3_sub{9,22}.
- twist MI VAL (EOG), 14 recordings, 3000 trials; full list in `eog_feat_shap/meta.json`. SHAP background = all TRAIN rows (twist MI 4700, multigrasp MI 7600).
- EEG input: `data/processed/EEG_<rec>.npz`. EMG input: `~/Downloads/emg_pipeline/data/EMG_ConvertedData`, preprocessed with the `run_final.sh` recipe (`--norm recording --bp-high 450`, block-average /8). EOG input: `outputs/eog_cache/` (all 75 needed recordings were cached; nothing recomputed, cache not written).

## 1. Grad-CAM (EEG, EMG)

Target = logit of the trial's true class; maps averaged over VAL trials of each true class (all trials; EEG also has a correct-only average).

**EEG** (`eeg_cnn_multigrasp_MI/`)
- Grad-CAM layer: `backbone.depth_attention` output (B, 24, 60, 863), the last layer with a channel x time map. The next layer (depthwise spatial conv, kernel 60x1) collapses channels, so Grad-CAM there would be time-only. Time axis: output t covers input samples t..t+74 at 312.5 Hz, plotted at the window centre.
- `eeg_gradcam_multigrasp_MI_val.npz`: `gradcam_mean`/`gradcam_std` (4, 60, 863), `gradcam_mean_correct_only`, `input_grad_saliency_mean` (4, 60, 937; \|d logit / d x\|), `depth_attention_mean` (4, 863), counts, channel names, time axes.
- PNGs: `eeg_gradcam_multigrasp_MI_val_all_classes.png`, `eeg_gradcam_..._<class>.png`, `eeg_inputgrad_..._<class>.png`, `eeg_depth_attention_per_class.png`.
- Topomap: `eeg_topomaps_multigrasp_MI_val.png` (time-mean Grad-CAM per class + mean \|channel weight\|), MNE 1.8.0 `standard_1005`; all 60 `nfo.clab` labels matched, identical across the 14 VAL recordings.
- Channel attention: in this LMDA-Net the channel projection is a static parameter (9 x 60), not input-dependent, so **there are no per-class channel-attention weights**; dumped once in `eeg_channel_attention_weights.{npz,csv}`. The input-dependent attention in this model is the depth (temporal softmax) attention, dumped per class.
- `eeg_gradcam_channel_mean_per_class.csv`: time-mean Grad-CAM per channel and class. Top 3: Cylindrical FT7, P2, FT8; Spherical FT7, F2, Fz; Lumbrical F2, T8, Fz; Rest F5, AFz, AF3.
- VAL accuracy 0.573; correct per class: Cylindrical 108/750, Spherical 0/700, Lumbrical 134/700, Rest 2337/2350. The Spherical correct-only map is therefore empty (zeros).

**EMG** (`emg_cnn_multigrasp_realMove/`)
- Grad-CAM layer: `gelu_3` (B, 1, 7, 234, 8); logit = classifier input @ W + b (pre-softmax). Time index j covers downsampled samples 4j..4j+3.
- `emg_gradcam_multigrasp_realMove_val.npz`: `gradcam_mean`/`gradcam_std` (4, 7, 234), `input_grad_saliency_mean` (4, 7, 937), counts, channels (EMG_1..EMG_6, EMG_ref), time axes. PNGs as for EEG.
- Channel attention is input-dependent (sigmoid per trial); recomputed from `basis`/`combine` and checked against the layer output (max \|diff\| 1.2e-07). `emg_channel_attention_per_class.npz` (mean, sd, per-trial, raw basis/combine), `.csv`, `.png`. All class means lie in 0.4997-0.5008.
- `emg_gradcam_channel_mean_per_class.csv`: largest time-mean Grad-CAM channel per class: Cylindrical EMG_6 (0.0021), Spherical EMG_6 (0.0033), Lumbrical EMG_1 (0.0041), Rest EMG_4 (0.0035).
- The first and last ~2 time bins of the EMG Grad-CAM maps show values that differ from neighbouring bins ('same' padding edges); not trimmed.
- VAL accuracy 0.715; correct per class: Cylindrical 239/600, Spherical 323/600, Lumbrical 464/600, Rest 1654/1950.

## 2. SHAP, eog_feat (`eog_feat_shap/`)

`shap.LinearExplainer` (shap 0.46.0) on the LogisticRegression step in the pipeline's standardized space, masker `Independent(TRAIN rows, max_samples=all)`. Output space: per-class logit. Checks: SHAP vs closed form coef x (z - mean_train) max \|diff\| 0.0; additivity error ≤ 4.1e-15.

Grouping note: each model uses one band (selected on VAL at training time), so the band level has one value per model (twist MI 0.5-20 Hz, multigrasp MI 0.1-30 Hz). Groups are 6 channels x 6 statistics = 36 features.

Files per task (`twist_MI`, `multigrasp_MI`): `eog_shap_<tp>_val.npz` (per-trial SHAP values (n, 36, K), expected values, standardized features, labels, probs, ids), `_per_feature.csv` (mean \|SHAP\| over all class outputs, per output class, and per true class), `_per_channel_sum.csv`, `_per_statistic_sum.csv`, `_heatmap.png` (statistic x channel), `_top15.png`.

Top 5 by mean \|SHAP\| (all class outputs):
- twist MI: hEOG_L_std 0.305, vEOG_U_neg_area 0.288, vEOG_U_pos_area 0.271, hEOG_std 0.258, vEOG_ptp 0.225.
- multigrasp MI: hEOG_std 0.187, hEOG_L_pos_area 0.140, hEOG_L_std 0.140, hEOG_L_neg_area 0.123, hEOG_ptp 0.123.

Per-channel sums (all outputs): twist MI hEOG_L 0.753, hEOG_R 0.514, vEOG_U 0.795, vEOG_D 0.416, hEOG 0.598, vEOG 0.538; multigrasp MI hEOG_L 0.611, hEOG_R 0.368, vEOG_U 0.262, vEOG_D 0.240, hEOG 0.519, vEOG 0.171.

## 3. LIME cross-check, eog_feat (`eog_feat_lime/`)

lime 0.2.0.1, `LimeTabularExplainer` (standardized space, TRAIN rows as training data, `discretize_continuous=False`, 5000 samples, `random_state=42`), explaining the predicted-class probability. 3 VAL trials per task (run for both twist MI and multigrasp MI), one per randomly drawn true class (numpy rng seed 42). Compared with SHAP of the same trial and class. Note: LIME explains probability, SHAP the logit.

| task | VAL row | recording / trial | true → pred | Spearman (signed) | Spearman (\|.\|) | top-5 overlap | sign agreement on SHAP top-5 | LIME R² |
|---|---|---|---|---|---|---|---|---|
| twist MI | 1185 | session2_sub12 / 185 | Rest → Rest | 0.55 | 0.69 | 4 | 0.8 | 0.91 |
| twist MI | 2610 | session3_sub25 / 10 | Left → Left | -0.39 | 0.57 | 3 | 0.2 | 0.88 |
| twist MI | 346 | session1_sub18 / 46 | Right → Rest | -0.58 | 0.70 | 2 | 0.2 | 0.91 |
| multigrasp MI | 3835 | session2_sub7 / 235 | Rest → Rest | 0.20 | 0.77 | 3 | 0.8 | 0.88 |
| multigrasp MI | 442 | session1_sub14 / 442 | Cylindrical → Lumbrical | 0.40 | 0.82 | 4 | 0.8 | 0.89 |
| multigrasp MI | 3212 | session2_sub17 / 212 | Lumbrical → Cylindrical | -0.07 | 0.74 | 3 | 0.6 | 0.89 |

Files: `eog_lime_vs_shap_<tp>.csv` (above + top-5 lists), `eog_lime_<tp>_weights.csv` (all 36 weights with SHAP values), `eog_lime_vs_shap_<tp>_valrow<i>.png`.

## Scripts and environment

- `scripts/xai_eeg_gradcam.py` (`code/venv/bin/python`), `scripts/xai_emg_gradcam.py` (`~/Downloads/emg_pipeline/venv/bin/python`; log `emg_run.log`), `scripts/xai_eog_shap_lime.py` (`code/venv/bin/python` + `PYTHONPATH` to shap/lime).
- shap and lime were not installed in either venv. They were installed with `pip --target` into a session scratch directory (shap 0.46.0, lime 0.2.0.1, slicer 0.0.8, numba 0.60.0, llvmlite 0.43.0, cloudpickle, tqdm); the project venvs were not modified. That directory is temporary; reinstall the same versions with `pip install --target <dir>` to re-run.
- Per-model metadata: `eeg_cnn_multigrasp_MI/meta.json`, `emg_cnn_multigrasp_realMove/meta.json`, `eog_feat_shap/meta.json`.

## Skipped / deviations

- Nothing failed.
- EEG per-class channel-attention weights: not available by construction (static parameter); dumped once instead (see §1).
- SHAP "band" grouping level: one band per model (see §2).
- LIME run on both EOG tasks (3 trials each) rather than one.
