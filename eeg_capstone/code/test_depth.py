import torch

from lmda import ChannelAttention
from lmda import TemporalBlock
from lmda import DepthAttention

x = torch.randn(8,60,937)

ca = ChannelAttention()
tb = TemporalBlock()
da = DepthAttention()

x = ca(x)
print("Channel :", x.shape)

x = tb(x)
print("Temporal:", x.shape)

x = da(x)
print("Depth   :", x.shape)
