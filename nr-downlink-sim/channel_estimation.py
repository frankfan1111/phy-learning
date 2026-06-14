"""Channel estimation: LS and MMSE."""

from __future__ import annotations

import numpy as np


def ls_estimate(rx_pilots: np.ndarray, tx_pilots: np.ndarray) -> np.ndarray:
    """Least-squares channel estimate at pilot positions."""
    return rx_pilots / (tx_pilots + 1e-12)


def mmse_estimate(
    rx_pilots: np.ndarray,
    tx_pilots: np.ndarray,
    snr_linear: float,
) -> np.ndarray:
    """Simplified MMSE: H_mmse = H_ls * SNR / (SNR + 1)."""
    h_ls = ls_estimate(rx_pilots, tx_pilots)
    return h_ls * snr_linear / (snr_linear + 1.0)


def interpolate_freq(h_pilots: np.ndarray, pilot_idx: np.ndarray, n_fft: int) -> np.ndarray:
    """Linear interpolation of channel across subcarriers."""
    all_idx = np.arange(n_fft)
    h_real = np.interp(all_idx, pilot_idx, h_pilots.real)
    h_imag = np.interp(all_idx, pilot_idx, h_pilots.imag)
    return h_real + 1j * h_imag
