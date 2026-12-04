import torch
from lmda_model import LMDANet

model = LMDANet(channels=60, classes=4)

x = torch.randn(2, 60, 937)

out = model(x)

print("Output shape:", out.shape)
