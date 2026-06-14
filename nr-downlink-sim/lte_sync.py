"""LTE/NR synchronization signal generation and detection."""

from __future__ import annotations

import numpy as np


def zadoff_chu(root: int, length: int = 63) -> np.ndarray:
    n = np.arange(length)
    return np.exp(-1j * np.pi * root * n * (n + 1) / length)


def lte_pss(n_id_2: int) -> np.ndarray:
    """TS 36.211 6.11.1"""
    roots = (25, 29, 34)
    zc = zadoff_chu(roots[n_id_2], 63)
    return zc[5:62]


def nr_pss(n_id_2: int) -> np.ndarray:
    """TS 38.211 5.2.2 — NR PSS length 127."""
    roots = (43, 44, 45)
    return zadoff_chu(roots[n_id_2], 127)


def nr_sss(n_id_1: int, n_id_2: int) -> np.ndarray:
    """TS 38.211 5.2.3 — simplified m-sequence based SSS."""
    x0 = np.zeros(127, dtype=int)
    x1 = np.zeros(127, dtype=int)
    x0[0:7] = [1, 0, 0, 0, 0, 0, 0]
    x1[0:7] = [1, 0, 0, 0, 0, 0, 0]
    for i in range(127 - 7):
        x0[i + 7] = (x0[i + 4] + x0[i]) % 2
        x1[i + 7] = (x1[i + 1] + x1[i]) % 2
    m0 = 1 - 2 * x0
    m1 = 1 - 2 * x1
    n = np.arange(127)
    m = (n_id_1 // 112) + 3 * (n_id_2 // 2)
    d_sss = m0 * m1 * (1 - 2 * ((n_id_1 + n_id_2) % 2))
    return d_sss.astype(float)


def detect_pss(rx: np.ndarray, nr: bool = True) -> tuple[int, np.ndarray]:
    """Correlate against 3 PSS candidates."""
    scores = []
    for n_id_2 in range(3):
        ref = nr_pss(n_id_2) if nr else lte_pss(n_id_2)
        ref_len = len(ref)
        scores.append(np.abs(np.vdot(ref, rx[:ref_len])))
    scores_arr = np.array(scores)
    return int(np.argmax(scores_arr)), scores_arr


def detect_sss(rx: np.ndarray, n_id_2: int, nr: bool = True) -> tuple[int, float]:
    best_score = -1.0
    best_n_id_1 = 0
    for n_id_1 in range(336):
        ref = nr_sss(n_id_1, n_id_2) if nr else nr_sss(n_id_1, n_id_2)
        score = np.abs(np.vdot(ref, rx[: len(ref)]))
        if score > best_score:
            best_score = score
            best_n_id_1 = n_id_1
    return best_n_id_1, best_score


def pci_from_ids(n_id_1: int, n_id_2: int) -> int:
    return 3 * n_id_1 + n_id_2
