# fusion-service

Replays held-out **test-session** windows from the EEG_Capstone 5-branch fusion
(EEG-CNN, EEG-feat, EMG-CNN, EMG-feat, EOG-feat; **6-electrode EMG**, tag
`noref`) over Socket.IO on port **5002**.

This is a **replay of saved predictions**, not live inference. For each window
it takes the frozen per-branch test probabilities, applies the hierarchical
fusion (`fusion.py::hierarchical`, copied verbatim from
`EEG_Capstone/outputs/fusion_final_eog.py`) with the 5-branch weights from
`outputs/emg_noref/fusion_final_eog_test_noref.json`, and sends the result.

## Setup

```bash
cd fusion-service
python3 -m venv venv            # Python 3.9, same as the training venvs
venv/bin/pip install -r requirements.txt
venv/bin/python app.py
```

| Env var | Default | Meaning |
|---|---|---|
| `EEG_CAPSTONE_DIR` | `<repo>/eeg_capstone` | capstone project root |
| `FUSION_PORT` | `5002` | port |
| `REPLAY_SPEED` | `1.0` | divide replay delays by this |
| `MAX_GAP_S` | `5.0` | cap on the real inter-trial gap |
| `FIRST_WINDOW_DELAY_S` | `1.0` | delay before a recording's first window |

Inputs read (nothing is written to EEG_Capstone):

- `outputs/emg_noref/fusion_sandbox/fusion/preds/{eeg,eegfeat,emg_*_final,emgfeat,eogfeat}_<tp>.npz`
  (copies of the frozen files: EEG and EOG from `outputs/preds/`, EMG from the noref runs)
- `outputs/emg_noref/fusion_final_eog_test_noref.json` (weights, classes, targets)
- `splits/<tp>.csv` (test rows: recording, trial_index, mrk_pos, label)

## Startup self-check

At startup the service fuses every test window and recomputes the 5-branch
balanced accuracy per task. It refuses to start unless the window count and
the balanced accuracy match the JSON (to 1e-9). `session1_sub3_reaching_MI`
has no EOG predictions (damaged file) and is dropped, as in the original test
script, so reaching_MI replays 1500 windows.

## Socket.IO contract

| Direction | Event | Payload |
|---|---|---|
| client → server | `set_fusion_model` | `{task, paradigm, recording?}` (re)starts this client's replay |
| client → server | `analyze_fusion` | none; scores the current window |
| client → server | `stop_replay` | none |
| server → client | `status` | on connect |
| server → client | `model_switched` | `{active_model, labels, recordings, n_windows, weights}` |
| server → client | `live_fusion_data` | one per replayed window: `recording, trial_index, t_s, true_label, label, confidence, top_classes, branches, ...` |
| server → client | `prediction_result` | only in reply to `analyze_fusion` |
| server → client | `error` | `{msg}` |

`task` ∈ twist, multigrasp, reaching; `paradigm` ∈ MI, realMove. Windows play
in recording order, then trial time (`mrk_pos`), with the real gap between
trials (capped) and loop after the last window. Events go only to the client
that started the replay.

`prediction_result` keeps the fields the app already uses (`stream: "fusion"`,
`label`, `class`, `confidence`, `top_classes[{class_idx,label,prob}]`,
`latency_ms`, `model`) and adds `branches` (per-branch probabilities),
`weights`, `true_label`, `recording`, `trial_index`, `t_s`, `replay: true`.
`latency_ms` is the time to fuse the saved branch probabilities, not model
inference time.

HTTP: `GET /health` (self-check results), `GET /fusion/tasks` (recordings,
window counts, classes, weights).
