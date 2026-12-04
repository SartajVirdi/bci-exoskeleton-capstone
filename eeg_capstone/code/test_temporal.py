import torch

from lmda import ChannelAttention
from lmda import TemporalBlock

x = torch.randn(16,60,937)

ca = ChannelAttention()
tb = TemporalBlock()

x = ca(x)

print("After Channel Attention :", x.shape)

x = tb(x)

print("After Temporal Block    :", x.shape)
