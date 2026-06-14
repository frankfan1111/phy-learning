"""Equalization: ZF and MMSE."""

from __future__ import annotations

import numpy as np


def zf_equalize(rx_symbols: np.ndarray, channel: np.ndarray) -> np.ndarray:
    return rx_symbols / (channel + 1e-12)


def mmse_equalize(rx_symbols: np.ndarray, channel: np.ndarray, snr_linear: float) -> np.ndarray:
    w = np.conj(channel) / (np.abs(channel) ** 2 + 1.0 / snr_linear)
    return rx_symbols * w


def mimo_zf_detect(y: np.ndarray, h: np.ndarray) -> np.ndarray:
    """2x2 MIMO ZF: s_hat = (H^H H)^{-1} H^H y."""
    hh = h.conj().T @ h
    return np.linalg.inv(hh) @ h.conj().T @ y
