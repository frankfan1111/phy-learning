#!/usr/bin/env python3
"""Train CNN for OFDM channel estimation (AI+PHY Month 4)."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split

from dataset import ChannelEstDataset
from model import ChannelEstCNN


def nmse(pred: np.ndarray, target: np.ndarray) -> float:
    return float(np.mean(np.abs(pred - target) ** 2) / (np.mean(np.abs(target) ** 2) + 1e-12))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--output", type=Path, default=Path("outputs/training_curve.png"))
    args = parser.parse_args()

    n_fft = 64
    dataset = ChannelEstDataset(n_samples=3000, n_fft=n_fft)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_ds, val_ds = random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_ds, batch_size=64, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=64)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = ChannelEstCNN(n_fft).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.MSELoss()

    train_losses = []
    val_nmses = []

    for epoch in range(args.epochs):
        model.train()
        epoch_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            pred = model(x)
            loss = criterion(pred, y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()
        train_losses.append(epoch_loss / len(train_loader))

        model.eval()
        nmse_list = []
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device), y.to(device)
                pred = model(x)
                for i in range(pred.shape[0]):
                    nmse_list.append(nmse(pred[i].cpu().numpy(), y[i].cpu().numpy()))
        val_nmses.append(float(np.mean(nmse_list)))
        print(f"Epoch {epoch+1}/{args.epochs} loss={train_losses[-1]:.6f} val_NMSE={val_nmses[-1]:.6f}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 4))
    plt.plot(train_losses, label="train MSE")
    plt.plot(val_nmses, label="val NMSE")
    plt.xlabel("Epoch")
    plt.legend()
    plt.title("CNN Channel Estimation Training")
    plt.tight_layout()
    plt.savefig(args.output, dpi=150)

    torch.save(model.state_dict(), "outputs/channel_est_cnn.pt")
    print(f"Saved model and {args.output}")


if __name__ == "__main__":
    main()
