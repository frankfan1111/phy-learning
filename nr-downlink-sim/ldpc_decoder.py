"""Simplified LDPC belief propagation decoder (educational, small code)."""

from __future__ import annotations

import numpy as np


def ldpc_bp_decode(
    llr: np.ndarray,
    h: np.ndarray,
    max_iter: int = 20,
) -> np.ndarray:
    """
    Min-sum BP decoder for a small LDPC parity-check matrix H (M x N).
    llr: length-N log-likelihood ratios for coded bits.
    Returns hard-decided bits.
    """
    m, n = h.shape
    llr = llr.astype(float).copy()
    var_to_check = np.zeros((m, n))
    check_to_var = np.zeros((m, n))

    for _ in range(max_iter):
        # Variable node update
        for j in range(n):
            connected = np.where(h[:, j])[0]
            for i in connected:
                var_to_check[i, j] = llr[j] + np.sum(check_to_var[connected, j]) - check_to_var[i, j]

        # Check node update (min-sum)
        for i in range(m):
            connected = np.where(h[i, :])[0]
            for j in connected:
                others = [k for k in connected if k != j]
                if not others:
                    check_to_var[i, j] = 0.0
                    continue
                msgs = var_to_check[i, others]
                sign = np.prod(np.sign(msgs))
                mag = np.min(np.abs(msgs))
                check_to_var[i, j] = sign * mag * 0.75  # normalized min-sum

        posterior = llr.copy()
        for j in range(n):
            connected = np.where(h[:, j])[0]
            posterior[j] += np.sum(check_to_var[connected, j])

        hard = (posterior < 0).astype(int)
        syndrome = (h @ hard) % 2
        if np.all(syndrome == 0):
            return hard

    return (posterior < 0).astype(int)


def build_regular_ldpc(n: int = 12, rate: float = 0.5) -> np.ndarray:
    """Build a tiny regular LDPC matrix for demo."""
    k = int(n * rate)
    m = n - k
    h = np.zeros((m, n), dtype=int)
    for i in range(m):
        h[i, i] = 1
        h[i, (i + 1) % k] = 1
        h[i, k + i] = 1
    return h
