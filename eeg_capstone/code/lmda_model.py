import torch
import torch.nn as nn

from lmda import ChannelAttention
from benchmark import BenchmarkNetwork


class LMDANet(nn.Module):

    def __init__(
        self,
        channels=60,
        classes=4
    ):
        super().__init__()

        #################################################
        # Channel Attention
        #################################################

        self.channel_attention = ChannelAttention(
            channels=channels,
            D=9
        )

        #################################################
        # Benchmark Network
        #################################################

        self.backbone = BenchmarkNetwork(
            channels=channels
        )

        #################################################
        # Pooling
        #################################################

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        #################################################
        # Dropout
        #################################################

        self.dropout = nn.Dropout(0.65)

        #################################################
        # Classifier
        #################################################

        self.classifier = nn.Linear(
            9,
            classes
        )

    def forward(self, x):

        x = self.channel_attention(x)

        x = self.backbone(x)

        x = self.pool(x)

        x = x.flatten(1)

        x = self.dropout(x)

        x = self.classifier(x)

        return x
