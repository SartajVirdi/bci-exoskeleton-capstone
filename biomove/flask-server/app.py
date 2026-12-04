import os
import json
import time
import pickle

# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
import xgboost as xgb
# pyrefly: ignore [missing-import]
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import tensorflow as tf

# Import LMDA-Net builder (copied from emg_weights_export/)
from lmda_net import build_lmda_net

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# ---------------------------------------------------------------------------
# Load existing EOG models (unchanged)
# ---------------------------------------------------------------------------
xgb_model = None
keras_model = None

xgb_model_path   = os.path.join(MODELS_DIR, "xgb_eog_model.json")
keras_model_path = os.path.join(MODELS_DIR, "lmda_eog_reaching_model.keras")

try:
    xgb_model = xgb.XGBClassifier()
    xgb_model.load_model(xgb_model_path)
    print("[EOG] XGBoost model loaded successfully.")
except Exception as e:
    print(f"[EOG] Error loading XGBoost model: {e}")

try:
    keras_model = tf.keras.models.load_model(keras_model_path)
    print("[EOG] Keras EOG model loaded successfully.")
except Exception as e:
    print(f"[EOG] Error loading Keras EOG model: {e}")

# ---------------------------------------------------------------------------
# EMG model registry
# ---------------------------------------------------------------------------
# Maps task name -> (n_classes, ordered label list)
MODEL_CONFIGS = {
    "multigrasp": (4, ["rest", "lateral", "tip", "tripod"]),
    "twist":      (3, ["rest", "pronation", "supination"]),
    "reaching":   (7, ["rest", "forward", "backward", "left", "right", "up", "down"]),
}

# Valid paradigm/task combinations exposed to clients
VALID_PARADIGMS = ("realMove",)

# Loaded at startup: key = "task_paradigm", value = compiled Keras model
EMG_MODELS: dict = {}

def load_emg_models():
    """
    Pre-load all 6 LMDA-Net models.
    All models share the same architecture (same n_channels/n_samples);
    only n_classes differs between tasks.

    The pkl files store weights as a dict keyed by layer name:
        { "layer_name": [weight_array, ...], ... }
    We load each layer individually via model.get_layer(name).set_weights().
    """
    emg_weights_dir = os.path.join(MODELS_DIR, "emg_weights")

    for task, (n_classes, labels) in MODEL_CONFIGS.items():
        for paradigm in VALID_PARADIGMS:
            key      = f"{task}_{paradigm}"
            pkl_path = os.path.join(emg_weights_dir, f"{key}.pkl")
            try:
                model = build_lmda_net(
                    n_channels=7,
                    n_samples=1250,   # 4 s × 312.5 Hz (after 8× block-avg of 2500 Hz)
                    n_classes=n_classes,
                    name=key,
                )
                with open(pkl_path, "rb") as f:
                    weight_dict = pickle.load(f)  # dict: layer_name -> [arrays]

                # Load weights layer-by-layer (skip layers with no weights)
                for layer_name, layer_weights in weight_dict.items():
                    if not layer_weights:           # empty list = no trainable params
                        continue
                    try:
                        model.get_layer(layer_name).set_weights(layer_weights)
                    except ValueError as ve:
                        print(f"[EMG] Warning – {key}/{layer_name}: {ve}")

                # Warm up so first real prediction isn't slow
                _ = model.predict(np.zeros((1, 7, 1250), dtype="float32"), verbose=0)
                EMG_MODELS[key] = model
                print(f"[EMG] ✓ Loaded: {key}  ({n_classes} classes: {labels})")
            except Exception as e:
                print(f"[EMG] ✗ Failed to load {key}: {e}")

load_emg_models()

# ---------------------------------------------------------------------------
# Windowing constants
# ---------------------------------------------------------------------------
# After 8× block-average the effective sample rate is 312.5 Hz
# A 4-second window = 1250 downsampled samples
# Slide by 156 samples (0.5 s) for a prediction every 0.5 s
BLOCK_SIZE   = 8      # raw samples to average → 1 downsampled sample
DS_WINDOW    = 1250   # downsampled samples per inference window
DS_STEP      = 156    # slide step (0.5 s × 312.5 Hz)

# ---------------------------------------------------------------------------
# Per-client state
# ---------------------------------------------------------------------------
# EOG buffer (existing logic)
client_buffers: dict = {}

# EMG state per connected socket
client_emg_state: dict = {}
# Structure per sid:
# {
#   "raw_buf":   list[list[float]]  — raw 7-ch samples waiting for block-avg
#   "ds_buf":    list[list[float]]  — downsampled 7-ch samples (the sliding window)
#   "model_key": str                — currently selected "task_paradigm" key
# }

