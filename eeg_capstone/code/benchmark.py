import torch
import torch.nn as nn

from attention import DepthAttention


class BenchmarkNetwork(nn.Module):

    def __init__(self, channels=60):

        super().__init__()

        ####################################################
        # Temporal Separable Convolution
        ####################################################

        self.temporal = nn.Sequential(

            # Pointwise Convolution
            nn.Conv2d(
                in_channels=9,
                out_channels=24,
                kernel_size=(1, 1),
                bias=False
            ),

            nn.BatchNorm2d(24),

            # Depthwise Temporal Convolution
            nn.Conv2d(
                in_channels=24,
                out_channels=24,
                kernel_size=(1, 75),
                groups=24,
                bias=False
            ),

            nn.BatchNorm2d(24),

            nn.GELU()
        )

        ####################################################
        # Depth Attention
        ####################################################

        self.depth_attention = DepthAttention(24)

        ####################################################
        # Spatial Separable Convolution
        ####################################################

        self.spatial = nn.Sequential(

            # Pointwise Convolution
            nn.Conv2d(
                in_channels=24,
                out_channels=9,
                kernel_size=(1, 1),
                bias=False
            ),

            nn.BatchNorm2d(9),

            # Depthwise Spatial Convolution
            nn.Conv2d(
                in_channels=9,
                out_channels=9,
                kernel_size=(channels, 1),
                groups=9,
                bias=False
            ),

            nn.BatchNorm2d(9),

            nn.GELU()
        )

    def forward(self, x):

        x = self.temporal(x)

        x = self.depth_attention(x)

        x = self.spatial(x)

        return x
