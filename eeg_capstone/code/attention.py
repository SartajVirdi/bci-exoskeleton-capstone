import torch
import torch.nn as nn


class DepthAttention(nn.Module):

    def __init__(self, channels=24):

        super().__init__()

        self.pool = nn.AdaptiveAvgPool2d((1, None))

        self.conv = nn.Conv1d(
            1,
            1,
            kernel_size=7,
            padding=3,
            bias=False
        )

        self.softmax = nn.Softmax(dim=-1)

    def forward(self, x):

        # x = (B,24,C,T)

        B, F, C, T = x.shape

        w = self.pool(x)

        w = w.mean(dim=1)

        w = self.conv(w)

        w = self.softmax(w)

        w = w.unsqueeze(1)

        return x * w
