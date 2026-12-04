#!/bin/zsh
# Re-run the frozen fusion chain UNCHANGED (verbatim copies) on the noref EMG predictions.
# Sandbox: outputs/emg_noref/fusion_sandbox/fusion/ (HERE), preds/ links:
#   eeg, eegfeat, eogfeat         -> frozen outputs/preds (unchanged branches)
#   emg_<tp>_final{_val,}.npz     -> cnn_sandbox/outputs/preds/emg_<tp>_noref{_val,}.npz
#   emgfeat_<tp>{_val,}.npz       -> outputs/emg_noref/preds/emgfeat_<tp>_noref{_val,}.npz
# Outputs are then copied to outputs/emg_noref/ with a "_noref" suffix.
set -e
B=~/Projects/EEG_Capstone/outputs/emg_noref
PY=~/Projects/EEG_Capstone/code/venv/bin/python
$B/scripts/make_fusion_sandbox.sh $B/fusion_sandbox noref
cd $B/fusion_sandbox/fusion
for s in fusion_final.py fusion_final_extra.py fusion_final_eog.py fusion_final_eog_test.py fusion_ablation.py; do
  cmp -s $s ~/Projects/EEG_Capstone/outputs/$s || { echo "script differs: $s"; exit 1; }
  echo "run $s $(date)"
  $PY $s > $B/logs/$s.log 2>&1
done
for f in fusion_final.json fusion_final_table.md fusion_final_extra.md fusion_final_eog.json fusion_final_eog.md \
         fusion_final_eog_test.json fusion_final_eog_test.md fusion_ablation.md fusion_ablation.json; do
  cp -p $f $B/${f%.*}_noref.${f##*.}
done
echo "fusion done $(date)"
