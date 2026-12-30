"""Parametric S-shaped screen: two vertical circular arcs of opposite curvature.

Local frame: x east, y north, z up, feet. Arc length s runs 0..L from the left end
to the right end as seen from the courtyard (front). The cipher half is s < L/2;
the tableau half is s > L/2 and is mirrored (it reads from the back), so its first
column sits at the right end. The front normal of the chord faces local south;
`front_azimuth` rotates the model for site renders and sun times only.

Every dimension is a parameter with a stated range. Nothing here is measured.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import cos, pi, radians, sin

import numpy as np

LINES, COLS = 28, 31
EPS = 1e-4


@dataclass(frozen=True)
class Screen:
    length: float = 20.0        # ft, arc length of the whole screen
    height: float = 12.0        # ft
    bend_deg: float = 45.0      # turning angle of each half; 0 = flat
    hand: int = 1               # +1: first half turns left (CCW) seen from above
    margin_tb: float = 0.75     # ft above the top line and below the bottom line
    margin_side: float = 0.5    # ft at each outer end
    mid_gap: float = 0.25       # ft each side of the midpoint without letters
    base: float = 0.0           # ft, bottom edge above ground
    front_azimuth: float = 180  # deg clockwise from north (site renders only)

    def segments(self):
        """[(start_xy, heading, curvature, seg_len)] in the local frame."""
        half = self.length / 2
        k = self.hand * radians(self.bend_deg) / half
        p0, h0 = np.array([0.0, 0.0]), 0.0
        p1, h1 = _advance(p0, h0, k, half)
        return [(p0, h0, k, half), (p1, h1, -k, half)]

    # ----------------------------------------------------------- cell geometry
    @property
    def col_pitch(self):
        return (self.length / 2 - self.mid_gap - self.margin_side) / COLS

    @property
    def line_pitch(self):
        return (self.height - 2 * self.margin_tb) / LINES

    @property
    def text_top(self):
        return self.base + self.height - self.margin_tb

    def cell_center_s(self, side, col):
        if side == "cipher":
            return self.margin_side + (col + 0.5) * self.col_pitch
        return self.length - self.margin_side - (col + 0.5) * self.col_pitch

    def cell_center_z(self, line):
        return self.text_top - (line - 0.5) * self.line_pitch

    def point(self, s, z):
        """3-D local point and unit tangent at arc length s, height z."""
        segs = self.segments()
        n = 0 if s <= self.length / 2 else 1
        p0, h0, k, _ = segs[n]
        ds = s - (0 if n == 0 else self.length / 2)
        p, h = _advance(p0, h0, k, ds)
        return np.array([p[0], p[1], z]), np.array([cos(h), sin(h), 0.0])

    def cell_of(self, seg, s, z):
        """Map hit coordinates to (side, line, col) or None, vectorized."""
        line = np.floor((self.text_top - z) / self.line_pitch).astype(int) + 1
        if seg == 0:
            col = np.floor((s - self.margin_side) / self.col_pitch).astype(int)
            ok = (s >= self.margin_side) & (s <= self.length / 2 - self.mid_gap)
        else:
            col = np.floor((self.length - self.margin_side - s) / self.col_pitch).astype(int)
            ok = (s >= self.length / 2 + self.mid_gap) & (s <= self.length - self.margin_side)
        ok &= (line >= 1) & (line <= LINES) & (col >= 0) & (col < COLS)
        return line, col, ok


def _advance(p0, h0, k, s):
    if abs(k) < 1e-12:
        return p0 + s * np.array([cos(h0), sin(h0)]), h0
    return p0 + np.array([sin(h0 + k * s) - sin(h0), -cos(h0 + k * s) + cos(h0)]) / k, h0 + k * s


def cast(screen: Screen, origins, dirs):
    """First screen hit for each ray (origins and unit dirs: (N, 3)).

    Returns dict of arrays: seg (-1 none), s, z, t. Roots at t <= EPS are ignored,
    so a ray leaving a point on the screen does not hit its own start.
    """
    n = len(origins)
    best_t = np.full(n, np.inf)
    best_seg = np.full(n, -1)
    best_s = np.full(n, np.nan)
    best_z = np.full(n, np.nan)
    ox, oy, oz = origins[:, 0], origins[:, 1], origins[:, 2]
    ux, uy, uz = dirs[:, 0], dirs[:, 1], dirs[:, 2]
    lo, hi = screen.base, screen.base + screen.height
    for seg, (p0, h0, k, seglen) in enumerate(screen.segments()):
        s_offset = 0 if seg == 0 else screen.length / 2
        if abs(k) < 1e-12:
            # straight segment: p0 + s*(cos h0, sin h0); solve o + t u = p0 + s d
            dx, dy = cos(h0), sin(h0)
            det = ux * (-dy) - uy * (-dx)
            with np.errstate(divide="ignore", invalid="ignore"):
                rx, ry = p0[0] - ox, p0[1] - oy
                t = (rx * (-dy) - ry * (-dx)) / det
                s = (ux * ry - uy * rx) / det
            cands = [(t, s)]
        else:
            r = 1 / abs(k)
            c = p0 + np.array([-sin(h0), cos(h0)]) / k
            vx, vy = ox - c[0], oy - c[1]
            a = ux * ux + uy * uy
            b = 2 * (ux * vx + uy * vy)
            cc = vx * vx + vy * vy - r * r
            disc = b * b - 4 * a * cc
            with np.errstate(divide="ignore", invalid="ignore"):
                sq = np.sqrt(np.where(disc >= 0, disc, np.nan))
                cands = []
                for sign in (-1, 1):
                    t = (-b + sign * sq) / (2 * a)
                    hx, hy = ox + t * ux - c[0], oy + t * uy - c[1]
                    psi = np.arctan2(k * hx, -k * hy)
                    ang = np.mod(psi - h0, 2 * pi)
                    s = np.where(k > 0, ang / k, np.where(ang == 0, 0.0, (2 * pi - ang) / abs(k)))
                    cands.append((t, s))
        for t, s in cands:
            z = oz + t * uz
            ok = (t > EPS) & (s >= -1e-9) & (s <= seglen + 1e-9) & (z >= lo) & (z <= hi) & (t < best_t)
            ok &= np.isfinite(t)
            best_t = np.where(ok, t, best_t)
            best_seg = np.where(ok, seg, best_seg)
            best_s = np.where(ok, s + s_offset, best_s)
            best_z = np.where(ok, z, best_z)
    return {"seg": best_seg, "s": best_s, "z": best_z, "t": best_t}


def direction_grid(step_deg=1.0):
    """Unit vectors on an azimuth/elevation grid in the local frame."""
    az = np.radians(np.arange(0, 360, step_deg))
    el = np.radians(np.arange(-90 + step_deg, 90, step_deg))
    A, E = np.meshgrid(az, el, indexing="ij")
    return np.stack([np.cos(E) * np.sin(A), np.cos(E) * np.cos(A), np.sin(E)], axis=-1).reshape(-1, 3)


def to_site(screen: Screen, xyz):
    """Rotate local coordinates so the front faces `front_azimuth` (local front = 180)."""
    a = radians(screen.front_azimuth - 180)
    x, y = xyz[..., 0], xyz[..., 1]
    out = np.array(xyz, dtype=float, copy=True)
    out[..., 0] = x * cos(a) + y * sin(a)
    out[..., 1] = -x * sin(a) + y * cos(a)
    return out


def to_local_dir(screen: Screen, v):
    """Inverse rotation for direction vectors given in site (east, north, up)."""
    a = -radians(screen.front_azimuth - 180)
    v = np.asarray(v, dtype=float)
    out = v.copy()
    out[..., 0] = v[..., 0] * cos(a) + v[..., 1] * sin(a)
    out[..., 1] = -v[..., 0] * sin(a) + v[..., 1] * cos(a)
    return out


def grid_screens(lengths=(18.0, 20.0, 22.0), heights=(10.0, 11.0, 12.0),
                 bends=(15, 30, 45, 60, 75, 90, 105, 120), margins_tb=(0.5, 1.0),
                 margins_side=(0.25, 0.75), gaps=(0.0, 0.5)):
    base = Screen()
    for L in lengths:
        for H in heights:
            for b in bends:
                for mt in margins_tb:
                    for ms in margins_side:
                        for g in gaps:
                            yield replace(base, length=L, height=H, bend_deg=b,
                                          margin_tb=mt, margin_side=ms, mid_gap=g)