# ---------------------------------------------------------------------------
# HTTP endpoints (unchanged)
# ---------------------------------------------------------------------------
@app.route("/predict-grasp", methods=["POST"])
def predict_grasp():
    try:
        data     = request.json
        features = np.array(data["features"]).reshape(1, -1)
        prediction = xgb_model.predict(features)
        return jsonify({"prediction": int(prediction[0])})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/predict-reach", methods=["POST"])
def predict_reach():
    try:
        data     = request.json
        features = np.array(data["features"])
        prediction = keras_model.predict(features)
        predicted_class = int(np.argmax(prediction, axis=1)[0])
        return jsonify({"prediction": predicted_class})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/emg/models", methods=["GET"])
def list_emg_models():
    """Return the registry of loaded EMG models and their class labels."""
    info = {}
    for task, (n_classes, labels) in MODEL_CONFIGS.items():
        for paradigm in VALID_PARADIGMS:
            key = f"{task}_{paradigm}"
            info[key] = {
                "loaded":    key in EMG_MODELS,
                "n_classes": n_classes,
                "labels":    labels,
            }
    return jsonify(info)


# ---------------------------------------------------------------------------
# Socket: lifecycle
# ---------------------------------------------------------------------------
@socketio.on("connect")
def handle_connect():
    print(f"[SOCKET] Client connected: {request.sid}")
    emit("status", {
        "data":          "Connected to BioMove live stream (EOG + EMG)",
        "loaded_models": list(EMG_MODELS.keys()),
    })


@socketio.on("disconnect")
def handle_disconnect():
    sid = request.sid
    client_buffers.pop(sid, None)
    client_emg_state.pop(sid, None)
    print(f"[SOCKET] Client disconnected: {sid}")


# ---------------------------------------------------------------------------
# Socket: EOG stream (original logic — preserved exactly)
# ---------------------------------------------------------------------------
@socketio.on("stream_eog")
def handle_eog_stream(data):
    sid = request.sid
    if sid not in client_buffers:
        client_buffers[sid] = []

    # Assume data["value"] is an array [ch1, ch2]
    val = data.get("value", [0, 0])
    if not isinstance(val, list):
        val = [val, 0]

    client_buffers[sid].append(val)

    # Broadcast to dashboard for live graph
    emit("live_eog_data", {"value": val[0]}, broadcast=True)

    # Run prediction once buffer reaches 312 samples
    if len(client_buffers[sid]) >= 312:
        start_time = time.time()
        try:
            features        = np.array(client_buffers[sid]).reshape(1, 312, 2, 1, 1)
            prediction      = keras_model.predict(features)
            probs           = prediction[0]
            top_indices     = np.argsort(probs)[-3:][::-1]
            top_classes     = [
                {"class_idx": int(i), "prob": float(probs[i])} for i in top_indices
            ]
            predicted_class = int(top_indices[0])
            confidence      = float(probs[predicted_class])

            # Simulate XGBoost consensus (matches original behaviour)
            xgb_confidence = max(0.0, min(1.0, confidence - 0.05 + (np.random.random() * 0.1)))
            inference_time  = int((time.time() - start_time) * 1000)

            emit("prediction_result", {
                "stream":      "eog",
                "class":       predicted_class,
                "confidence":  confidence,
                "top_classes": top_classes,
                "xgb_consensus": {"class": predicted_class, "confidence": xgb_confidence},
                "latency_ms":  inference_time,
            })
        except Exception as e:
            print(f"[EOG] Inference error: {e}")

        # Keep last 156 samples for overlap
        client_buffers[sid] = client_buffers[sid][156:]


# ---------------------------------------------------------------------------
# Socket: EMG — model selection
# ---------------------------------------------------------------------------
@socketio.on("set_emg_model")
def handle_set_emg_model(data):
    """
    Switch the active EMG model for this client session.
    Expected payload: {"task": "multigrasp"|"twist"|"reaching",
                       "paradigm": "realMove"|"MI"}
    """
    sid      = request.sid
    task     = data.get("task", "")
    paradigm = data.get("paradigm", "")
    key      = f"{task}_{paradigm}"

    state = client_emg_state.setdefault(sid, {
        "raw_buf":   [],
        "ds_buf":    [],
        "model_key": "multigrasp_realMove",
    })

    if key not in EMG_MODELS:
        emit("error", {"msg": f"Unknown or unloaded model: '{key}'. "
                               f"Available: {list(EMG_MODELS.keys())}"})
        return

    # Clear buffers when switching models so stale data doesn't contaminate
    state["raw_buf"]   = []
    state["ds_buf"]    = []
    state["model_key"] = key

    _, labels = MODEL_CONFIGS[task]
    emit("model_switched", {
        "active_model": key,
        "n_classes":    MODEL_CONFIGS[task][0],
        "labels":       labels,
    })
    print(f"[EMG] Client {sid} switched to model: {key}")


