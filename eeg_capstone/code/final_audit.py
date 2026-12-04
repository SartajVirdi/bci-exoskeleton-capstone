import os
import numpy as np
import torch
from collections import Counter
from sklearn.model_selection import train_test_split

from eeg_dataset import EEGTorchDataset
from lmda_model import LMDANet

print("="*80)
print("EEG COMPLETE AUDIT")
print("="*80)

ROOT="../data/processed"

##############################################################################
# FILE AUDIT
##############################################################################

print("\nFILE AUDIT\n")

global_counter=Counter()

all_shapes=set()
all_labels=set()

total_nan=0
total_inf=0

for f in sorted(os.listdir(ROOT)):

    if not (f.endswith(".npz")
            and "reaching" in f
            and "realMove" in f):
        continue

    d=np.load(os.path.join(ROOT,f))

    X=d["X"]
    y=d["y"]

    labels=np.unique(y)

    all_labels.update(labels.tolist())

    global_counter.update(y.tolist())

    all_shapes.add(tuple(X.shape[1:]))

    nan=np.isnan(X).sum()
    inf=np.isinf(X).sum()

    total_nan+=nan
    total_inf+=inf

    print(f"{f}")
    print(f" shape={X.shape}")
    print(f" labels={labels}")
    print(f" nan={nan} inf={inf}")
    print()

##############################################################################
# GLOBAL DATASET
##############################################################################

print("="*80)
print("GLOBAL DATASET")
print("="*80)

dataset=EEGTorchDataset(
    ROOT,
    task="reaching",
    paradigm="realMove"
)

print("Total trials:",len(dataset))
print("Unique labels:",sorted(all_labels))
print()

for k in sorted(global_counter):
    print(f"Class {k}: {global_counter[k]}")

print()

print("Input shapes:",all_shapes)
print("NaNs:",total_nan)
print("Infs:",total_inf)

##############################################################################
# SPLIT CHECK
##############################################################################

print("\n"+"="*80)
print("SPLIT CHECK")
print("="*80)

split=np.load("../data/splits_reaching_realMove.npz")

for name in ["train","val","test"]:

    counter=Counter()

    for idx in split[name]:
        _,lab=dataset[int(idx)]
        counter[int(lab)]+=1

    print(f"\n{name.upper()}")

    for k in sorted(counter):
        print(f"{k}: {counter[k]}")

##############################################################################
# MODEL CHECK
##############################################################################

print("\n"+"="*80)
print("MODEL CHECK")
print("="*80)

model=LMDANet(
    channels=60,
    classes=4
)

dummy=torch.randn(2,60,937)

out=model(dummy)

print("Model output:",out.shape)

##############################################################################
# LOSS CHECK
##############################################################################

print("\n"+"="*80)
print("LOSS CHECK")
print("="*80)

criterion=torch.nn.CrossEntropyLoss()

for cls in sorted(all_labels):

    try:

        x=torch.randn(1,60,937)

        out=model(x)

        y=torch.tensor([cls])

        loss=criterion(out,y)

        print(f"Class {cls}: PASS")

    except Exception as e:

        print(f"Class {cls}: FAIL")
        print(e)

##############################################################################
# FINAL REPORT
##############################################################################

print("\n"+"="*80)
print("FINAL REPORT")
print("="*80)

print(f"Dataset classes : {len(all_labels)}")
print(f"Model outputs   : {out.shape[1]}")

if len(all_labels)!=out.shape[1]:
    print("\n❌ CLASS MISMATCH DETECTED")
else:
    print("\n✅ Number of classes matches")

if total_nan==0:
    print("✅ No NaNs")
else:
    print("❌ NaNs found")

if total_inf==0:
    print("✅ No Infs")
else:
    print("❌ Infs found")

print("\nAUDIT COMPLETE")
