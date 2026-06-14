#!/usr/bin/env python3
"""Compare LS, MMSE, and CNN channel estimation NMSE vs SNR."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch

from dataset import generate_ofdm_grid
from model import ChannelEstCNN


def mmse_pilots(h_ls: np.ndarray, snr_linear: float) -> np.ndarray:
    return h_ls * snr_linear / (snr_linear + 1.0)


def interpolate(h_pilots: np.ndarray, pilot_idx: np.ndarray, n_fft: int) -> np.ndarray:
    return np.interp(np.arange(n_fft), pilot_idx, h_pilots.real) + 1j * np.interp(
        np.arange(n_fft), pilot_idx, h_pilots.imag
    )


def nmse(h_hat: np.ndarray, h_true: np.ndarray) -> float:
    return float(np.mean(np.abs(h_hat - h_true) ** 2) / (np.mean(np.abs(h_true) ** 2) + 1e-12))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, default=Path("outputs/channel_est_cnn.pt"))
    parser.add_argument("--output", type=Path, default=Path("outputs/compare_ls_mmse_dl.png"))
    args = parser.parse_args()

    n_fft, n_pilots = 64, 16
    snr_db = np.arange(0, 21, 2)

    model = ChannelEstCNN(n_fft)
    if args.model.exists():
        model.load_state_dict(torch.load(args.model, map_location="cpu"))
    model.eval()

    nmse_ls_list, nmse_mmse_list, nmse_cnn_list = [], [], []

    for snr in snr_db:
        ls_errs, mmse_errs, cnn_errs = [], [], []
        snr_linear = 10 ** (snr / 10.0)
        for seed in range(50):
            h_true, h_ls, pilot_idx, _, _ = generate_ofdm_grid(n_fft, n_pilots, snr, seed=seed)
            h_mmse_p = mmse_pilots(h_ls, snr_linear)
            h_ls_full = interpolate(h_ls, pilot_idx, n_fft)
            h_mmse_full = interpolate(h_mmse_p, pilot_idx, n_fft)

            ls_full = np.zeros(n_fft, dtype=complex)
            ls_full[pilot_idx] = h_ls
            inp = np.stack([ls_full.real, ls_full.imag], axis=0).astype(np.float32)
            with torch.no_grad():
                out = model(torch.from_numpy(inp).unsqueeze(0)).squeeze(0).numpy()
            h_cnn = out[0] + 1j * out[1]

            ls_errs.append(nmse(h_ls_full, h_true))
            mmse_errs.append(nmse(h_mmse_full, h_true))
            cnn_errs.append(nmse(h_cnn, h_true))

        nmse_ls_list.append(np.mean(ls_errs))
        nmse_mmse_list.append(np.mean(mmse_errs))
        nmse_cnn_list.append(np.mean(cnn_errs))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(9, 5))
    plt.semilogy(snr_db, nmse_ls_list, "o-", label="LS + interp")
    plt.semilogy(snr_db, nmse_mmse_list, "s-", label="MMSE + interp")
    plt.semilogy(snr_db, nmse_cnn_list, "^-", label="CNN")
    plt.xlabel("SNR (dB)")
    plt.ylabel("NMSE")
    plt.title("Channel Estimation: Classical vs Deep Learning")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
