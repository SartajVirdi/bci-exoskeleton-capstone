#!/bin/zsh
L=~/Projects/EEG_Capstone/outputs/logs
cd ~/Projects/EEG_Capstone/code
echo "a start $(date)"
venv/bin/python train.py --task twist --paradigm realMove --split-key --norm recording --tag v2 --no-test --epochs 20 --seed 42 > $L/eeg_twist_realMove_v2.log 2>&1
echo "a exit $? $(date)"
venv/bin/python train.py --task twist --paradigm MI --split-key --norm recording --tag v2 --no-test --epochs 20 --seed 42 > $L/eeg_twist_MI_v2.log 2>&1
echo "b exit $? $(date)"
cd ~/Downloads/emg_pipeline/scripts
../venv/bin/python train.py --data-dir ../data/EMG_ConvertedData --task twist --paradigm realMove --split-key --norm recording --tag v2s43 --no-test --epochs 30 --seed 43 --no-mixed-precision > $L/emg_twist_realMove_v2s43.log 2>&1
echo "c exit $? $(date)"
