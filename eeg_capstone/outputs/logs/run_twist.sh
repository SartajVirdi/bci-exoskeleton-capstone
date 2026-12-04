#!/bin/bash
# Full twist runs with the shared split key, sequential.
LOGS=~/Projects/EEG_Capstone/outputs/logs
for p in MI realMove; do
  echo "== EEG twist $p start $(date)"
  (cd ~/Projects/EEG_Capstone/code && venv/bin/python train.py --task twist --paradigm $p --split-key --epochs 40 --seed 42 > $LOGS/eeg_twist_$p.log 2>&1)
  echo "== EEG twist $p exit=$? $(date)"
done
for p in MI realMove; do
  echo "== EMG twist $p start $(date)"
  (cd ~/Downloads/emg_pipeline/scripts && ../venv/bin/python train.py --data-dir ../data/EMG_ConvertedData --task twist --paradigm $p --split-key --epochs 20 --seed 42 --no-mixed-precision > $LOGS/emg_twist_$p.log 2>&1)
  echo "== EMG twist $p exit=$? $(date)"
done
echo "== ALL DONE $(date)"
