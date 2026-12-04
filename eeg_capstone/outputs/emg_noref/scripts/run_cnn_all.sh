#!/bin/zsh
# Sequential noref EMG CNN runs, same order as outputs/logs/run_final.sh.
cd ~/Projects/EEG_Capstone/outputs/emg_noref/scripts
L=../logs
for tp in "twist MI" "twist realMove" "multigrasp MI" "multigrasp realMove" "reaching MI" "reaching realMove"; do
  set -- ${=tp}
  echo "emg_noref $1 $2 start $(date)"
  ~/Downloads/emg_pipeline/venv/bin/python emgcnn_noref.py --task $1 --paradigm $2 > $L/emgcnn_$1_$2_noref.log 2>&1
  echo "emg_noref $1 $2 exit $? $(date)"
done
echo "ALL DONE $(date)"
