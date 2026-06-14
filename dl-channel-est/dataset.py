"""Generate OFDM channel estimation dataset for CNN training."""

from __future__ import annotations

import numpy as np
import torch
from torch.utils.data import Dataset


def generate_ofdm_grid(n_fft: int = 64, n_pilots: int = 16, snr_db: float = 10.0, seed: int | None = None):
    rng = np.random.default_rng(seed)
    pilot_idx = np.linspace(0, n_fft - 1, n_pilots, dtype=int)
    h_true = (rng.normal(size=n_fft) + 1j * rng.normal(size=n_fft)) / np.sqrt(2)
    tx_pilots = (2 * rng.integers(0, 2, n_pilots) - 1).astype(complex)
    snr = 10 ** (snr_db / 10.0)
    noise = np.sqrt(1.0 / (2 * snr)) * (rng.normal(size=n_pilots) + 1j * rng.normal(size=n_pilots))
    rx_pilots = h_true[pilot_idx] * tx_pilots + noise
    h_ls_pilots = rx_pilots / tx_pilots
    return h_true, h_ls_pilots, pilot_idx, rx_pilots, tx_pilots


class ChannelEstDataset(Dataset):
    """Input: LS pilot estimates (2 x n_pilots). Target: full channel (2 x n_fft)."""

    def __init__(self, n_samples: int = 2000, n_fft: int = 64, n_pilots: int = 16):
        self.n_fft = n_fft
        self.n_pilots = n_pilots
        self.inputs = []
        self.targets = []
        rng = np.random.default_rng(0)
        for i in range(n_samples):
            snr = float(rng.uniform(0, 20))
            h_true, h_ls, pilot_idx, _, _ = generate_ofdm_grid(n_fft, n_pilots, snr, seed=i)
            ls_full = np.zeros(n_fft, dtype=complex)
            ls_full[pilot_idx] = h_ls
            inp = np.stack([ls_full.real, ls_full.imag], axis=0).astype(np.float32)
            tgt = np.stack([h_true.real, h_true.imag], axis=0).astype(np.float32)
            self.inputs.append(inp)
            self.targets.append(tgt)

    def __len__(self) -> int:
        return len(self.inputs)

    def __getitem__(self, idx: int):
        return torch.from_numpy(self.inputs[idx]), torch.from_numpy(self.targets[idx])
