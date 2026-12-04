"""Load the frozen 5-branch test predictions and fuse them once at startup.

For each task/paradigm:
  * test rows of splits/<tp>.csv give recording, trial_index, mrk_pos, label
  * one npz per branch (probs, labels, recording, trial_index), checked to be
    in exactly the split-key order, as in fusion_final_eog_test.py::load
  * recordings without EOG predictions are dropped (only
    session1_sub3_reaching_MI, damaged EOG file), as the test script did
  * 5-branch weights from fusion_final_eog_test_noref.json
"""

import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import config
from fusion import BRANCHES, balanced_accuracy, hierarchical

TASKS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
         "reaching_MI", "reaching_realMove"]

BRANCH_FILES = {"eeg_cnn": "eeg_{tp}", "eeg_feat": "eegfeat_{tp}",
                "emg_cnn": "emg_{tp}_final", "emg_feat": "emgfeat_{tp}",
                "eog_feat": "eogfeat_{tp}"}


@dataclass
class TaskData:
    tp: str
    classes: list
    rest: object                 # index of "Rest" or None
    mov: list                    # movement class indices
    weights: dict                # {"rest": {...} | None, "movement": {...}}
    a: object                    # rest weights in BRANCHES order, or None
    d: np.ndarray                # movement weights in BRANCHES order
    key: pd.DataFrame            # test rows, replay order
    P: dict                      # branch -> (N, C) probs
    fused: np.ndarray            # (N, C)
    excluded: list
    target: dict                 # json n_trials + five-branch balanced accuracy
    recordings: list = field(default_factory=list)  # [(name, start, stop)]

    def fuse_one(self, i):
        """Re-run hierarchical() on one window (used to time the analyze call)."""
        Pi = {b: self.P[b][i:i + 1] for b in BRANCHES}
        return hierarchical(Pi, BRANCHES, self.a, self.d, self.rest, self.mov)[0]

    def window(self, i):
        """JSON-safe description of window i."""
        row = self.key.iloc[i]
        probs = self.fused[i]
        order = np.argsort(probs)[::-1]
        top = int(order[0])
        return {
            "task": self.tp,
            "index": int(i),
            "n_windows": int(len(self.key)),
            "recording": str(row["recording"]),
            "trial_index": int(row["trial_index"]),
            "t_s": round(float(row["mrk_pos"]) / config.FS, 3),
            "true_label": str(row["class_name"]),
            "true_class": int(row["label"]),
            "class": top,
            "label": self.classes[top],
            "confidence": float(probs[top]),
            "top_classes": [{"class_idx": int(c), "label": self.classes[c], "prob": float(probs[c])}
                            for c in order],
            "branches": {b: [float(x) for x in self.P[b][i]] for b in BRANCHES},
        }

    def delay_before(self, i):
        """Seconds to wait before emitting window i."""
        if i == 0 or self.key.at[i, "recording"] != self.key.at[i - 1, "recording"]:
            gap = config.FIRST_WINDOW_DELAY_S
        else:
            gap = (self.key.at[i, "mrk_pos"] - self.key.at[i - 1, "mrk_pos"]) / config.FS
            gap = min(gap, config.MAX_GAP_S)
        return gap / config.REPLAY_SPEED

    def self_check(self):
        y = self.key["label"].to_numpy()
        got = balanced_accuracy(y, self.fused.argmax(axis=1))
        want = self.target["balanced_accuracy"]
        return {"task": self.tp, "n_windows": int(len(y)), "n_trials_json": self.target["n_trials"],
                "balanced_accuracy": got, "target": want, "abs_diff": abs(got - want),
                "ok": len(y) == self.target["n_trials"] and abs(got - want) < 1e-9}


def _load_npz(tp, branch):
    path = config.PREDS_DIR / (BRANCH_FILES[branch].format(tp=tp) + ".npz")
    with np.load(path) as d:
        return {k: d[k] for k in ("probs", "labels", "recording", "trial_index")}


def load_task(tp, results):
    key = pd.read_csv(config.SPLITS_DIR / f"{tp}.csv")
    classes_csv = (key[["label", "class_name"]].drop_duplicates()
                   .sort_values("label")["class_name"].tolist())
    key = key[key["split"] == "test"].reset_index(drop=True)

    raw = {b: _load_npz(tp, b) for b in BRANCHES}
    keep = key["recording"].isin(set(raw["eog_feat"]["recording"])).to_numpy()
    excluded = sorted(set(key.loc[~keep, "recording"]))
    kept = key[keep].reset_index(drop=True)

    P = {}
    for b in BRANCHES:
        d, k = raw[b], (kept if b == "eog_feat" else key)
        assert np.array_equal(d["recording"], k["recording"].to_numpy().astype(str)), (tp, b)
        assert np.array_equal(d["trial_index"], k["trial_index"].to_numpy()), (tp, b)
        assert np.array_equal(d["labels"], k["label"].to_numpy()), (tp, b)
        p = d["probs"].astype(np.float64)
        P[b] = p if b == "eog_feat" else p[keep]

    res = results[tp]
    classes = list(res["classes"])
    assert classes == classes_csv, (tp, classes, classes_csv)
    assert excluded == sorted(res["excluded_recordings"]), (tp, excluded)
    rest = classes.index("Rest") if "Rest" in classes else None
    mov = [i for i in range(len(classes)) if i != rest]

    w = res["weights"]["five-branch"]
    d = np.array([w["movement"][b] for b in BRANCHES], dtype=np.float64)
    a = None if w["rest"] is None else np.array([w["rest"][b] for b in BRANCHES], dtype=np.float64)

    fused = hierarchical(P, BRANCHES, a, d, rest, mov)

    # Replay order = split-key order; check it is a per-recording time sequence.
    recordings = []
    for rec, g in kept.groupby("recording", sort=False):
        assert g.index.to_series().diff().dropna().eq(1).all(), (tp, rec, "not contiguous")
        assert g["mrk_pos"].diff().dropna().gt(0).all(), (tp, rec, "mrk_pos not increasing")
        recordings.append((rec, int(g.index[0]), int(g.index[-1]) + 1))
    assert len(recordings) == kept["recording"].nunique(), (tp, "recording appears twice")

    target = {"n_trials": int(res["n_trials"]),
              "balanced_accuracy": float(res["results"]["five-branch"]["balanced_accuracy"])}
    return TaskData(tp=tp, classes=classes, rest=rest, mov=mov, weights=w, a=a, d=d,
                    key=kept, P=P, fused=fused, excluded=excluded, target=target,
                    recordings=recordings)


def load_all():
    with open(config.WEIGHTS_JSON) as fh:
        blob = json.load(fh)
    assert blob["split"] == "test", blob["split"]
    return {tp: load_task(tp, blob["results"]) for tp in TASKS}
