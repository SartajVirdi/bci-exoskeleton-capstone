"""
make_results_digest.py

Builds final_results_digest.md from existing files only. No training, no
scoring of predictions: every number is read from a saved results file (or is
arithmetic on saved numbers, marked as such).

Sources:
  fusion_final.json             four-branch run (branches + 4-branch fusion, full test set)
  fusion_final_extra.md         subject CIs, within-movement balAcc, P(Rest) AUC of branches
  fusion_final_eog_test.json    eog_feat, 4-branch, 5-branch with all metrics and CIs
  fusion_ablation.json          post-hoc ablations
  ../splits/<tp>.csv            split counts and class distributions
  ~/Downloads/emg_pipeline/outputs/emg_<tp>/results.json   old-protocol EMG runs
  ../code/*_Training_Report.docx   old-protocol EEG training reports (values copied below)
  ~/Downloads/October2026_EEG_EMG_Exo_Capstone.pdf (draft), Tables I-II (values copied below)
Usage (EEG venv): python make_results_digest.py
"""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SPLITS = HERE.parent / "splits"
OLD_EMG = Path.home() / "Downloads" / "emg_pipeline" / "outputs"
TPS = ["twist_MI", "twist_realMove", "multigrasp_MI", "multigrasp_realMove",
       "reaching_MI", "reaching_realMove"]
BRANCHES = ["eeg_cnn", "eeg_feat", "emg_cnn", "emg_feat"]

# Draft (October2026_EEG_EMG_Exo_Capstone.pdf) Tables I (RM) and II (MI): accuracy
DRAFT = {"reaching_realMove": (0.5052, 0.7280, 0.5164, 0.6012),
         "twist_realMove": (0.6117, 0.6880, 0.5482, 0.6213),
         "multigrasp_realMove": (0.6178, 0.8060, 0.6706, 0.7072),
         "reaching_MI": (0.5204, 0.5000, 0.4824, 0.5014),
         "twist_MI": (0.5981, 0.5590, 0.5750, 0.5778),
         "multigrasp_MI": (0.6313, 0.5260, 0.5742, 0.5804)}
# Old-protocol EEG training reports (best VALIDATION accuracy, checkpoint chosen on that same val set)
OLD_EEG_DOCX = {"twist_realMove": (0.6118, "Twist_RealMove_Training_Report.docx, best val acc 61.18% (epoch 37)"),
                "multigrasp_realMove": (0.6178, "Multigrasp_RealMove_Training_Report.docx, best val acc 61.78% (epoch 36)"),
                "multigrasp_MI": (0.6025, "Multigrasp_MI_Training_Report.docx, best val acc 60.25% (epoch 40)")}


def parse_extra():
    """{tp: {"rows": {method: (balAcc, ci_rec, ci_subj, wm)}, "auc": {branch: auc}}}"""
    text = (HERE / "fusion_final_extra.md").read_text()
    out = {}
    for sec in re.split(r"\n## ", text)[1:]:
        tp = sec.split("\n", 1)[0].strip()
        rows, auc = {}, {}
        num = r"([0-9.]+)"
        ci = r"\[([0-9.]+), ([0-9.]+)\]"
        for m in re.finditer(rf"^\| ([^|]+?) \| {num} \| {ci} \| {ci} \| {num} \|$", sec, re.M):
            rows[m.group(1)] = (float(m.group(2)), (float(m.group(3)), float(m.group(4))),
                                (float(m.group(5)), float(m.group(6))), float(m.group(7)))
        for m in re.finditer(rf"^\| (eeg_cnn|eeg_feat|emg_cnn|emg_feat) \| {num} \|$", sec, re.M):
            auc[m.group(1)] = float(m.group(2))
        out[tp] = dict(rows=rows, auc=auc)
    return out


def f3(v):
    return "n/a" if v is None else f"{v:.3f}"


def fci(c):
    return "n/a" if c is None else f"[{c[0]:.3f}, {c[1]:.3f}]"


def fd(v):
    return "n/a" if v is None else f"{v:+.3f}"


def fdci(c):
    return "n/a" if c is None else f"[{c[0]:+.3f}, {c[1]:+.3f}]"


