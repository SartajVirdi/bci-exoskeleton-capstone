import torch
from lmda_model import LMDANet

model = LMDANet()

x = torch.randn(64,60,937)

y = model(x)

print("Input :",x.shape)
print("Output:",y.shape)

print(model)
