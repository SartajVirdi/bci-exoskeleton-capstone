"""
xai_emg_gradcam.py  (run with ~/Downloads/emg_pipeline/venv/bin/python, from outputs/xai/scripts/)

EMG CNN (Keras LMDA-Net, tag "final"), multigrasp realMove, VALIDATION recordings only.
Read-only on data/models; writes only to outputs/xai/emg_cnn_multigrasp_realMove/.

Preprocessing = the training recipe in outputs/logs/run_final.sh:
  --norm recording --bp-high 450 (20-450 Hz band-pass + 50 Hz notch + per-recording
  z-score on the continuous signal), 3 s windows at mrk.pos, block-average /8, no per-trial z-score.

1. Load weights, recompute VAL probs, assert they match outputs/preds/emg_multigrasp_realMove_final_val.npz.
2. Grad-CAM at gelu_3 (last conv block, (B,1,7,234,8): channel x time kept).
   Target = pre-softmax logit of the TRUE class (classifier input @ W + b).
   Time index j covers downsampled samples 4j..4j+3 (two avg-pools of 2).
3. Input-gradient saliency |d logit_c / d x| on (7, 937).
4. Channel attention is input-dependent (sigmoid over 7 channels per trial):
   recomputed from the layer weights and checked against the layer output; class mean/std dumped.
"""

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
EMG_SCRIPTS = Path.home() / "Downloads/emg_pipeline/scripts"
sys.path.insert(0, str(EMG_SCRIPTS))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import tensorflow as tf  # noqa: E402

spec = importlib.util.spec_from_file_location("emg_train", EMG_SCRIPTS / "train.py")
emg_train = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emg_train)
from data_loader import _load_mat_any, _load_continuous_signal  # noqa: E402
from lmda_net import build_lmda_net  # noqa: E402
from preprocess import preprocess_pipeline  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PROJECT = Path(__file__).resolve().parents[3]
TP = "multigrasp_realMove"
OUT = PROJECT / "outputs/xai/emg_cnn_multigrasp_realMove"
OUT.mkdir(parents=True, exist_ok=True)
CKPT = PROJECT / f"models/emg_{TP}_final_best.weights.h5"
DATA = EMG_SCRIPTS.parent / "data/EMG_ConvertedData"
FS_DS = 312.5


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


key = pd.read_csv(PROJECT / f"splits/{TP}.csv")
val = key[key["split"] == "val"].reset_index(drop=True)
names = key.drop_duplicates("label").sort_values("label")["class_name"].tolist()
K = len(names)

# ---- val windows only (same steps as emg_train.load_split_key, norm="recording") ----
W = emg_train.KEY_WINDOW
Xr = np.empty((len(val), 7, W), np.float32)
clabs = set()
for rec, g in val.groupby("recording", sort=False):
    mat = _load_mat_any(DATA / f"EMG_{rec}.mat")
    clabs.add(tuple(str(np.squeeze(c)) for c in mat["dat"][0, 0]["clab"].ravel()))
    xc = emg_train.normalize_recording(_load_continuous_signal(mat), bp_high=450)
    mrk = mat["mrk"][0, 0]
    pos = np.array(mrk["pos"]).squeeze().astype(np.int64)
    ym = np.argmax(np.array(mrk["y"]), axis=0)
    t = g["trial_index"].to_numpy()
    assert np.array_equal(pos[t], g["mrk_pos"]) and np.array_equal(ym[t], g["label"]), rec
    for row, p in zip(g.index, pos[t]):
        Xr[row] = xc[:, p:p + W]
    print("  loaded", rec, flush=True)
assert len(clabs) == 1
CH = list(clabs.pop())
X = preprocess_pipeline(Xr, downsample=True, normalize=False)
del Xr
y = val["label"].to_numpy()

model = build_lmda_net(n_channels=7, n_samples=X.shape[-1], n_classes=K)
model.load_weights(str(CKPT))