# ---------------------------------------------------------------------------
# Socket: EMG — live signal stream
# ---------------------------------------------------------------------------
@socketio.on("stream_emg")
def handle_emg_stream(data):
    """
    Receive one raw 7-channel EMG sample from the device (at 2500 Hz).

    Payload: {"value": [ch1, ch2, ch3, ch4, ch5, ch6, ch7]}

    Server pipeline:
      1. Accumulate raw samples in a small buffer.
      2. Every 8 raw samples → 1 block-averaged (downsampled) sample at 312.5 Hz.
      3. Broadcast the downsampled sample to dashboards as "live_emg_data".
      4. Once 1250 downsampled samples are ready:
           a. Apply per-channel z-score normalisation over the window.
           b. Run inference with the active LMDA-Net model.
           c. Emit "prediction_result" with class, label, confidence, latencies.
           d. Slide the window forward by 156 samples (0.5 s step).
    """
    sid   = request.sid
    state = client_emg_state.setdefault(sid, {
        "raw_buf":   [],
        "ds_buf":    [],
        "model_key": "multigrasp_realMove",
    })

    # ── 1. Collect raw sample ────────────────────────────────────────────────
    val = data.get("value", [0.0] * 7)
    if not isinstance(val, list) or len(val) != 7:
        emit("error", {"msg": "stream_emg expects {'value': [ch1..ch7]} (7 floats)"})
        return
    state["raw_buf"].append(val)

    # ── 2. Block-average every BLOCK_SIZE raw samples → 1 downsampled ───────
    if len(state["raw_buf"]) < BLOCK_SIZE:
        return   # wait for more raw samples

    block     = np.array(state["raw_buf"][:BLOCK_SIZE], dtype="float32")  # (8, 7)
    state["raw_buf"] = state["raw_buf"][BLOCK_SIZE:]
    ds_sample = block.mean(axis=0).tolist()    # (7,) averaged
    state["ds_buf"].append(ds_sample)

    # ── 3. Broadcast single downsampled sample to dashboard ──────────────────
    emit("live_emg_data", {"value": ds_sample}, broadcast=True)

    # ── 4. Inference once window is full ─────────────────────────────────────
    if len(state["ds_buf"]) < DS_WINDOW:
        return

    window = np.array(state["ds_buf"][-DS_WINDOW:], dtype="float32")  # (1250, 7)

    # Per-channel z-score (prevents scale drift between sessions)
    mu     = window.mean(axis=0, keepdims=True)            # (1, 7)
    sigma  = window.std(axis=0,  keepdims=True) + 1e-8     # (1, 7)
    window = (window - mu) / sigma

    # Reshape to model input: (batch=1, channels=7, samples=1250)
    x = window.T[np.newaxis, ...].astype("float32")

    model_key = state["model_key"]
    model     = EMG_MODELS.get(model_key)
    if model is None:
        emit("error", {"msg": f"Model '{model_key}' is not loaded on the server."})
        state["ds_buf"] = state["ds_buf"][DS_STEP:]
        return

    try:
        t0    = time.time()
        probs = model.predict(x, verbose=0)[0]           # (n_classes,)
        latency_ms = int((time.time() - t0) * 1000)

        task       = model_key.rsplit("_", 1)[0]         # e.g. "multigrasp"
        _, labels  = MODEL_CONFIGS[task]
        sorted_idx = np.argsort(probs)[::-1]
        top_classes = [
            {"class_idx": int(i), "label": labels[i], "prob": float(probs[i])}
            for i in sorted_idx
        ]
        top_idx = int(sorted_idx[0])

        emit("prediction_result", {
            "stream":      "emg",
            "model":       model_key,
            "class":       top_idx,
            "label":       labels[top_idx],
            "confidence":  float(probs[top_idx]),
            "top_classes": top_classes,
            "latency_ms":  latency_ms,
        })
        print(f"[EMG] {model_key} → {labels[top_idx]} "
              f"({probs[top_idx]:.2%}) in {latency_ms} ms")

    except Exception as e:
        print(f"[EMG] Inference error ({model_key}): {e}")
        emit("error", {"msg": str(e)})

    # ── Slide window forward by DS_STEP samples ───────────────────────────────
    state["ds_buf"] = state["ds_buf"][DS_STEP:]


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5001, debug=True)