def main():
    ff = json.load(open(HERE / "fusion_final.json"))
    ex = parse_extra()
    et = json.load(open(HERE / "fusion_final_eog_test.json"))
    assert et["split"] == "test"
    et = et["results"]
    ab = json.load(open(HERE / "fusion_ablation.json"))
    L = []
    w = L.append

    w("# Final results digest\n")
    w("Built by `outputs/make_results_digest.py` from existing files only: no training, no new scoring, "
      "no test re-runs. All metrics are on the TEST split of the shared recording-level split unless "
      "stated otherwise. Fusion weights and EOG band/C were chosen on VAL only.\n")
    w("Source tags used in the tables:\n")
    w("- **[FF]** `outputs/fusion_final.json` (four-branch run; test scored once)")
    w("- **[EX]** `outputs/fusion_final_extra.md` (analysis of the same frozen predictions: subject CIs, "
      "within-movement balanced accuracy, P(Rest) AUC)")
    w("- **[ET]** `outputs/fusion_final_eog_test.json` (EOG extension; test scored once)")
    w("- **[AB]** `outputs/fusion_ablation.json` (post-hoc ablations)")
    w("- **[SP]** `splits/<task>_<paradigm>.csv` (counts only)\n")

    # ------------------------------------------------------------------ 1
    w("## 1. Final test results\n")
    w("balAcc = balanced accuracy; WM balAcc = within-movement balanced accuracy (non-Rest trials, "
      "argmax over movement classes); AUC = ROC AUC of P(Rest), Rest vs movement. CIs: 95% percentile "
      "bootstrap, B=2000, seed 42; 'rec' resamples test recordings, 'subj' resamples test subjects. "
      "Each test subject has exactly one test recording per task, so rec and subj clusters coincide and "
      "the two CIs differ only by bootstrap noise. 'n/a (not saved)' = the number was never computed in "
      "a saved file and is not computed here.\n")
    for tp in TPS:
        key = pd.read_csv(SPLITS / f"{tp}.csv")
        te = key[key["split"] == "test"]
        names = (key[["label", "class_name"]].drop_duplicates().sort_values("label")["class_name"].tolist())
        k = len(names)
        counts = te["class_name"].value_counts()
        maj = counts.max() / len(te)
        rest = "Rest" in names
        e = et[tp]
        w(f"### {tp}\n")
        w(f"Test: {len(te)} trials, {te['recording'].nunique()} recordings, {te['subject'].nunique()} subjects; "
          f"classes {', '.join(names)} [SP]. Chance: balanced accuracy 1/{k} = {1 / k:.3f}; "
          f"majority-class accuracy {maj:.3f} "
          f"({'all classes equal' if counts.nunique() == 1 else counts.idxmax()}) [SP].\n")
        if e["excluded_recordings"]:
            w(f"**Two trial sets.** Rows marked *full* use all {len(te)} test trials (6 recordings). Rows marked "
              f"*subset* use the {e['n_trials']} trials with EOG predictions ({e['n_recordings']} recordings; "
              f"excluded: {', '.join(e['excluded_recordings'])}, damaged EOG file). The 4-branch fusion is "
              f"reported on both; the full-set number is unchanged from [FF].\n")
        w("| method | trials | balAcc | 95% CI rec | 95% CI subj | macro-F1 | WM balAcc | AUC | source |")
        w("|---|---|---|---|---|---|---|---|---|")
        tag = " (full)" if e["excluded_recordings"] else ""
        for b in BRANCHES:
            r = ex[tp]["rows"][b]
            assert abs(r[0] - ff[tp]["test"][b]["balanced_accuracy"]) < 5e-4, (tp, b)
            auc = ex[tp]["auc"].get(b) if rest else None
            w(f"| {b}{tag} | {len(te)} | {f3(ff[tp]['test'][b]['balanced_accuracy'])} | {fci(r[1])} | {fci(r[2])} | "
              f"{f3(ff[tp]['test'][b]['macro_f1'])} | {f3(r[3])} | {f3(auc)} | balAcc, CI rec, macro-F1 [FF]; "
              f"CI subj, WM, AUC [EX]; CIs for macro-F1/WM/AUC n/a (not saved) |")
        if e["excluded_recordings"]:
            h = ff[tp]["test"]["hier tuned"]
            r = ex[tp]["rows"]["hier tuned"]
            w(f"| 4-branch fusion (full) | {len(te)} | {f3(h['balanced_accuracy'])} | {fci(h['balanced_accuracy_ci95'])} | "
              f"{fci(r[2])} | {f3(h['macro_f1'])} | {f3(r[3])} | n/a | [FF], CI subj and WM [EX] |")
        for m, label in [("eog_feat", "eog_feat"), ("four-branch", "4-branch fusion"), ("five-branch", "5-branch fusion")]:
            r = e["results"][m]
            c = r["ci95"]
            sub = " (subset)" if e["excluded_recordings"] else ""
            w(f"| {label}{sub} | {e['n_trials']} | {f3(r['balanced_accuracy'])} | {fci(c['recording']['balanced_accuracy'])} | "
              f"{fci(c['subject']['balanced_accuracy'])} | {f3(r['macro_f1'])} | "
              f"{f3(r['within_movement_balanced_accuracy'])} | {f3(r['rest_auc'])} | [ET] |")
        if not e["excluded_recordings"]:
            assert abs(e["results"]["four-branch"]["balanced_accuracy"]
                       - ff[tp]["test"]["hier tuned"]["balanced_accuracy"]) < 1e-12, tp
        d = e["five_minus_four"]
        w(f"\n5-branch minus 4-branch (paired, same trials) [ET]: balAcc {fd(d['point']['balanced_accuracy'])} "
          f"rec {fdci(d['ci95']['recording']['balanced_accuracy'])} subj {fdci(d['ci95']['subject']['balanced_accuracy'])}; "
          f"macro-F1 {fd(d['point']['macro_f1'])} rec {fdci(d['ci95']['recording']['macro_f1'])}; "
          f"WM balAcc {fd(d['point']['within_movement_balanced_accuracy'])} rec "
          f"{fdci(d['ci95']['recording']['within_movement_balanced_accuracy'])}; "
          f"AUC {fd(d['point']['rest_auc'])} rec {fdci(d['ci95']['recording']['rest_auc'])}.\n")
        p = ff[tp]["paired_vs_best_val_branch"]
        w(f"4-branch fusion minus val-best branch ({p['vs']}), full set, paired [FF]: {fd(p['mean'])} "
          f"rec {fdci(p['ci95'])}.\n")
        cfg = e["weights"]
        w(f"Frozen VAL weights [ET]: 4-branch movement {cfg['four-branch']['movement']}"
          + (f", rest {cfg['four-branch']['rest']}" if cfg['four-branch']['rest'] else "")
          + f"; 5-branch movement {cfg['five-branch']['movement']}"
          + (f", rest {cfg['five-branch']['rest']}" if cfg['five-branch']['rest'] else "") + ".\n")

    # ------------------------------------------------------------------ 2
    w("## 2. Ablations: where the 4-branch fusion gain comes from [AB]\n")
    w("All values: test balanced accuracy, subject-cluster 95% CIs from [AB] (paired, same resamples). "
      "Definitions (chosen here for the digest; the components are differences of saved test numbers):\n")
    w("- **Gain** = Full 4-branch fusion minus the val-best *uncalibrated* single branch.")
    w("- **Calibration** = val-best *Rest-bias-calibrated* single branch (bias tuned on VAL) minus that same "
      "uncalibrated val-best branch. This is what a Rest threshold on one branch buys.")
    w("- **Residual** = Full minus the val-best calibrated branch. This is everything the fusion adds beyond a "
      "calibrated single branch: a Rest gate taken from different branches than the movement decision "
      "(decoupling) plus mixing of several branches. **Rest-gate decoupling on its own was not ablated in any "
      "saved run**, so it cannot be separated from multi-branch mixing; the residual is an upper bound for it.")
    w("- Shares (component / Gain) are given only when the Gain CI excludes 0; otherwise 'n/a'.\n")
    w("| task | val-best branch | Gain [CI] | val-best calibrated | Calibration | Residual = Full - calibrated [CI] | "
      "share calib / residual | Full - EEG only [CI] | Full - EMG only [CI] |")
    w("|---|---|---|---|---|---|---|---|---|")
    for tp in TPS:
        a = ab[tp]
        full = a["Full"]["test_balanced_accuracy"]
        best = max(BRANCHES, key=lambda b: a[b]["val_balanced_accuracy"])
        assert best == ff[tp]["paired_vs_best_val_branch"]["vs"], tp
        gain, gci = full - a[best]["test_balanced_accuracy"], a[best]["full_minus_variant_ci95_subjects"]
        cal = [f"{b} + Rest bias" for b in BRANCHES if f"{b} + Rest bias" in a]
        if cal:
            cb = max(cal, key=lambda v: a[v]["val_balanced_accuracy"])
            calib = a[cb]["test_balanced_accuracy"] - a[best]["test_balanced_accuracy"]
            resid, rci = full - a[cb]["test_balanced_accuracy"], a[cb]["full_minus_variant_ci95_subjects"]
            cname = f"{cb} ({a[cb]['setting']})"
        else:
            cb = calib = resid = rci = None
            cname = "n/a (no Rest class)"
        if gci[0] > 0 and calib is not None:
            share = f"{calib / gain:.0%} / {resid / gain:.0%}"
        else:
            share = "n/a"
        eeg = full - a["EEG only"]["test_balanced_accuracy"]
        emg = full - a["EMG only"]["test_balanced_accuracy"]
        w(f"| {tp} | {best} | {fd(gain)} {fdci(gci)} | {cname} | {fd(calib)} | {fd(resid)} {fdci(rci)} | {share} | "
          f"{fd(eeg)} {fdci(a['EEG only']['full_minus_variant_ci95_subjects'])} | "
          f"{fd(emg)} {fdci(a['EMG only']['full_minus_variant_ci95_subjects'])} |")
    w("\nThe calibration component has no saved CI of its own (only Full - variant CIs were saved). "
      "A share above 100% (and a negative residual) means the calibrated single branch scored higher on test "
      "than the Full fusion. multigrasp_realMove: draft inputs are rounded to 4 decimals, hence 0.7071 vs 0.7072 "
      "in Section 4.\n")

    # ------------------------------------------------------------------ 3
    w("## 3. Protocol\n")
    w("**Split rule** (`code/make_shared_splits.py`, `splits/summary.json`): one shared key per task/paradigm, "
      "split by recording, never by trial. Recordings used: those with both an EEG processed file and an EMG file. "
      "Per subject, its 3 sessions are assigned to train/val/test by a permutation seeded with (42, subject). "
      "Subjects with 2 usable recordings: one to train (seeded), the other to val or test, alternating across "
      "subjects (first to val). Subjects with 1 recording: train. Test is never used for any choice.\n")
    w("**Window and trials**: 3 s from each `mrk.pos` (7500 samples at 2500 Hz); a trial is kept only if the window "
      "fits in both the EEG and EMG recording and EEG preprocessing kept it. Reaching MI drops Rest (6 classes); "
      "all other tasks keep Rest.\n")
    w("| task | train rec / subj / trials | val rec / subj / trials | test rec / subj / trials |")
    w("|---|---|---|---|")
    for tp in TPS:
        key = pd.read_csv(SPLITS / f"{tp}.csv")
        cells = []
        for s in ["train", "val", "test"]:
            g = key[key["split"] == s]
            cells.append(f"{g['recording'].nunique()} / {g['subject'].nunique()} / {len(g)}")
        w(f"| {tp} | " + " | ".join(cells) + " |")
    w("\nSource: [SP]. A subject can appear in more than one split (different sessions), so the split is "
      "recording-level (session-held-out), not subject-held-out.\n")
    w("**Preprocessing and models per branch**\n")
    w("| branch | preprocessing | model / training | seed |")
    w("|---|---|---|---|")
    w("| eeg_cnn | 60 EEG channels, 3 s window, no filter, block-average downsample x8 (312.5 Hz), per-trial "
      "per-channel z-score (`code/preprocess_dataset.py`) | LMDA-Net v1, AdamW lr 1e-3, batch 64, cosine schedule, "
      "20 epochs (`code/train.py`) | 42 |")
    w("| eeg_feat | raw continuous EEG; mu (8-13 Hz) and beta (13-30 Hz) log10 Welch power per channel (120 features); "
      "features z-scored per recording over its own trials | LogisticRegression (lbfgs, max_iter 5000), fit on train "
      "(`outputs/feature_branches.py`) | - (deterministic) |")
    w("| emg_cnn | 7 EMG channels; whole-recording 20-450 Hz Butterworth band-pass (sosfiltfilt) + 50 Hz notch + "
      "z-score over the whole recording, 3 s window, block-average x8; SMOTE on train only | LMDA-Net (TF), "
      "v2 recipe, 30 epochs, tag `final` (`~/Downloads/emg_pipeline/scripts/train.py --norm recording --bp-high 450`) | 42 |")
    w("| emg_feat | 20-450 Hz band-pass + 50 Hz notch on the continuous signal; RMS, MAV, WL, ZC per channel (28 features); "
      "features z-scored per recording | LogisticRegression (lbfgs, max_iter 5000), fit on train (variant c) | - |")
    w("| eog_feat | 4 EOG channels + hEOG = L - R, vEOG = U - D; zero-phase Butterworth band-pass (band chosen on val from "
      "0.5-10 / 0.5-20 / 0.1-30 Hz); z-score per channel over the whole recording; 36 window features (mean, std, slope, "
      "ptp, positive/negative area) | StandardScaler + LogisticRegression (class_weight balanced, C chosen on val), "
      "fit on train (`code/eog_train.py`, grid pre-registered in `code/eog_grid.md`) | 42 |")
    w("| fusion | hierarchical: P(Rest) from a Rest-weighted mix, movement classes from a renormalized movement mix | "
      "weights on a 0.1 simplex grid, two stages tuned on val (movement weights by val within-movement accuracy, "
      "then Rest weights by val balanced accuracy); ties to the most uniform weights | bootstrap seed 42 |")
    w("\n**Damaged EOG recording**: `EOG_session1_sub3_reaching_MI.mat` (a reaching MI *test* recording, 300 trials) "
      "fails to decompress (zlib error -3). A second extraction was byte-identical (same MD5), so the damage is in the "
      "source archive. It has no EOG predictions; reaching MI EOG comparisons use the remaining 1,500 test trials, and "
      "the full-set 4-branch numbers are unchanged. `EOG_session2_sub3_reaching_MI.mat` is also damaged but is in no split.\n")
    w("**Other dataset note**: `session1_sub17_twist_MI` and `session1_sub17_twist_realMove` are one continuous "
      "recording in the source data (non-overlapping trial markers); both are in train, so no evaluation trial is "
      "affected.\n")

    # ------------------------------------------------------------------ 4
    w("## 4. Original draft vs. current protocol\n")
    w("Draft = `~/Downloads/October2026_EEG_EMG_Exo_Capstone.pdf`, Tables I (RM) and II (MI); metric: accuracy. "
      "Old protocol: random trial-level 70/15/15 split (seed 42) within each task/paradigm, so trials of the same "
      "recording sit in train and test.\n")
    w("**The draft's Fusion column is not a fused classifier.** It is FusionScore = (A_EEG^2 + A_EMG^2 + A_EOG^2) / "
      "(A_EEG + A_EMG + A_EOG) of the three single-modality accuracies (draft eqs. 47-49). Recomputed from the draft's "
      "own columns:\n")
    w("| task | draft Fusion | recomputed from draft columns |")
    w("|---|---|---|")
    for tp, (e1, e2, e3, fu) in DRAFT.items():
        s = (e1 ** 2 + e2 ** 2 + e3 ** 2) / (e1 + e2 + e3)
        w(f"| {tp} | {fu:.4f} | {s:.4f} |")
    w("\nBecause it is a weighted mean of accuracies, it cannot exceed the best single modality and has no test-set "
      "counterpart in the current protocol (the 4/5-branch fusions are actual classifiers).\n")
    w("**Single-modality draft numbers traced to existing outputs**\n")
    w("| task | modality | draft | old-protocol output found | value there | current protocol (test) |")
    w("|---|---|---|---|---|---|")
    for tp, (e1, e2, e3, fu) in DRAFT.items():
        old = json.load(open(OLD_EMG / f"emg_{tp}" / "results.json"))
        cm = np.array(old["confusion_matrix"])
        ba = float(np.mean(np.diag(cm) / cm.sum(axis=1)))
        cur = ff[tp]["test"]["emg_cnn"]
        w(f"| {tp} | EMG | {e2:.4f} | `emg_pipeline/outputs/emg_{tp}/results.json` (test split of the random "
          f"split, n_test {old['n_test']}, {old['n_samples_input']} samples at {old['fs']:g} Hz = "
          f"{old['n_samples_input'] / old['fs']:g} s windows, {old['n_classes']} classes) | acc {old['test_accuracy']:.4f}; "
          f"macro-F1 {old['macro_f1']:.4f}; balAcc {ba:.3f} (derived from its saved confusion matrix) | emg_cnn acc "
          f"{cur['accuracy']:.3f}, balAcc {cur['balanced_accuracy']:.3f}, macro-F1 {cur['macro_f1']:.3f} [FF] |")
        cur = ff[tp]["test"]["eeg_cnn"]
        src = OLD_EEG_DOCX.get(tp)
        if src and abs(src[0] - e1) < 2e-4:
            found, val = f"`code/{src[1].split(',')[0]}`", f"{src[0]:.4f} ({src[1].split(', ', 1)[1]}; VALIDATION, not test)"
        elif src:
            found, val = f"`code/{src[1].split(',')[0]}` (does not match)", f"{src[0]:.4f} ({src[1].split(', ', 1)[1]})"
        else:
            found, val = "not found", "-"
        w(f"| {tp} | EEG | {e1:.4f} | {found} | {val} | eeg_cnn acc {cur['accuracy']:.3f}, balAcc "
          f"{cur['balanced_accuracy']:.3f}, macro-F1 {cur['macro_f1']:.3f} [FF] |")
        w(f"| {tp} | EOG | {e3:.4f} | not found | - | eog_feat balAcc {f3(et[tp]['results']['eog_feat']['balanced_accuracy'])}"
          f"{' (subset)' if et[tp]['excluded_recordings'] else ''}; accuracy n/a (not saved) [ET] |")
    w("\nNotes on comparability (facts, no estimates):")
    w("- Old EMG runs: random trial-level split, 4 s windows, reaching MI with 7 classes (Rest kept); the current "
      "protocol uses 3 s windows, recording-level split, reaching MI with 6 classes. The old reaching MI EMG model "
      "predicts Rest for nearly all trials (accuracy 0.500 equals the Rest share).")
    w("- Old EEG numbers that could be traced are best *validation* accuracies with the checkpoint selected on that "
      "same validation set; no old-protocol EEG *test* number was found.")
    w("- Accuracy is inflated by the Rest majority (about 50% of trials in all tasks except reaching MI); balanced "
      "accuracy is the primary metric in the current protocol.\n")

    # ------------------------------------------------------------------ missing
    w("## Not found / not available\n")
    w("- Draft EEG accuracies for reaching RM (0.5052), reaching MI (0.5204), twist MI (0.5981): no source output found. "
      "Draft multigrasp MI EEG 0.6313 does not match the only old report found (best val 0.6025). The only literal "
      "0.5204 found is the epoch-1 validation accuracy in the multigrasp MI report (a different task); not treated as a source.")
    w("- Draft EOG accuracies (all six): no old-protocol EOG output found anywhere searched (`~/Projects/EEG_Capstone`, "
      "`~/eeg_capstone`, `~/Downloads/emg_pipeline`, `~/Documents`).")
    w("- Old-protocol test numbers for EEG: none saved (the twist realMove report states the test evaluation was not run).")
    w("- Current protocol: accuracy (plain) for eog_feat and the 5-branch fusion was not saved; CIs for macro-F1, "
      "within-movement balanced accuracy and P(Rest) AUC of the four original branches were not saved.")
    w("- Reaching MI: the four original branches on the 1,500-trial subset were not scored (only the 4-branch fusion "
      "was recomputed on it).")
    w("- An isolated ablation of Rest-gate decoupling (same branch mix for Rest and movement vs. separate) was never run.")

    (HERE / "final_results_digest.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