saved = np.load(PROJECT / f"outputs/preds/emg_{TP}_final_val.npz")
assert np.array_equal(saved["recording"], val["recording"].to_numpy().astype(str))
assert np.array_equal(saved["trial_index"], val["trial_index"].to_numpy())
probs = model.predict(X, batch_size=32, verbose=0)
maxdiff = float(np.abs(probs - saved["probs"]).max())
print(f"val probs vs saved: max |diff| = {maxdiff:.2e}")
assert maxdiff < 1e-4
pred = probs.argmax(1)

# ---- Grad-CAM sub-model ----
clf = model.get_layer("classifier")
sub = tf.keras.Model(model.input, [model.get_layer("gelu_3").output, clf.input,
                                   model.get_layer("channel_attention").output,
                                   model.get_layer("reshape").output if any(
                                       l.name == "reshape" for l in model.layers) else
                                   model.layers[1].output])
Wc, bc = clf.kernel, clf.bias

ca = model.get_layer("channel_attention")
basis, combine = ca.basis.numpy(), ca.combine.numpy()


def channel_attn(xb):  # (B,7,S) -> (B,7), same math as ChannelAttention.call
    pooled = xb.mean(axis=-1)
    z = ((pooled @ basis.T) * combine) @ basis
    return 1 / (1 + np.exp(-z))


