#!/bin/zsh
# Step 5 full run. Launch: nohup caffeinate -i outputs/logs/run_final.sh > outputs/logs/run_final.log 2>&1 &
# Jobs run sequentially; a failed job is logged and the queue continues.
P=~/Projects/EEG_Capstone
L=$P/outputs/logs
EMG=~/Downloads/emg_pipeline/scripts

# 1. Feature branches (all 6 task/paradigms; val + test probs)
cd $P/outputs
echo "features start $(date)"
../code/venv/bin/python feature_branches.py > $L/final_features.log 2>&1
echo "features exit $? $(date)"

# 2. EEG CNN v1, 20 epochs (all 6; old 40-epoch twist files renamed *_e40)
cd $P/code
for tp in "twist MI" "twist realMove" "multigrasp MI" "multigrasp realMove" "reaching MI" "reaching realMove"; do
  set -- ${=tp}
  echo "eeg $1 $2 start $(date)"
  venv/bin/python train.py --task $1 --paradigm $2 --split-key --epochs 20 --seed 42 > $L/eeg_$1_$2.log 2>&1
  echo "eeg $1 $2 train exit $? $(date)"
  venv/bin/python export_val_preds_eeg.py --task $1 --paradigm $2 >> $L/eeg_$1_$2.log 2>&1
  echo "eeg $1 $2 export exit $? $(date)"
done

# 3. EMG CNN v2 recipe, 30 epochs, tag "final" (all 6)
cd $EMG
for tp in "twist MI" "twist realMove" "multigrasp MI" "multigrasp realMove" "reaching MI" "reaching realMove"; do
  set -- ${=tp}
  echo "emg $1 $2 start $(date)"
  ../venv/bin/python train.py --data-dir ../data/EMG_ConvertedData --task $1 --paradigm $2 \
    --split-key --norm recording --bp-high 450 --tag final --epochs 30 --seed 42 \
    --no-mixed-precision > $L/emg_$1_$2_final.log 2>&1
  echo "emg $1 $2 exit $? $(date)"
done
echo "ALL DONE $(date)"
