#!/bin/zsh
cd ~/Downloads/emg_pipeline/scripts
L=~/Projects/EEG_Capstone/outputs/logs
COMMON="--data-dir ../data/EMG_ConvertedData --task twist --paradigm realMove --split-key --norm recording --no-test --epochs 30 --seed 42 --no-mixed-precision"
echo "v2 start $(date)"
../venv/bin/python train.py ${=COMMON} --tag v2 > $L/emg_twist_realMove_v2.log 2>&1
echo "v2 exit $? $(date)"
../venv/bin/python train.py ${=COMMON} --tag v2b --bp-high 140 > $L/emg_twist_realMove_v2b.log 2>&1
echo "v2b exit $? $(date)"