Tg = None
cam_sum = cam_sq = sal_sum = None
att = np.empty((len(X), 7))
n = np.zeros(K, int)
att_check = 0.0
for i in range(0, len(X), 64):
    xb = tf.convert_to_tensor(X[i:i + 64])
    yb = y[i:i + 64]
    with tf.GradientTape(persistent=True) as tape:
        tape.watch(xb)
        A, h, ca_out, ca_in = sub(xb, training=False)
        logits = tf.matmul(h, Wc) + bc
        score = tf.reduce_sum(tf.gather(logits, yb[:, None], batch_dims=1))
    G = tape.gradient(score, A).numpy()[:, 0]     # (B,7,T',8)
    S = np.abs(tape.gradient(score, xb).numpy())  # (B,7,937)
    del tape
    A = A.numpy()[:, 0]
    alpha = G.mean(axis=(1, 2), keepdims=True)
    cam = np.maximum((alpha * A).sum(-1), 0)      # (B,7,T')
    a = channel_attn(X[i:i + 64])
    ratio = ca_out.numpy()[:, 0, :, :, 0] / np.where(np.abs(ca_in.numpy()[:, 0, :, :, 0]) > 1e-3,
                                                      ca_in.numpy()[:, 0, :, :, 0], np.nan)
    att_check = max(att_check, float(np.nanmax(np.abs(np.nanmedian(ratio, -1) - a))))
    att[i:i + 64] = a
    if cam_sum is None:
        Tg = cam.shape[-1]
        cam_sum, cam_sq = np.zeros((K, 7, Tg)), np.zeros((K, 7, Tg))
        sal_sum = np.zeros((K, 7, X.shape[-1]))
    for c in range(K):
        s = yb == c
        cam_sum[c] += cam[s].sum(0)
        cam_sq[c] += (cam[s] ** 2).sum(0)
        sal_sum[c] += S[s].sum(0)
        n[c] += s.sum()
    if (i // 64) % 10 == 0:
        print(f"  {min(i + 64, len(X))}/{len(X)}", flush=True)
print(f"channel attention recompute vs layer: max |diff| = {att_check:.2e}")
assert att_check < 1e-3

cam_mean = cam_sum / n[:, None, None]
cam_std = np.sqrt(np.maximum(cam_sq / n[:, None, None] - cam_mean ** 2, 0))
sal_mean = sal_sum / n[:, None, None]
t_cam = (4 * np.arange(Tg) + 1.5) / FS_DS
t_in = np.arange(X.shape[-1]) / FS_DS
att_mean = np.stack([att[y == c].mean(0) for c in range(K)])
att_std = np.stack([att[y == c].std(0) for c in range(K)])

np.savez(OUT / "emg_gradcam_multigrasp_realMove_val.npz",
         gradcam_mean=cam_mean, gradcam_std=cam_std, input_grad_saliency_mean=sal_mean,
         n_trials=n, class_names=np.array(names), channels=np.array(CH),
         time_gradcam_s=t_cam, time_input_s=t_in,
         layer="gelu_3 (B,1,7,234,8)", target="true-class pre-softmax logit")
np.savez(OUT / "emg_channel_attention_per_class.npz", attention_mean=att_mean,
         attention_std=att_std, attention_per_trial=att, labels=y, class_names=np.array(names),
         channels=np.array(CH), basis=basis, combine=combine)
pd.DataFrame(att_mean.T, index=CH, columns=names).to_csv(OUT / "emg_channel_attention_mean_per_class.csv")
pd.DataFrame(cam_mean.mean(2).T, index=CH, columns=names).to_csv(OUT / "emg_gradcam_channel_mean_per_class.csv")

fig, axes = plt.subplots(K, 1, figsize=(10, 2.2 * K), sharex=True, constrained_layout=True)
vmax = cam_mean.max()
for c, ax in enumerate(axes):
    im = ax.imshow(cam_mean[c], aspect="auto", vmin=0, vmax=vmax, cmap="viridis",
                   extent=[t_cam[0], t_cam[-1], 6.5, -0.5])
    ax.set_yticks(range(7))
    ax.set_yticklabels(CH, fontsize=7)
    ax.set_title(f"{names[c]} (n={n[c]})", fontsize=9)
axes[-1].set_xlabel("time from marker (s)")
fig.colorbar(im, ax=axes, shrink=0.6, label="Grad-CAM (class mean)")
fig.suptitle("EMG LMDA-Net (final), multigrasp realMove, VAL: Grad-CAM at gelu_3")
fig.savefig(OUT / "emg_gradcam_multigrasp_realMove_val_all_classes.png", dpi=130)
plt.close(fig)

for c in range(K):
    for arr, t, tag, lab in [(cam_mean[c], t_cam, "gradcam", "Grad-CAM"),
                             (sal_mean[c], t_in, "inputgrad", "|d logit / d x|")]:
        fig, ax = plt.subplots(figsize=(10, 3), constrained_layout=True)
        im = ax.imshow(arr, aspect="auto", cmap="viridis", extent=[t[0], t[-1], 6.5, -0.5])
        ax.set_yticks(range(7))
        ax.set_yticklabels(CH)
        ax.set_xlabel("time from marker (s)")
        ax.set_title(f"EMG multigrasp realMove VAL, {names[c]} (n={n[c]}): {lab}")
        fig.colorbar(im, ax=ax, label=lab)
        fig.savefig(OUT / f"emg_{tag}_multigrasp_realMove_val_{names[c]}.png", dpi=130)
        plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
w = 0.8 / K
for c in range(K):
    ax.bar(np.arange(7) + c * w, att_mean[c], w, yerr=att_std[c], label=names[c], capsize=2)
ax.set_xticks(np.arange(7) + 0.4 - w / 2)
ax.set_xticklabels(CH)
ax.set_ylabel("channel attention (sigmoid), class mean ± sd")
ax.legend()
fig.savefig(OUT / "emg_channel_attention_per_class.png", dpi=130)
plt.close(fig)

meta = dict(task=TP, split="val", n_val_trials=int(len(val)),
            val_recordings=sorted(val["recording"].unique().tolist()),
            checkpoint=str(CKPT.relative_to(PROJECT)), checkpoint_md5=md5(CKPT),
            framework=f"tensorflow {tf.__version__}",
            preprocessing="norm=recording, bp_high=450, block-average /8 (run_final.sh)",
            val_probs_max_abs_diff_vs_saved=maxdiff,
            channel_attention_recompute_max_abs_diff=att_check,
            val_accuracy=float((pred == y).mean()),
            n_trials_per_class=dict(zip(names, n.tolist())),
            n_correct_per_class={names[c]: int(((y == c) & (pred == c)).sum()) for c in range(K)},
            channels=CH, gradcam_layer="gelu_3 (B,1,7,234,8)",
            gradcam_time_axis="index j -> downsampled samples 4j..4j+3; plotted at (4j+1.5)/312.5 s")
(OUT / "meta.json").write_text(json.dumps(meta, indent=2))
print(json.dumps(meta, indent=2))
