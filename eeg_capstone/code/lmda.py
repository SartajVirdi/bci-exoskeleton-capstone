import torch
import torch.nn as nn


class ChannelAttention(nn.Module):
    """
    LMDA Channel Projection

    Input:
        (B, C, T)

    Output:
        (B, D, C, T)
    """

    def __init__(self, channels=60, D=9):
        super().__init__()

        self.channel_weight = nn.Parameter(
            torch.randn(D, 1, channels),
            requires_grad=True
        )

        nn.init.xavier_uniform_(self.channel_weight)

    def forward(self, x):
        x = x.unsqueeze(1)

        x = torch.einsum(
            "bdcw,hdc->bhcw",
            x,
            self.channel_weight
        )

        return x
