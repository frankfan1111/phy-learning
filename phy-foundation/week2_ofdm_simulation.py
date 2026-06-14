#!/usr/bin/env python3
"""Week 2: OFDM modulation/demodulation with CP and FFT."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def fft(x: np.ndarray) -> np.ndarray:
    """Simple radix-2 FFT (for educational comparison with np.fft)."""
    n = len(x)
    if n <= 1:
        return x
    if n & (n - 1):
        return np.fft.fft(x)
    even = fft(x[0::2])
    odd = fft(x[1::2])
    k = np.exp(-2j * np.pi * np.arange(n // 2) / n)
    return np.concatenate([even + k * odd, even - k * odd])


def ifft(x: np.ndarray) -> np.ndarray:
    n = len(x)
    return np.conj(fft(np.conj(x))) / n


def ofdm_modulate(
    freq_symbols: np.ndarray,
    cp_len: int,
) -> np.ndarray:
    """OFDM modulator: IFFT + cyclic prefix."""
    time_signal = ifft(freq_symbols)
    cp = time_signal[-cp_len:]
    return np.concatenate([cp, time_signal])


def ofdm_demodulate(
    rx_signal: np.ndarray,
    cp_len: int,
    n_fft: int,
) -> np.ndarray:
    """Remove CP and FFT."""
    symbol = rx_signal[cp_len : cp_len + n_fft]
    return fft(symbol)


def add_multipath_channel(signal: np.ndarray, taps: np.ndarray) -> np.ndarray:
    return np.convolve(signal, taps, mode="same")


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 2 OFDM simulation")
    parser.add_argument("--n-fft", type=int, default=64)
    parser.add_argument("--cp-len", type=int, default=16)
    parser.add_argument("--output", type=Path, default=Path("outputs/week2_ofdm_spectrum.png"))
    args = parser.parse_args()

    n_fft = args.n_fft
    cp_len = args.cp_len
    rng = np.random.default_rng(0)

    # QPSK on subcarriers (DC null)
    data = rng.integers(0, 4, n_fft)
    qpsk_map = np.exp(1j * (np.pi / 4 + data * np.pi / 2))
    qpsk_map[0] = 0  # null DC

    tx = ofdm_modulate(qpsk_map, cp_len)

    # Multipath: [main, echo]
    channel = np.array([1.0, 0.5 * np.exp(-1j * np.pi / 4)])
    rx_no_cp = add_multipath_channel(tx[cp_len : cp_len + n_fft], channel)
    rx_with_cp = add_multipath_channel(tx, channel)

    rx_no_cp_freq = fft(rx_no_cp)
    rx_with_cp_freq = ofdm_demodulate(rx_with_cp, cp_len, n_fft)

    args.output.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].plot(np.abs(tx), label="TX |time|")
    axes[0, 0].axvline(cp_len, color="r", linestyle="--", label="CP|data boundary")
    axes[0, 0].set_title("OFDM time domain (with CP)")
    axes[0, 0].legend()
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].stem(np.arange(n_fft), np.abs(qpsk_map), basefmt=" ")
    axes[0, 1].set_title("TX subcarrier magnitude")
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].stem(np.arange(n_fft), np.abs(rx_no_cp_freq), basefmt=" ", linefmt="C1-", markerfmt="C1o")
    axes[1, 0].set_title("RX without CP (ISI degrades subcarriers)")
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].stem(np.arange(n_fft), np.abs(rx_with_cp_freq), basefmt=" ", linefmt="C2-", markerfmt="C2o")
    axes[1, 1].set_title("RX with CP (one-tap equalization per subcarrier)")
    axes[1, 1].grid(alpha=0.3)

    plt.suptitle(f"OFDM n_fft={n_fft}, CP={cp_len}: CP converts linear conv to circular conv")
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Saved plot to {args.output}")
    print("CP copies tail of symbol to prefix -> circular convolution -> no ISI between subcarriers.")


if __name__ == "__main__":
    main()
