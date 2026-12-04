import torch

from lmda_model import LMDANet

model = LMDANet()

x = torch.randn(16, 60, 937)

y = model(x)

print("Input :", x.shape)
print("Output:", y.shape)

total = sum(p.numel() for p in model.parameters())

print()

print("Total parameters:", total)
