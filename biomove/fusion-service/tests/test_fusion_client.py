"""Smoke test for fusion-service: twist/realMove, 3 live windows, then analyze.

How to run (uses its own venv, not the service's venv/):
    # terminal 1: start the service
    cd fusion-service && venv/bin/python app.py
    # terminal 2: one-time client venv, then run
    cd fusion-service
    python3 -m venv tests/venv
    tests/venv/bin/pip install "python-socketio[client]" websocket-client
    tests/venv/bin/python tests/test_fusion_client.py

Expects the service on http://localhost:5002 (override with FUSION_URL).
Prints the status/model_switched events, 3 live_fusion_data windows and
the prediction_result for the current window.
"""
import json
import os
import threading

import socketio

URL = os.environ.get("FUSION_URL", "http://localhost:5002")
sio = socketio.Client()
live, got3, got_pred = [], threading.Event(), threading.Event()
result = {}


def short(d):
    return {k: d[k] for k in ("recording", "trial_index", "t_s", "true_label", "label", "confidence")} | {
        "branches": {b: [round(x, 3) for x in p] for b, p in d["branches"].items()}}


@sio.on("status")
def on_status(d):
    print("status:", d)


@sio.on("model_switched")
def on_switched(d):
    print("model_switched:", {k: d[k] for k in ("active_model", "labels", "n_windows")},
          "| recordings:", len(d["recordings"]))


@sio.on("live_fusion_data")
def on_live(d):
    if len(live) < 3:
        live.append(d)
        print(f"live_fusion_data #{len(live)}:", json.dumps(short(d)))
        if len(live) == 3:
            got3.set()


@sio.on("prediction_result")
def on_pred(d):
    result.update(d)
    got_pred.set()


@sio.on("error")
def on_error(d):
    print("error:", d)


sio.connect(URL, transports=["websocket"])
sio.emit("set_fusion_model", {"task": "twist", "paradigm": "realMove"})
assert got3.wait(30), "no 3 live windows within 30 s"
sio.emit("analyze_fusion")
assert got_pred.wait(10), "no prediction_result within 10 s"
print("prediction_result:", json.dumps(result, indent=2))
sio.disconnect()
