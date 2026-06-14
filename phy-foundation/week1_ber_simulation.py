#!/usr/bin/env python3
"""Week 1: AWGN and fading channel BER simulation (BPSK/QPSK)."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import erfc


def bpsk_awgn_ber(snr_db: np.ndarray) -> np.ndarray:
    """Theoretical BPSK BER in AWGN: Q(sqrt(2*Eb/N0))."""
    snr_linear = 10 ** (snr_db / 10.0)
    return 0.5 * erfc(np.sqrt(snr_linear))


def qpsk_awgn_ber(snr_db: np.ndarray) -> np.ndarray:
    """QPSK BER (same as BPSK on I or Q branch)."""
    return bpsk_awgn_ber(snr_db)


def simulate_ber(
    mod: str,
    snr_db: float,
    num_bits: int = 100_000,
    seed: int | None = None,
) -> float:
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, num_bits)

    if mod.upper() == "BPSK":
        symbols = 2 * bits - 1  # {-1, +1}
        snr_linear = 10 ** (snr_db / 10.0)
        noise_std = np.sqrt(1.0 / (2 * snr_linear))
        received = symbols + rng.normal(0, noise_std, num_bits)
        detected = (received >= 0).astype(int)
    elif mod.upper() == "QPSK":
        if num_bits % 2:
            num_bits += 1
            bits = rng.integers(0, 2, num_bits)
        i_bits = bits[0::2]
        q_bits = bits[1::2]
        i_sym = 2 * i_bits - 1
        q_sym = 2 * q_bits - 1
        symbols = (i_sym + 1j * q_sym) / np.sqrt(2)
        snr_linear = 10 ** (snr_db / 10.0)
        noise_std = np.sqrt(1.0 / (2 * snr_linear))
        noise = noise_std * (rng.normal(size=len(symbols)) + 1j * rng.normal(size=len(symbols)))
        received = symbols + noise
        i_hat = (received.real >= 0).astype(int)
        q_hat = (received.imag >= 0).astype(int)
        detected = np.empty(num_bits, dtype=int)
        detected[0::2] = i_hat
        detected[1::2] = q_hat
    else:
        raise ValueError(f"Unsupported modulation: {mod}")

    return float(np.mean(bits != detected))


def rayleigh_fading_ber_bpsk(snr_db: np.ndarray) -> np.ndarray:
    """Average BER for BPSK over Rayleigh fading (analytical)."""
    snr_linear = 10 ** (snr_db / 10.0)
    return 0.5 * (1 - np.sqrt(snr_linear / (1 + snr_linear)))


def simulate_rayleigh_bpsk(snr_db: float, num_bits: int = 100_000, seed: int | None = None) -> float:
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, num_bits)
    symbols = 2 * bits - 1
    h = (rng.normal(size=num_bits) + 1j * rng.normal(size=num_bits)) / np.sqrt(2)
    snr_linear = 10 ** (snr_db / 10.0)
    noise_std = np.sqrt(1.0 / (2 * snr_linear))
    noise = noise_std * (rng.normal(size=num_bits) + 1j * rng.normal(size=num_bits))
    received = h.real * symbols + noise.real
    detected = (received >= 0).astype(int)
    return float(np.mean(bits != detected))


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 1 BER simulation")
    parser.add_argument("--output", type=Path, default=Path("outputs/week1_ber_curves.png"))
    args = parser.parse_args()

    snr_db = np.arange(0, 21, 1)
    bpsk_theory = bpsk_awgn_ber(snr_db)
    qpsk_theory = qpsk_awgn_ber(snr_db)
    rayleigh_theory = rayleigh_fading_ber_bpsk(snr_db)

    bpsk_sim = [simulate_ber("BPSK", s, seed=42) for s in snr_db]
    qpsk_sim = [simulate_ber("QPSK", s, seed=42) for s in snr_db]
    rayleigh_sim = [simulate_rayleigh_bpsk(s, seed=42) for s in snr_db]

    args.output.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 6))
    plt.semilogy(snr_db, bpsk_theory, "b-", label="BPSK AWGN (theory)")
    plt.semilogy(snr_db, bpsk_sim, "bo", markersize=4, label="BPSK AWGN (sim)")
    plt.semilogy(snr_db, qpsk_theory, "g--", label="QPSK AWGN (theory)")
    plt.semilogy(snr_db, qpsk_sim, "g^", markersize=4, label="QPSK AWGN (sim)")
    plt.semilogy(snr_db, rayleigh_theory, "r-", label="BPSK Rayleigh (theory)")
    plt.semilogy(snr_db, rayleigh_sim, "rs", markersize=4, label="BPSK Rayleigh (sim)")
    plt.xlabel("Eb/N0 (dB)")
    plt.ylabel("BER")
    plt.title("Week 1: BER vs Eb/N0 (AWGN and Rayleigh Fading)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Saved plot to {args.output}")
    print("\nKey insight: At high SNR, AWGN BER ~ exp(-Eb/N0) — exponential decay.")


if __name__ == "__main__":
    main()
