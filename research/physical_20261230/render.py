"""Schematic figures for sharing. Geometry is unmeasured; figures are not evidence.

python -m research.physical_20261230.render --output-dir DIR [--results overlay.json]
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from kryptos.constants import ANCHORS

from .geometry import COLS, LINES, Screen, cast, direction_grid, to_site
from .layout import cipher_bottom_half, k4_cells, tableau_hypothesis
from .solar import sun_position, sun_vector

INK, CIPHER, K4C, CRIB, TABLEAU, SUN = "#1f2933", "#9aa5b1", "#e08a1e", "#c0392b", "#2f6f9f", "#f2c14e"
NOTE = "Schematic parametric model. Dimensions, curvature and orientation are NOT measured."


def surface(screen, n=200):
    s = np.linspace(0, screen.length, n)
    pts = np.array([screen.point(v, 0)[0][:2] for v in s])
    return s, pts


def cell_points(screen, side, lines, cols):
    out = []
    for line in lines:
        for col in cols:
            p, _ = screen.point(screen.cell_center_s(side, col), screen.cell_center_z(line))
            out.append(p)
    return np.array(out)


def fig_schematic(screen, when, path):
    fig = plt.figure(figsize=(11, 7), dpi=160)
    ax = fig.add_subplot(111, projection="3d")
    s, xy = surface(screen)
    for z in (screen.base, screen.base + screen.height):
        ax.plot(xy[:, 0], xy[:, 1], z, color=INK, lw=1)
    for k in range(0, len(s), 10):
        ax.plot([xy[k, 0]] * 2, [xy[k, 1]] * 2, [screen.base, screen.base + screen.height], color=INK, lw=0.3, alpha=0.4)
    cip = cell_points(screen, "cipher", range(1, 29), range(COLS))
    tab = cell_points(screen, "tableau", range(1, 29), range(COLS))
    ax.scatter(*cip.T, s=2, color=CIPHER, label="cipher side (K1-K3)")
    ax.scatter(*tab.T, s=2, color=TABLEAU, label="tableau (mirrored)")
    cells = k4_cells()
    k4 = np.array([screen.point(screen.cell_center_s("cipher", c), screen.cell_center_z(l))[0] for l, c in cells.values()])
    cribs = np.array([screen.point(screen.cell_center_s("cipher", cells[i][1]), screen.cell_center_z(cells[i][0]))[0]
                      for i in sorted(ANCHORS)])
    ax.scatter(*k4.T, s=6, color=K4C, label="K4")
    ax.scatter(*cribs.T, s=10, color=CRIB, label="K4 crib letters")
    # sun rays from the crib cells (local frame: rotate the site sun vector)
    from .geometry import to_local_dir
    d = to_local_dir(screen, np.array(sun_vector(when)))
    hit = cast(screen, cribs, np.repeat(d[None], len(cribs), 0))
    for p, t, seg in zip(cribs, hit["t"], hit["seg"]):
        L = t if np.isfinite(t) else 6
        q = p + d * L
        ax.plot(*np.array([p, q]).T, color=SUN, lw=0.8, alpha=0.9 if seg == 1 else 0.35)
    az, el = sun_position(when)
    ax.set_title(f"Kryptos copper screen: light toward the sun from K4's crib letters\n"
                 f"{when:%Y-%m-%d %H:%M} UTC, sun az {az:.0f}°, el {el:.0f}°; bend {screen.bend_deg:.0f}° per half",
                 fontsize=11)
    ax.set_xlabel("ft"); ax.set_ylabel("ft"); ax.set_zlabel("ft")
    ax.set_box_aspect((np.ptp(xy[:, 0]) + 1, np.ptp(xy[:, 1]) + 1, screen.height))
    ax.view_init(elev=18, azim=-60)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    fig.text(0.01, 0.01, NOTE, fontsize=8, color="#7b8794")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_ground(screen, day, hours, path):
    """Where light through each K4 letter reaches the ground, ignoring blockage."""
    cells = k4_cells()
    pts_local = np.array([screen.point(screen.cell_center_s("cipher", c), screen.cell_center_z(l))[0]
                          for l, c in cells.values()])
    pts = to_site(screen, pts_local)
    k4 = [cipher_bottom_half()[l - 15]["text"][c] for l, c in cells.values()]
    fig, axes = plt.subplots(1, len(hours), figsize=(4.2 * len(hours), 4.6), dpi=160)
    s, xy = surface(screen)
    base = to_site(screen, np.c_[xy, np.zeros(len(xy))])
    for ax, hour in zip(axes, hours):
        when = day.replace(hour=hour)
        d = np.array(sun_vector(when))
        ax.plot(base[:, 0], base[:, 1], color=INK, lw=2)
        if d[2] > 0.05:
            g = pts - (pts[:, 2] / d[2])[:, None] * d
            for k, (x, y, _) in enumerate(g):
                ax.text(x, y, k4[k], fontsize=6, color=CRIB if k in ANCHORS else K4C, ha="center", va="center")
            allx = np.r_[g[:, 0], base[:, 0]]; ally = np.r_[g[:, 1], base[:, 1]]
            ax.set_xlim(allx.min() - 2, allx.max() + 2); ax.set_ylim(ally.min() - 2, ally.max() + 2)
        az, el = sun_position(when)
        ax.set_title(f"{when:%H:%M} UTC  (sun az {az:.0f}°, el {el:.0f}°)", fontsize=9)
        ax.set_aspect("equal"); ax.set_xlabel("east (ft)"); ax.set_ylabel("north (ft)")
    fig.suptitle(f"Light through K4's letters on the ground, {day:%B %d, %Y} (crib letters in red); "
                 f"front assumed to face {screen.front_azimuth:.0f}°", fontsize=10)
    fig.text(0.01, 0.0, NOTE + " Blockage by the screen itself is ignored.", fontsize=7, color="#7b8794")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_reach(path, bends=(15, 30, 45, 60, 75, 90, 105, 120)):
    dirs = direction_grid(2.0)
    from .overlay import overlay_cells
    rows = []
    for b in bends:
        line, col, _ = overlay_cells(Screen(bend_deg=b), dirs)
        h = (line >= 0).sum(axis=0)
        rows.append(np.bincount(h, minlength=25)[:25])
    rows = np.array(rows)
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=160)
    im = ax.imshow(np.log10(rows + 1), aspect="auto", cmap="Blues")
    ax.set_yticks(range(len(bends)), [f"{b}°" for b in bends])
    ax.set_xlabel("crib letters reached through the tableau by one ray direction")
    ax.set_ylabel("bend per half")
    ax.set_title("How much of K4's crib the tableau can overlay (2° direction grid, log count)", fontsize=10)
    fig.colorbar(im, ax=ax, label="log10(directions + 1)")
    fig.text(0.01, 0.0, NOTE, fontsize=7, color="#7b8794")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_results(results_path, path):
    import gzip
    raw = gzip.open(results_path, "rt").read() if str(results_path).endswith(".gz") else Path(results_path).read_text()
    data = json.loads(raw)
    names = list(data["summary"])
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=160)
    rows = data["per_screen"]
    for k, v in enumerate(names):
        ctrl = np.max([r["variants"][v]["control_max"] for r in rows], axis=0)
        ax.scatter(np.full(len(ctrl), k) + np.random.default_rng(k).uniform(-0.25, 0.25, len(ctrl)), ctrl,
                   s=4, color=CIPHER, alpha=0.6, label="200 random targets" if k == 0 else None)
        ax.scatter([k], [data["summary"][v]["k4_max"]], s=60, color=CRIB, marker="D",
                   label="K4 crib" if k == 0 else None)
    labels = [n.replace("tableau_letter", "letter").replace("_vigenere_shift", " shift").replace("=", " =\n")
              .replace(":", "\n").replace("_variant_beaufort", " var. Beaufort").replace("_beaufort", " Beaufort")
              .replace("_vigenere", " Vigenere").replace("row_label", "row label") for n in names]
    ax.set_xticks(range(len(names)), labels, fontsize=6.5, rotation=0)
    ax.set_ylabel("best crib letters matched (of 24)")
    ax.set_title("Overlay test: K4's best match versus random targets, all 576 screens and 64,440 directions",
                 fontsize=10)
    ax.legend(fontsize=8, frameon=False)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--results")
    ap.add_argument("--texture-only", action="store_true", help="write only the 45 MB Blender texture")
    args = ap.parse_args(argv)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    screen = Screen(bend_deg=60, front_azimuth=150)
    if args.texture_only:
        letter_texture(screen, out / "copper_letters_texture.png")
        return
    dedication = datetime(1990, 11, 3, 17, 0, tzinfo=timezone.utc)
    fig_schematic(screen, dedication, out / "schematic_screen.png")
    fig_ground(screen, datetime(1990, 11, 3, tzinfo=timezone.utc), (14, 16, 18, 20), out / "ground_light_1990-11-03.png")
    fig_reach(out / "overlay_reach.png")
    if args.results:
        fig_results(args.results, out / "overlay_results.png")



def letter_texture(screen, path, px_per_ft=300):
    """RGBA copper texture with transparent letters, for the Blender scene.

    Both halves use the transcript's line breaks. Letters sit on a 31-column grid,
    so lines of 29-33 letters are approximate in spacing. The tableau is drawn
    mirrored, because it is cut to read from the back.
    """
    from matplotlib.patches import PathPatch
    from matplotlib.textpath import TextPath
    from matplotlib.transforms import Affine2D

    from .layout import cipher_lines as _cl, tableau_lines as _tl
    cipher_lines = [l["text"] for l in _cl()]
    tableau_lines = [l["text"] for l in _tl()]
    W, H = int(screen.length * px_per_ft), int(screen.height * px_per_ft)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, screen.length); ax.set_ylim(0, screen.height); ax.axis("off")
    size = 0.78 * screen.line_pitch
    for side, lines in (("cipher", cipher_lines), ("tableau", tableau_lines)):
        for n, text in enumerate(lines, start=1):
            z = screen.cell_center_z(n) - screen.base - 0.38 * size
            for col, ch in enumerate(text):
                if ch == " " or col >= COLS + 2:
                    continue
                s = screen.cell_center_s(side, col)
                tp = TextPath((0, 0), ch, size=size, prop={"family": "DejaVu Sans", "weight": "bold"})
                w = tp.get_extents().width
                if side == "cipher":
                    tr = Affine2D().translate(s - w / 2, z)
                else:
                    tr = Affine2D().scale(-1, 1).translate(s + w / 2, z)
                ax.add_patch(PathPatch(tr.transform_path(tp), color="black", lw=0))
    fig.canvas.draw()
    mask = np.asarray(fig.canvas.buffer_rgba())[:, :, 0].astype(float) / 255.0
    plt.close(fig)
    rng = np.random.default_rng(1990)
    noise = rng.normal(0, 0.04, mask.shape)
    rgba = np.zeros(mask.shape + (4,))
    rgba[..., 0] = np.clip(0.55 + noise, 0, 1)      # weathered copper with green patina tint
    rgba[..., 1] = np.clip(0.42 + 1.4 * noise, 0, 1)
    rgba[..., 2] = np.clip(0.30 + noise, 0, 1)
    rgba[..., 3] = mask                              # letters transparent (alpha 0)
    plt.imsave(path, rgba)
    return path


if __name__ == "__main__":
    main()
