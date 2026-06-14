#!/usr/bin/env python3
"""NR SSB (PSS+SSS) detection simulation — TS 38.211."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from lte_sync import detect_pss, detect_sss, nr_pss, nr_sss, pci_from_ids


def build_ssb_fd(n_id_1: int, n_id_2: int, n_fft: int = 256) -> np.ndarray:
    grid = np.zeros(n_fft, dtype=complex)
    center = n_fft // 2
    pss = nr_pss(n_id_2)
    sss = nr_sss(n_id_1, n_id_2)
    half = len(pss) // 2
    grid[center - half : center - half + len(pss)] = pss
    grid[center - half : center - half + len(sss)] += sss * 0.5  # simplified overlay
    return grid


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--snr-db", type=float, default=8.0)
    parser.add_argument("--output", type=Path, default=Path("outputs/nr_ssb_detection.png"))
    args = parser.parse_args()

    true_n_id_1, true_n_id_2 = 42, 2
    n_fft = 256
    tx = build_ssb_fd(true_n_id_1, true_n_id_2, n_fft)

    rng = np.random.default_rng(0)
    snr = 10 ** (args.snr_db / 10.0)
    noise = np.sqrt(1.0 / (2 * snr)) * (rng.normal(n_fft) + 1j * rng.normal(n_fft))
    rx = tx + noise

    det_n_id_2, pss_scores = detect_pss(rx, nr=True)
    det_n_id_1, _ = detect_sss(rx, det_n_id_2, nr=True)
    pci = pci_from_ids(det_n_id_1, det_n_id_2)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.stem(np.abs(tx), basefmt=" ")
    plt.title("SSB frequency domain (TX)")
    plt.subplot(1, 2, 2)
    plt.bar([0, 1, 2], pss_scores)
    plt.xticks([0, 1, 2], ["N_ID^2=0", "1", "2"])
    plt.title(f"PSS detect: {det_n_id_2} (true {true_n_id_2}), PCI={pci}")
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"PCI detected={pci}, true={pci_from_ids(true_n_id_1, true_n_id_2)}")
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
