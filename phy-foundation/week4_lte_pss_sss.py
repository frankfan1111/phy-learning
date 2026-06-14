#!/usr/bin/env python3
"""Week 4: LTE PSS/SSS cell search simulation (TS 36.211 Section 6.11)."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def generate_zadoff_chu_root(root: int, length: int = 63) -> np.ndarray:
    """Generate ZC sequence for PSS (length 62 used, middle skipped in LTE)."""
    n = np.arange(length)
    if length % 2 == 0:
        return np.exp(-1j * np.pi * root * n * (n + 1) / length)
    return np.exp(-1j * np.pi * root * n ** 2 / length)


def lte_pss_sequence(n_id_2: int) -> np.ndarray:
    """3GPP TS 36.211 6.11.1 — PSS for normal CP."""
    roots = [25, 29, 34]
    zc = generate_zadoff_chu_root(roots[n_id_2], 63)
    return zc[5:62]  # 57 samples in freq domain at DC-centered subcarriers


def lte_sss_sequence(n_id_1: int, n_id_2: int, subframe: int = 0) -> np.ndarray:
    """Simplified SSS m-sequence combination (TS 36.211 6.11.2)."""
    q_prime = n_id_1 // 3
    q = (n_id_1 + q_prime) // 3 if (n_id_1 + q_prime) % 3 == 0 else q_prime  # simplified

    def m_seq(init: int, length: int = 31) -> np.ndarray:
        reg = init
        seq = np.zeros(length, dtype=int)
        for i in range(length):
            seq[i] = reg & 1
            feedback = ((reg >> 0) ^ (reg >> 2)) & 1
            reg = (reg >> 1) | (feedback << 4)
            reg &= 0x1F
        return 2 * seq - 1

    s = m_seq(1, 31)
    c = m_seq(1, 31)
    z = m_seq(1, 31)

    n = np.arange(31)
    s_m = s[(n + m_seq(1, 31)[0]) % 31] if False else s  # use direct s,c,z interleave
    s0 = s[(n + q) % 31] * c[(n + n_id_2) % 31]
    s1 = s[(n + q + 3) % 31] * c[(n + n_id_2 + 3) % 31]
    sss = s0 if subframe == 0 else s1
    return sss.astype(float)


def correlate_pss(rx_fd: np.ndarray, n_id_2: int) -> complex:
    ref = lte_pss_sequence(n_id_2)
    return np.vdot(ref, rx_fd[: len(ref)])


def search_pss(rx_fd: np.ndarray) -> tuple[int, float]:
    scores = [np.abs(correlate_pss(rx_fd, i)) for i in range(3)]
    best = int(np.argmax(scores))
    return best, scores[best]


def search_sss(rx_fd: np.ndarray, n_id_2: int) -> tuple[int, float]:
    best_score = -1.0
    best_n_id_1 = 0
    for n_id_1 in range(336):
        ref = lte_sss_sequence(n_id_1, n_id_2)
        score = np.abs(np.vdot(ref, rx_fd[: len(ref)]))
        if score > best_score:
            best_score = score
            best_n_id_1 = n_id_1
    return best_n_id_1, best_score


def build_sync_signal(n_id_1: int, n_id_2: int, n_fft: int = 128) -> np.ndarray:
    """Place PSS/SSS in center of OFDM resource grid (simplified)."""
    grid = np.zeros(n_fft, dtype=complex)
    center = n_fft // 2
    pss = lte_pss_sequence(n_id_2)
    sss = lte_sss_sequence(n_id_1, n_id_2)
    grid[center - 31 : center] = sss
    grid[center + 1 : center + 1 + len(pss)] = pss
    return grid


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 4 LTE PSS/SSS detection")
    parser.add_argument("--snr-db", type=float, default=10.0)
    parser.add_argument("--output", type=Path, default=Path("outputs/week4_pss_sss_detection.png"))
    args = parser.parse_args()

    true_n_id_1, true_n_id_2 = 100, 1
    n_fft = 128
    tx_fd = build_sync_signal(true_n_id_1, true_n_id_2, n_fft)

    rng = np.random.default_rng(42)
    snr_linear = 10 ** (args.snr_db / 10.0)
    noise_std = np.sqrt(1.0 / (2 * snr_linear))
    noise = noise_std * (rng.normal(size=n_fft) + 1j * rng.normal(size=n_fft))
    rx_fd = tx_fd + noise

    det_n_id_2, pss_score = search_pss(rx_fd)
    det_n_id_1, sss_score = search_sss(rx_fd, det_n_id_2)
    pci = 3 * det_n_id_1 + det_n_id_2

    args.output.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].stem(np.abs(tx_fd), basefmt=" ", linefmt="C0-", markerfmt="C0o", label="TX")
    axes[0].set_title("TX sync subcarriers (PSS+SSS)")
    axes[0].grid(alpha=0.3)

    pss_scores = [np.abs(correlate_pss(rx_fd, i)) for i in range(3)]
    axes[1].bar([0, 1, 2], pss_scores, tick_label=["N_ID^2=0", "1", "2"])
    axes[1].set_title(f"PSS correlation (detected N_ID^2={det_n_id_2}, true={true_n_id_2})")
    axes[1].grid(alpha=0.3, axis="y")

    plt.suptitle(f"LTE cell search: PCI={pci} (true={3*true_n_id_1+true_n_id_2}), SNR={args.snr_db} dB")
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)

    print(f"Detected N_ID^2={det_n_id_2} (true {true_n_id_2}), N_ID^1={det_n_id_1} (true {true_n_id_1})")
    print(f"Physical Cell ID (PCI) = 3*N_ID^1 + N_ID^2 = {pci}")
    print(f"Saved plot to {args.output}")


if __name__ == "__main__":
    main()
