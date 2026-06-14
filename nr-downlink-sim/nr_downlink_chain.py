#!/usr/bin/env python3
"""
5G NR simplified downlink chain: SSB sync -> channel est -> equalize -> QPSK demod.
Maps to 3GPP TS 38.211 / 38.212 concepts (simplified, no full LDPC chain).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from channel_estimation import interpolate_freq, ls_estimate, mmse_estimate
from equalization import mmse_equalize
from lte_sync import detect_pss, nr_pss, pci_from_ids


def qpsk_demod(symbols: np.ndarray) -> np.ndarray:
    i = (symbols.real >= 0).astype(int)
    q = (symbols.imag >= 0).astype(int)
    return np.column_stack([i, q]).reshape(-1)


def qpsk_mod(bits: np.ndarray) -> np.ndarray:
    bits = bits.reshape(-1, 2)
    map_ = {(0, 0): 1 + 1j, (0, 1): -1 + 1j, (1, 0): 1 - 1j, (1, 1): -1 - 1j}
    return np.array([map_[tuple(b)] for b in bits]) / np.sqrt(2)


def run_chain(snr_db: float, n_id_2: int = 1, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    n_fft = 128
    n_data_sc = 48
    pilot_spacing = 4
    pilot_idx = np.arange(0, n_fft, pilot_spacing)

    # TX data on interior subcarriers
    num_bits = n_data_sc * 2
    bits = rng.integers(0, 2, num_bits)
    data_syms = qpsk_mod(bits)
    tx_grid = np.zeros(n_fft, dtype=complex)
    data_idx = np.setdiff1d(np.arange(20, 20 + n_data_sc), pilot_idx[: len(pilot_idx) // 2])
    data_idx = np.arange(30, 30 + n_data_sc)
    tx_grid[data_idx] = data_syms

    # DM-RS-like pilots
    tx_pilots = (2 * rng.integers(0, 2, len(pilot_idx)) - 1).astype(complex)
    tx_grid[pilot_idx] = tx_pilots

    # Flat fading channel
    h_scalar = (rng.normal() + 1j * rng.normal()) / np.sqrt(2)
    snr_linear = 10 ** (snr_db / 10.0)
    noise_std = np.sqrt(1.0 / (2 * snr_linear))
    rx_grid = h_scalar * tx_grid + noise_std * (rng.normal(n_fft) + 1j * rng.normal(n_fft))

    # SSB sync (PSS correlation on overlaid segment — simplified)
    pss_ref = nr_pss(n_id_2)
    _ = np.abs(np.vdot(pss_ref, rx_grid[: len(pss_ref)]))

    # Channel estimation at pilots
    rx_pilots = rx_grid[pilot_idx]
    h_pilots_ls = ls_estimate(rx_pilots, tx_pilots)
    h_pilots_mmse = mmse_estimate(rx_pilots, tx_pilots, snr_linear)
    h_full = interpolate_freq(h_pilots_mmse, pilot_idx, n_fft)

    # Equalize and demod
    eq_syms = mmse_equalize(rx_grid[data_idx], h_full[data_idx], snr_linear)
    detected = qpsk_demod(eq_syms)
    ber = float(np.mean(bits[: len(detected)] != detected))
    return ber


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("outputs/nr_downlink_ber.png"))
    args = parser.parse_args()

    snr_db = np.arange(0, 21, 2)
    bers = [run_chain(s, seed=42) for s in snr_db]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.semilogy(snr_db, bers, "o-", label="NR downlink chain (QPSK)")
    plt.xlabel("SNR (dB)")
    plt.ylabel("BER")
    plt.title("Month 2 Project: SSB -> CE -> MMSE EQ -> QPSK")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Saved {args.output}")
    print("3GPP refs: 38.211 (SSB/DM-RS), 38.212 (LDPC — see ldpc_decoder.py)")


if __name__ == "__main__":
    main()
