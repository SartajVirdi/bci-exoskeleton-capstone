"""
lmda_net.py
LMDA-Net-based unimodal architecture for EMG, following paper spec:

  Input (n_trials, n_channels=7, n_samples) -> reshape to 3D
    -> Channel Attention (12 basis vectors, sigmoid)
    -> Depth Attention (lightweight conv attention)
    -> 3x Conv3D (24, 16, 8 filters, GELU + BatchNorm)
    -> Adaptive Temporal Average Pooling
    -> Flatten
    -> Dense(128) + dropout(0.4)
    -> Dense(64)  + dropout(0.3)
    -> Dense(n_classes) softmax    (dropout 0.2 before output)

Implemented in TensorFlow/Keras (paper says "TensorFlow and the Keras API").
"""

import tensorflow as tf
from tensorflow.keras import layers, Model


# ---------------------------------------------------------------------------
# Channel Attention: 12 basis vectors that learn per-channel importance
# ---------------------------------------------------------------------------
class ChannelAttention(layers.Layer):
    def __init__(self, n_basis=12, **kwargs):
        super().__init__(**kwargs)
        self.n_basis = n_basis

    def build(self, input_shape):
        # input_shape: (batch, depth=1, channels, samples, features=1)
        # We apply attention along the 'channels' axis (axis=2)
        n_channels = input_shape[2]
        # 12 basis vectors each of length = n_channels
        self.basis = self.add_weight(
            name="basis",
            shape=(self.n_basis, n_channels),
            initializer="glorot_uniform",
            trainable=True,
        )
        # Learnable weights for combining the 12 basis activations
        self.combine = self.add_weight(
            name="combine",
            shape=(self.n_basis,),
            initializer="ones",
            trainable=True,
        )
        super().build(input_shape)

    def call(self, inputs):
        # Reduce over depth + temporal + feature dims -> (B, C)
        pooled = tf.reduce_mean(inputs, axis=[1, 3, 4])  # (B, C)

        # Score each basis against pooled channel activations: (B, C) @ (C, n_basis) -> (B, n_basis)
        scores = tf.matmul(pooled, tf.transpose(self.basis))
        # Reweight each basis, then project back to channel space
        weighted = scores * self.combine                                # (B, n_basis)
        attn_logits = tf.matmul(weighted, self.basis)                   # (B, C)
        attn = tf.sigmoid(attn_logits)                                  # (B, C)

        # Broadcast to (B, 1, C, 1, 1) and multiply
        attn = tf.reshape(attn, [-1, 1, tf.shape(attn)[-1], 1, 1])
        return inputs * attn


# ---------------------------------------------------------------------------
# Depth Attention: lightweight conv attention over (depth, channel) plane
# ---------------------------------------------------------------------------
class DepthAttention(layers.Layer):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def build(self, input_shape):
        # Small 1x1x1 conv to produce attention map
        self.conv = layers.Conv3D(1, kernel_size=(1, 1, 7), padding="same",
                                  activation="sigmoid", name="depth_attn_conv")
        super().build(input_shape)

    def call(self, inputs):
        attn = self.conv(inputs)  # (B, D, C, S, 1)
        return inputs * attn


# ---------------------------------------------------------------------------
# Main model
# ---------------------------------------------------------------------------
def build_lmda_net(n_channels=7, n_samples=312, n_classes=4,
                   n_basis=12, dropout_rates=(0.4, 0.3, 0.2),
                   dense_units=(128, 64), conv_filters=(24, 16, 8),
                   name="lmda_emg"):
    """
    Build single-modality LMDA-Net for EMG.

    Args:
        n_channels : 7 EMG channels
        n_samples  : temporal samples after downsampling (e.g. 2500/8 = 312 for 1-sec window;
                     4 sec trial -> 2500*4/8 = 1250)
        n_classes  : 4 multigrasp / 3 twist / 7 reaching
    """
    inp = layers.Input(shape=(n_channels, n_samples), name="emg_input")

    # Reshape (B, C, S) -> (B, 1, C, S, 1) for Conv3D: (depth=1, channel, sample, feature=1)
    x = layers.Reshape((1, n_channels, n_samples, 1))(inp)

    # Channel attention
    x = ChannelAttention(n_basis=n_basis, name="channel_attention")(x)

    # Depth attention
    x = DepthAttention(name="depth_attention")(x)

    # Three Conv3D blocks
    for i, f in enumerate(conv_filters):
        x = layers.Conv3D(
            filters=f,
            kernel_size=(1, 1, 7) if i == 0 else (1, 3, 5),
            padding="same",
            name=f"conv3d_{i+1}",
        )(x)
        x = layers.BatchNormalization(name=f"bn_{i+1}")(x)
        x = layers.Activation("gelu", name=f"gelu_{i+1}")(x)
        # Temporal pooling progressively
        if i < len(conv_filters) - 1:
            x = layers.AveragePooling3D(pool_size=(1, 1, 2), name=f"pool_{i+1}")(x)

    # Adaptive temporal pool -> collapse time to a fixed size
    x = layers.GlobalAveragePooling3D(name="global_pool")(x)

    # Dense head with progressive dropout + conditional residual
    x = layers.Dropout(dropout_rates[0], name="drop_1")(x)
    h1 = layers.Dense(dense_units[0], activation="gelu", name="dense_1")(x)

    h1 = layers.Dropout(dropout_rates[1], name="drop_2")(h1)
    h2 = layers.Dense(dense_units[1], activation="gelu", name="dense_2")(h1)

    # Conditional residual: add projection of h1 to h2 if units match
    if dense_units[0] == dense_units[1]:
        h2 = layers.Add(name="residual")([h1, h2])

    h2 = layers.Dropout(dropout_rates[2], name="drop_3")(h2)
    out = layers.Dense(n_classes, activation="softmax", name="classifier")(h2)

    return Model(inp, out, name=name)


if __name__ == "__main__":
    model = build_lmda_net(n_channels=7, n_samples=1250, n_classes=4)
    model.summary()
    # Smoke test
    import numpy as np
    x = np.random.randn(2, 7, 1250).astype("float32")
    y = model(x)
    print(f"Output shape: {y.shape}")
