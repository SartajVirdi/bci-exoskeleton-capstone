import torch

from lmda import ChannelAttention
from benchmark import BenchmarkNetwork

x = torch.randn(4,60,937)

ca = ChannelAttention()

net = BenchmarkNetwork()

x = ca(x)

print("After attention :",x.shape)

x = net(x)

print("Benchmark output:",x.shape)
