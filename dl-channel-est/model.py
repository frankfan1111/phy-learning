"""Simple 1D CNN for OFDM channel estimation."""

from __future__ import annotations

import torch
import torch.nn as nn


class ChannelEstCNN(nn.Module):
    def __init__(self, n_fft: int = 64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(2, 32, kernel_size=5, padding=2),
            nn.ReLU(),
            nn.Conv1d(32, 32, kernel_size=5, padding=2),
            nn.ReLU(),
            nn.Conv1d(32, 2, kernel_size=5, padding=2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)
