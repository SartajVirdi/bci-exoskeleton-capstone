#!/bin/zsh
L=~/Projects/EEG_Capstone/outputs/logs
cd ~/Projects/EEG_Capstone/code
for tp in "twist MI" "twist realMove" "multigrasp MI" "multigrasp realMove" "reaching MI" "reaching realMove"; do
  set -- ${=tp}
  echo "eog $1 $2 start $(date)"
  venv/bin/python eog_train.py --task $1 --paradigm $2 --split-key --no-test --seed 42 > $L/eog_$1_$2.log 2>&1
  echo "eog $1 $2 exit $? $(date)"
done
echo "ALL DONE $(date)"
