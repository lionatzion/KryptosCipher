"""Overlay sweep for PROTOCOL.md: which tableau cells land on K4's crib cells."""
from __future__ import annotations

import numpy as np

from kryptos.constants import ANCHORS, K4_CIPHERTEXT, KRYPTOS, STD

from .geometry import LINES, cast, direction_grid
from .layout import k4_cells, tableau_hypothesis

CRIBS = tuple(sorted(ANCHORS))
NONE = -1
CONVENTIONS = {"STD_vigenere": (STD, 1), "STD_beaufort": (STD, -1), "STD_variant_beaufort": (STD, 0),
               "KA_vigenere": (KRYPTOS, 1), "KA_beaufort": (KRYPTOS, -1), "KA_variant_beaufort": (KRYPTOS, 0)}


def code(ch):
    return STD.index(ch) if ch and ch in STD else NONE


def key_letter(alphabet, mode, p, c):
    pi, ci = alphabet.index(p), alphabet.index(c)
    k = (ci - pi) % 26 if mode == 1 else (ci + pi) % 26 if mode == -1 else (pi - ci) % 26
    return alphabet[k]


def targets(cipher=K4_CIPHERTEXT, anchors=ANCHORS):
    """Variant name -> (overlay kind, 24 target codes)."""
    plain = [anchors[i] for i in CRIBS]
    out = {"tableau_letter=plaintext": ("letter", [code(p) for p in plain]),
           "header=plaintext": ("header", [code(p) for p in plain]),
           "row_label=plaintext": ("label", [code(p) for p in plain])}
    for name, (alpha, mode) in CONVENTIONS.items():
        out[f"tableau_letter=key:{name}"] = ("letter", [code(key_letter(alpha, mode, anchors[i], cipher[i]))
                                                         for i in CRIBS])
    kav = [(KRYPTOS.index(cipher[i]) - KRYPTOS.index(anchors[i])) % 26 for i in CRIBS]
    out["row_label=KA_vigenere_shift"] = ("label", [k for k in kav])
    return out


def tableau_grids(lines=None):
    """28 x 32 code grids for the cell letter, its column header and its row label."""
    lines = lines or tableau_hypothesis()
    letter = np.full((LINES + 1, 32), NONE)
    header = np.full((LINES + 1, 32), NONE)
    label = np.full((LINES + 1, 32), NONE)
    head = lines[0]["text"]
    for entry in lines:
        n, text = entry["line"], entry["text"]
        for col, ch in enumerate(text[:32]):
            letter[n, col] = code(ch)
            header[n, col] = code(head[col]) if col < len(head) else NONE
            label[n, col] = code(text[0]) if 2 <= n <= 27 else NONE
    return {"letter": letter, "header": header, "label": label}


def crib_origins(screen):
    cells = k4_cells()
    pts = []
    for i in CRIBS:
        line, col = cells[i]
        p, _ = screen.point(screen.cell_center_s("cipher", col), screen.cell_center_z(line))
        pts.append(p)
    return np.array(pts)


def overlay_cells(screen, dirs):
    """(24, D) arrays: tableau line, column (NONE if no tableau hit), and cipher-hit mask."""
    origins = crib_origins(screen)
    n, d = len(origins), len(dirs)
    O = np.repeat(origins, d, axis=0)
    U = np.tile(dirs, (n, 1))
    hit = cast(screen, O, U)
    line = np.full(n * d, NONE)
    col = np.full(n * d, NONE)
    tab = hit["seg"] == 1
    if tab.any():
        l, c, ok = screen.cell_of(1, hit["s"][tab], hit["z"][tab])
        idx = np.nonzero(tab)[0][ok]
        line[idx], col[idx] = l[ok], c[ok]
    cipher_hit = hit["seg"] == 0
    return line.reshape(n, d), col.reshape(n, d), cipher_hit.reshape(n, d)


def codes_for(line, col, grids):
    out = {}
    valid = line != NONE
    for kind, grid in grids.items():
        arr = np.full(line.shape, NONE)
        arr[valid] = grid[line[valid], col[valid]]
        out[kind] = arr
    return out


def best_matches(X, target_matrix, full_min=10, ratio_min=6):
    """Statistics over directions for each target row (S, 24).

    Returns dict of arrays: max_m, full (some direction with m == h >= full_min),
    best_ratio (max m/h over directions with h >= ratio_min), and the best
    direction index for the first target.
    """
    T = np.asarray(target_matrix)
    uniq, inverse = np.unique(X.T, axis=0, return_inverse=True)     # (U, 24)
    keep = (uniq != NONE).any(axis=1)
    uniq_k = uniq[keep]
    if len(uniq_k) == 0:
        z = np.zeros(len(T))
        return {"max_m": z.astype(int), "full": z.astype(bool), "best_ratio": z, "best_direction": None,
                "unique": 0}
    h = (uniq_k != NONE).sum(axis=1)                                  # (U,)
    m = (uniq_k[None, :, :] == T[:, None, :]).sum(axis=2)             # (S, U)
    full = ((m == h[None, :]) & (h[None, :] >= full_min)).any(axis=1)
    ratio = np.where(h[None, :] >= ratio_min, m / np.maximum(h[None, :], 1), 0.0).max(axis=1)
    u_best = np.nonzero(keep)[0][int(np.argmax(m[0]))]
    d_best = int(np.nonzero(inverse.ravel() == u_best)[0][0])
    return {"max_m": m.max(axis=1), "full": full, "best_ratio": ratio, "best_direction": d_best,
            "unique": int(len(uniq_k))}


def relabelings(n, seed=2026123010):
    rng = np.random.default_rng(seed)
    return [rng.permutation(26) for _ in range(n)]


def screen_sweep(screen, dirs, grids, tgt, perms):
    line, col, cipher_hit = overlay_cells(screen, dirs)
    codes = codes_for(line, col, grids)
    hits = (line != NONE)
    out = {"tableau_hits_max_cells": int(hits.sum(axis=0).max()),
           "directions_with_any_tableau_hit": int(hits.any(axis=0).sum()),
           "cipher_self_hits": int(cipher_hit.sum()), "variants": {}}
    for name, (kind, t) in tgt.items():
        t = np.asarray(t)
        mats = [t] + [np.where(t >= 0, p[np.clip(t, 0, 25)], NONE) for p in perms]
        r = best_matches(codes[kind], np.array(mats))
        out["variants"][name] = {"k4_max": int(r["max_m"][0]), "k4_full": bool(r["full"][0]),
                                 "k4_best_ratio": round(float(r["best_ratio"][0]), 4),
                                 "control_max": r["max_m"][1:].astype(int).tolist(),
                                 "control_full": int(r["full"][1:].sum()),
                                 "control_best_ratio_max": round(float(r["best_ratio"][1:].max()), 4),
                                 "best_direction_index": r["best_direction"], "unique_overlays": r["unique"]}
    return out
