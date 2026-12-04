"""
xai_eeg_gradcam.py  (run with code/venv/bin/python, from outputs/xai/scripts/)

EEG CNN (PyTorch LMDA-Net), multigrasp MI, VALIDATION recordings only.
Read-only on data/models; writes only to outputs/xai/eeg_cnn_multigrasp_MI/.

1. Load checkpoint, recompute VAL probs, assert they match outputs/preds/eeg_multigrasp_MI_val.npz.
2. Grad-CAM at the last layer that keeps a channel x time map:
   backbone.depth_attention output, shape (B, 24, 60, 863). The later spatial
   depthwise conv collapses channels (kernel 60x1), so Grad-CAM there is time-only.
   Target = logit of the trial's TRUE class; class average over val trials of that class.
3. Input-gradient saliency |d logit_c / d x| on (60, 937), same averaging (complement).
4. Channel attention: the LMDA channel projection is a static parameter (9, 1, 60),
   not input-dependent, so it is identical for every class; dumped once.
   The depth attention (softmax over time, input-dependent) is dumped per class.
5. Topomaps (MNE standard_1005) of time-averaged Grad-CAM per class and of mean |channel weight|.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio
import torch

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "code"))
from lmda_model import LMDANet  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mne  # noqa: E402

TP = "multigrasp_MI"
OUT = PROJECT / "outputs/xai/eeg_cnn_multigrasp_MI"
OUT.mkdir(parents=True, exist_ok=True)
CKPT = PROJECT / f"models/eeg_{TP}_best.pt"
FS_DS = 2500 / 8
torch.manual_seed(0)
device = torch.device("cpu")


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


key = pd.read_csv(PROJECT / f"splits/{TP}.csv")
val = key[key["split"] == "val"].reset_index(drop=True)
names = key.drop_duplicates("label").sort_values("label")["class_name"].tolist()
K = len(names)

# ---- channel labels (raw .mat nfo.clab; must be identical across val recordings) ----
clabs = set()
for rec in val["recording"].unique():
    m = sio.loadmat(PROJECT / f"data/EEG_ConvertedData/EEG_{rec}.mat", variable_names=["nfo"])
    clabs.add(tuple(str(c.squeeze()) for c in m["nfo"][0, 0]["clab"].ravel()))
assert len(clabs) == 1, "clab differs across val recordings"
CH = list(clabs.pop())
assert len(CH) == 60

# ---- val trials from processed npz (same index mapping as export_val_preds_eeg.py) ----
X = np.empty((len(val), 60, 937), np.float32)
for rec, g in val.groupby("recording", sort=False):
    d = np.load(PROJECT / f"data/processed/EEG_{rec}.npz")
    X[g.index] = d["X"][g["eeg_npz_index"].to_numpy()]
    assert np.array_equal(d["y"][g["eeg_npz_index"].to_numpy()], g["label"].to_numpy()), rec
y = val["label"].to_numpy()

model = LMDANet(channels=60, classes=K)
model.load_state_dict(torch.load(CKPT, map_location=device))
model.to(device).eval()

# ---- check 1: reproduce saved val probs ----
saved = np.load(PROJECT / f"outputs/preds/eeg_{TP}_val.npz")
assert np.array_equal(saved["recording"], val["recording"].to_numpy().astype(str))
assert np.array_equal(saved["trial_index"], val["trial_index"].to_numpy())
with torch.no_grad():
    probs = np.concatenate([torch.softmax(model(torch.from_numpy(X[i:i + 256])), 1).numpy()
                            for i in range(0, len(X), 256)])
maxdiff = float(np.abs(probs - saved["probs"]).max())
print(f"val probs vs saved: max |diff| = {maxdiff:.2e}")
assert maxdiff < 1e-4
pred = probs.argmax(1)

# ---- hooks ----
acts = {}
def act_hook(m, i, o):  # returns None, so the output is not replaced
    if o.requires_grad:
        o.retain_grad()
    acts["A"] = o


model.backbone.depth_attention.register_forward_hook(act_hook)
depth_w = {}


def da_hook(m, i, o):  # capture the softmax temporal weights (B, T')
    x = i[0]
    w = m.pool(x).mean(dim=1)
    depth_w["w"] = m.softmax(m.conv(w)).squeeze(1).detach()


model.backbone.depth_attention.register_forward_hook(da_hook)

Tp = 937 - 74
cam_sum = np.zeros((K, 60, Tp))
cam_sq = np.zeros((K, 60, Tp))
sal_sum = np.zeros((K, 60, 937))
dw_sum = np.zeros((K, Tp))
n = np.zeros(K, int)
n_correct = np.zeros(K, int)
cam_sum_correct = np.zeros((K, 60, Tp))

for i in range(0, len(X), 128):
    xb = torch.from_numpy(X[i:i + 128]).requires_grad_(True)
    yb = torch.from_numpy(y[i:i + 128])
    logits = model(xb)
    score = logits.gather(1, yb[:, None]).sum()
    model.zero_grad()
    score.backward()
    A, G = acts["A"].detach(), acts["A"].grad.detach()       # (B,24,60,T')
    alpha = G.mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((alpha * A).sum(1)).numpy()             # (B,60,T')
    sal = xb.grad.abs().numpy()
    dw = depth_w["w"].numpy()
    pb = pred[i:i + 128]
    for c in range(K):
        s = yb.numpy() == c
        cam_sum[c] += cam[s].sum(0)
        cam_sq[c] += (cam[s] ** 2).sum(0)
        sal_sum[c] += sal[s].sum(0)
        dw_sum[c] += dw[s].sum(0)
        n[c] += s.sum()
        sc = s & (pb == c)
        cam_sum_correct[c] += cam[sc].sum(0)
        n_correct[c] += sc.sum()
    print(f"  {min(i + 128, len(X))}/{len(X)}", flush=True)

cam_mean = cam_sum / n[:, None, None]
cam_std = np.sqrt(np.maximum(cam_sq / n[:, None, None] - cam_mean ** 2, 0))
cam_mean_correct = cam_sum_correct / np.maximum(n_correct, 1)[:, None, None]
sal_mean = sal_sum / n[:, None, None]
dw_mean = dw_sum / n[:, None]
t_cam = (np.arange(Tp) + 37) / FS_DS     # centre of each 75-sample kernel window, s
t_in = np.arange(937) / FS_DS
chan_w = model.channel_attention.channel_weight.detach().numpy()[:, 0, :]   # (9, 60)

np.savez(OUT / "eeg_gradcam_multigrasp_MI_val.npz",
         gradcam_mean=cam_mean, gradcam_std=cam_std, gradcam_mean_correct_only=cam_mean_correct,
         input_grad_saliency_mean=sal_mean, depth_attention_mean=dw_mean,
         n_trials=n, n_correct=n_correct, class_names=np.array(names), channels=np.array(CH),
         time_gradcam_s=t_cam, time_input_s=t_in,
         layer="backbone.depth_attention output (B,24,60,863)", target="true-class logit")
np.savez(OUT / "eeg_channel_attention_weights.npz", channel_weight=chan_w,
         channels=np.array(CH), note="static parameter (D=9, C=60); class-independent")
pd.DataFrame(chan_w.T, index=CH, columns=[f"d{k}" for k in range(9)]).assign(
    mean_abs=np.abs(chan_w).mean(0)).to_csv(OUT / "eeg_channel_attention_weights.csv")
pd.DataFrame(cam_mean.mean(2).T, index=CH, columns=names).to_csv(
    OUT / "eeg_gradcam_channel_mean_per_class.csv")

# ---- plots ----
fig, axes = plt.subplots(1, K, figsize=(5 * K, 9), sharey=True, constrained_layout=True)
vmax = cam_mean.max()
for c, ax in enumerate(axes):
    im = ax.imshow(cam_mean[c], aspect="auto", origin="upper", vmin=0, vmax=vmax,
                   extent=[t_cam[0], t_cam[-1], 59.5, -0.5], cmap="viridis")
    ax.set_title(f"{names[c]} (n={n[c]})")
    ax.set_xlabel("time from marker (s)")
axes[0].set_yticks(range(60))
axes[0].set_yticklabels(CH, fontsize=6)
fig.colorbar(im, ax=axes, shrink=0.6, label="Grad-CAM (class mean)")
fig.suptitle("EEG LMDA-Net, multigrasp MI, VAL: Grad-CAM at depth-attention output")
fig.savefig(OUT / "eeg_gradcam_multigrasp_MI_val_all_classes.png", dpi=130)
plt.close(fig)

for c in range(K):
    for arr, t, tag, lab in [(cam_mean[c], t_cam, "gradcam", "Grad-CAM"),
                             (sal_mean[c], t_in, "inputgrad", "|d logit / d x|")]:
        fig, ax = plt.subplots(figsize=(9, 9), constrained_layout=True)
        im = ax.imshow(arr, aspect="auto", extent=[t[0], t[-1], 59.5, -0.5], cmap="viridis")
        ax.set_yticks(range(60))
        ax.set_yticklabels(CH, fontsize=6)
        ax.set_xlabel("time from marker (s)")
        ax.set_title(f"EEG multigrasp MI VAL, {names[c]} (n={n[c]}): {lab}")
        fig.colorbar(im, ax=ax, label=lab)
        fig.savefig(OUT / f"eeg_{tag}_multigrasp_MI_val_{names[c]}.png", dpi=130)
        plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
for c in range(K):
    ax.plot(t_cam, dw_mean[c], label=names[c], lw=1)
ax.set_xlabel("time from marker (s)")
ax.set_ylabel("depth-attention weight (softmax over time)")
ax.legend()
fig.savefig(OUT / "eeg_depth_attention_per_class.png", dpi=130)
plt.close(fig)

# ---- topomaps ----
topo_status = "ok"
try:
    info = mne.create_info(CH, sfreq=FS_DS, ch_types="eeg")
    info.set_montage(mne.channels.make_standard_montage("standard_1005"), on_missing="raise")
    topo = cam_mean.mean(2)
    fig, axes = plt.subplots(1, K + 1, figsize=(4 * (K + 1), 4), constrained_layout=True)
    for c in range(K):
        im, _ = mne.viz.plot_topomap(topo[c], info, axes=axes[c], show=False,
                                     vlim=(topo.min(), topo.max()), cmap="viridis")
        axes[c].set_title(f"Grad-CAM {names[c]}")
    fig.colorbar(im, ax=axes[:K], shrink=0.7, label="time-mean Grad-CAM")
    im2, _ = mne.viz.plot_topomap(np.abs(chan_w).mean(0), info, axes=axes[K], show=False,
                                  cmap="magma")
    axes[K].set_title("mean |channel weight| (static)")
    fig.colorbar(im2, ax=axes[K], shrink=0.7)
    fig.savefig(OUT / "eeg_topomaps_multigrasp_MI_val.png", dpi=130)
    plt.close(fig)
except Exception as e:  # noqa: BLE001
    topo_status = f"failed: {e!r}"
print("topomap:", topo_status)

meta = dict(task=TP, split="val", n_val_trials=int(len(val)),
            val_recordings=sorted(val["recording"].unique().tolist()),
            checkpoint=str(CKPT.relative_to(PROJECT)), checkpoint_md5=md5(CKPT),
            framework=f"torch {torch.__version__}", device="cpu",
            val_probs_max_abs_diff_vs_saved=maxdiff,
            val_accuracy=float((pred == y).mean()),
            n_trials_per_class=dict(zip(names, n.tolist())),
            n_correct_per_class=dict(zip(names, n_correct.tolist())),
            gradcam_layer="backbone.depth_attention output (B,24,60,863)",
            gradcam_time_axis="output t -> input samples t..t+74; plotted at centre (t+37)/312.5 s",
            montage="mne standard_1005", topomap=topo_status, mne=mne.__version__)
(OUT / "meta.json").write_text(json.dumps(meta, indent=2))
print(json.dumps(meta, indent=2))
