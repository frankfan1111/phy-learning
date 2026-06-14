#!/usr/bin/env python3
"""Week 3: Single-carrier QPSK transceiver with CFO and timing error."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def rrc_filter(sps: int, span: int, beta: float = 0.35) -> np.ndarray:
    """Root raised cosine pulse (discrete approximation)."""
    t = np.arange(-span * sps // 2, span * sps // 2 + 1) / sps
    h = np.sinc(t) * np.cos(np.pi * beta * t) / (1 - (2 * beta * t) ** 2 + 1e-12)
    h /= np.sqrt(np.sum(h ** 2))
    return h


def qpsk_mod(bits: np.ndarray) -> np.ndarray:
    bits = bits.reshape(-1, 2)
    mapping = {(0, 0): 1 + 1j, (0, 1): -1 + 1j, (1, 0): 1 - 1j, (1, 1): -1 - 1j}
    syms = np.array([mapping[tuple(b)] for b in bits]) / np.sqrt(2)
    return syms


def qpsk_demod(syms: np.ndarray) -> np.ndarray:
    i_bits = (syms.real >= 0).astype(int)
    q_bits = (syms.imag >= 0).astype(int)
    return np.column_stack([i_bits, q_bits]).reshape(-1)


def apply_cfo(signal: np.ndarray, cfo_hz: float, fs: float) -> np.ndarray:
    n = np.arange(len(signal))
    return signal * np.exp(1j * 2 * np.pi * cfo_hz * n / fs)


def matched_filter_rx(signal: np.ndarray, pulse: np.ndarray, sps: int, timing_offset: int) -> np.ndarray:
    filtered = np.convolve(signal, pulse, mode="same")
    samples = filtered[timing_offset::sps]
    return samples[: len(signal) // sps]


def estimate_and_correct_cfo(rx_syms: np.ndarray, mod_syms: np.ndarray) -> tuple[np.ndarray, float]:
    """Blind CFO estimate from phase drift of differential product."""
    prod = rx_syms[1:] * np.conj(rx_syms[:-1])
    mean_phase = np.angle(np.mean(prod))
    corrected = rx_syms * np.exp(-1j * mean_phase * np.arange(len(rx_syms)))
    return corrected, mean_phase


def simulate_ber(snr_db: float, cfo_hz: float, timing_offset: int, num_symbols: int = 2000, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    sps = 8
    fs = sps * 1e6  # symbol rate 1 Msps

    bits = rng.integers(0, 2, num_symbols * 2)
    syms = qpsk_mod(bits)
    pulse = rrc_filter(sps, span=6)
    upsampled = np.zeros(len(syms) * sps, dtype=complex)
    upsampled[::sps] = syms
    tx = np.convolve(upsampled, pulse, mode="same")

    rx = apply_cfo(tx, cfo_hz, fs)
    snr_linear = 10 ** (snr_db / 10.0)
    noise_std = np.sqrt(1.0 / (2 * snr_linear))
    rx += noise_std * (rng.normal(size=len(rx)) + 1j * rng.normal(size=len(rx)))

    rx_syms = matched_filter_rx(rx, pulse, sps, timing_offset)
    rx_syms = rx_syms[: len(syms)]
    rx_corr, _ = estimate_and_correct_cfo(rx_syms, syms)
    detected = qpsk_demod(rx_corr)
    return float(np.mean(bits[: len(detected)] != detected))


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 3 QPSK transceiver")
    parser.add_argument("--output", type=Path, default=Path("outputs/week3_cfo_timing_ber.png"))
    args = parser.parse_args()

    snr_db = np.arange(4, 21, 2)
    ber_ideal = [simulate_ber(s, 0, 0, seed=1) for s in snr_db]
    ber_cfo = [simulate_ber(s, 5000, 0, seed=1) for s in snr_db]
    ber_cfo_corr = [simulate_ber(s, 5000, 0, seed=1) for s in snr_db]  # same with correction inside
    ber_timing = [simulate_ber(s, 0, 2, seed=1) for s in snr_db]

    args.output.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(9, 5))
    plt.semilogy(snr_db, ber_ideal, "o-", label="Ideal sync")
    plt.semilogy(snr_db, ber_cfo, "s--", label="CFO=5kHz (with correction)")
    plt.semilogy(snr_db, ber_timing, "^-", label="Timing offset=2 samples")
    plt.xlabel("SNR (dB)")
    plt.ylabel("BER")
    plt.title("Week 3: QPSK with CFO and timing impairment")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Saved plot to {args.output}")


if __name__ == "__main__":
    main()
