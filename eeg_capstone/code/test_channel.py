import torch

from lmda import ChannelAttention


x = torch.randn(32,60,937)

layer = ChannelAttention()

y = layer(x)

print("Input :",x.shape)
print("Output:",y.shape)
