"""fusion-service: replays held-out test windows of the EEG_Capstone 5-branch
fusion (6-electrode EMG) over Socket.IO on port 5002.

Client -> server
  set_fusion_model {task, paradigm, recording?}   (re)start replay for this client
  analyze_fusion                                   score the current window
  stop_replay                                      stop this client's replay
Server -> client (only to the requesting client)
  status            on connect
  model_switched    {active_model, labels, recordings, n_windows, weights}
  live_fusion_data  one per replayed window (never saved to history)
  prediction_result only in reply to analyze_fusion; stream = "fusion"
  error             {msg}
"""

import sys
import time

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit

import config
from data import TASKS, load_all

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# ---------------------------------------------------------------------------
# Load + self-check (refuse to start if the replay does not reproduce the JSON)
# ---------------------------------------------------------------------------
print(f"[fusion] EEG_Capstone: {config.EEG_CAPSTONE_DIR}")
print(f"[fusion] preds:   {config.PREDS_DIR}")
print(f"[fusion] weights: {config.WEIGHTS_JSON}")
DATA = load_all()
SELF_CHECK = [DATA[tp].self_check() for tp in TASKS]
print("[fusion] self-check: 5-branch TEST balanced accuracy, replay vs JSON")
print(f"  {'task':<20} {'windows':>7} {'json n':>7} {'replay':>10} {'json':>10} {'|diff|':>9}  ok")
for r in SELF_CHECK:
    print(f"  {r['task']:<20} {r['n_windows']:>7} {r['n_trials_json']:>7} "
          f"{r['balanced_accuracy']:>10.6f} {r['target']:>10.6f} {r['abs_diff']:>9.1e}  "
          f"{'PASS' if r['ok'] else 'FAIL'}")
    for rec in DATA[r["task"]].excluded:
        print(f"    excluded (no EOG preds): {rec}")
if not all(r["ok"] for r in SELF_CHECK):
    sys.exit("[fusion] self-check FAILED; not starting.")

# ---------------------------------------------------------------------------
# Per-client replay state: sid -> {tp, pos, current, gen}
# ---------------------------------------------------------------------------
STATE = {}


def replay_loop(sid, gen):
    while True:
        st = STATE.get(sid)
        if st is None or st["gen"] != gen:
            return
        td = DATA[st["tp"]]
        i = st["pos"]
        socketio.sleep(td.delay_before(i))
        st = STATE.get(sid)
        if st is None or st["gen"] != gen:
            return
        st["current"] = i
        st["pos"] = (i + 1) % len(td.key)  # loop after the last window
        socketio.emit("live_fusion_data", td.window(i), to=sid)


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    return jsonify(ok=True, self_check=SELF_CHECK)


@app.route("/fusion/tasks")
def tasks():
    return jsonify({tp: {"classes": td.classes,
                         "n_windows": int(len(td.key)),
                         "recordings": [{"name": r, "n_windows": b - a} for r, a, b in td.recordings],
                         "excluded_recordings": td.excluded,
                         "weights": td.weights}
                    for tp, td in DATA.items()})


# ---------------------------------------------------------------------------
# Socket.IO
# ---------------------------------------------------------------------------
@socketio.on("connect")
def on_connect():
    print(f"[socket] connected {request.sid}")
    emit("status", {"data": "Connected to BioMove fusion replay (5-branch, 6-electrode EMG)",
                    "tasks": TASKS})


@socketio.on("disconnect")
def on_disconnect():
    STATE.pop(request.sid, None)
    print(f"[socket] disconnected {request.sid}")


@socketio.on("set_fusion_model")
def on_set_fusion_model(data):
    data = data or {}
    tp = f"{data.get('task', '')}_{data.get('paradigm', '')}"
    if tp not in DATA:
        emit("error", {"msg": f"Unknown task/paradigm '{tp}'. Available: {TASKS}"})
        return
    td = DATA[tp]
    start = 0
    if data.get("recording"):
        match = [a for r, a, _ in td.recordings if r == data["recording"]]
        if not match:
            emit("error", {"msg": f"Recording '{data['recording']}' not in {tp} test split."})
            return
        start = match[0]

    sid = request.sid
    gen = STATE.get(sid, {}).get("gen", 0) + 1
    STATE[sid] = {"tp": tp, "pos": start, "current": None, "gen": gen}
    socketio.start_background_task(replay_loop, sid, gen)
    emit("model_switched", {"active_model": f"fusion5_noref:{tp}", "labels": td.classes,
                            "recordings": [r for r, _, _ in td.recordings],
                            "n_windows": int(len(td.key)), "weights": td.weights})
    print(f"[fusion] {sid} replaying {tp} from window {start}")


@socketio.on("stop_replay")
def on_stop_replay():
    st = STATE.get(request.sid)
    if st:
        st["gen"] += 1  # the loop sees the new generation and exits


@socketio.on("analyze_fusion")
def on_analyze_fusion(data=None):
    st = STATE.get(request.sid)
    if not st or st["current"] is None:
        emit("error", {"msg": "No replayed window yet. Send set_fusion_model and wait for live_fusion_data."})
        return
    td, i = DATA[st["tp"]], st["current"]
    t0 = time.perf_counter()
    probs = td.fuse_one(i)
    latency_ms = round((time.perf_counter() - t0) * 1000, 3)
    assert abs(probs - td.fused[i]).max() < 1e-12

    w = td.window(i)
    emit("prediction_result", {
        "stream": "fusion",
        "model": f"fusion5_noref:{td.tp}",
        "class": w["class"],
        "label": w["label"],
        "confidence": w["confidence"],
        "top_classes": w["top_classes"],
        "latency_ms": latency_ms,  # time to fuse saved branch probs, not model inference
        "branches": w["branches"],
        "weights": td.weights,
        "true_label": w["true_label"],
        "recording": w["recording"],
        "trial_index": w["trial_index"],
        "t_s": w["t_s"],
        "replay": True,
    })


if __name__ == "__main__":
    print(f"[fusion] listening on 0.0.0.0:{config.PORT} (replay speed x{config.REPLAY_SPEED})")
    # Werkzeug dev server: fine for this local demo service, not for production.
    socketio.run(app, host="0.0.0.0", port=config.PORT, allow_unsafe_werkzeug=True)
