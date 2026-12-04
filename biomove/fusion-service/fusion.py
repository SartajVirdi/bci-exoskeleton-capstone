"""Hierarchical late fusion, copied verbatim from
EEG_Capstone/outputs/fusion_final_eog.py::hierarchical (not imported, so this
service does not load code from the capstone project).

    p_rest = sum_b a_b * p_b(Rest)
    q(c)   = sum_b d_b * p_b(c) / sum_{c' != Rest} p_b(c')      c != Rest
    p(c)   = (1 - p_rest) * q(c),  p(Rest) = p_rest

Tasks without a Rest class (reaching MI) use q only; `a` is ignored.
"""

import numpy as np

BRANCHES = ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat", "eog_feat"]


def hierarchical(P, branches, a, d, rest, mov):
    q = sum(w * P[b][:, mov] / P[b][:, mov].sum(axis=1, keepdims=True)
            for w, b in zip(d, branches))
    out = np.zeros((len(q), len(mov) + (rest is not None)))
    if rest is None:
        out[:, mov] = q
    else:
        p_rest = sum(w * P[b][:, rest] for w, b in zip(a, branches))
        out[:, mov] = (1 - p_rest)[:, None] * q
        out[:, rest] = p_rest
    return out


def balanced_accuracy(y, pred):
    """Mean per-class recall over the classes present in y (as sklearn)."""
    return float(np.mean([np.mean(pred[y == c] == c) for c in np.unique(y)]))
