#!/bin/zsh
# usage: make_fusion_sandbox.sh <root> <mode: frozen|noref>
# <root>/fusion/ = verbatim copies of the 5 fusion scripts (HERE), <root>/fusion/preds/ = links,
# <root>/splits -> shared split key (SPLITS = HERE.parent / "splits").
set -e
P=~/Projects/EEG_Capstone
R=$1; MODE=$2
mkdir -p $R/fusion/preds
ln -sfn $P/splits $R/splits
for s in fusion_final.py fusion_final_extra.py fusion_final_eog.py fusion_final_eog_test.py fusion_ablation.py; do
  cp -p $P/outputs/$s $R/fusion/$s
done
for tp in twist_MI twist_realMove multigrasp_MI multigrasp_realMove reaching_MI reaching_realMove; do
  for suf in "" "_val"; do
    for b in eeg eegfeat eogfeat; do ln -sfn $P/outputs/preds/${b}_${tp}${suf}.npz $R/fusion/preds/${b}_${tp}${suf}.npz; done
    if [[ $MODE == frozen ]]; then
      ln -sfn $P/outputs/preds/emg_${tp}_final${suf}.npz $R/fusion/preds/emg_${tp}_final${suf}.npz
      ln -sfn $P/outputs/preds/emgfeat_${tp}${suf}.npz   $R/fusion/preds/emgfeat_${tp}${suf}.npz
    else
      ln -sfn $P/outputs/emg_noref/cnn_sandbox/outputs/preds/emg_${tp}_noref${suf}.npz $R/fusion/preds/emg_${tp}_final${suf}.npz
      ln -sfn $P/outputs/emg_noref/preds/emgfeat_${tp}_noref${suf}.npz               $R/fusion/preds/emgfeat_${tp}${suf}.npz
    fi
  done
done
