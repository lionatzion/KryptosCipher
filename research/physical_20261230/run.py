"""Overlay study runner (PROTOCOL.md).

python -m research.physical_20261230.run validate --output FILE
python -m research.physical_20261230.run k4 --output FILE [--tableau transcript.json]
python -m research.physical_20261230.run letter-map --output FILE
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import time

import numpy as np

from . import overlay as ov
from .geometry import Screen, cast, direction_grid, grid_screens
from .layout import letter_map, tableau_hypothesis, tableau_lines
from .solar import sun_vector

HERE = Path(__file__).resolve().parent
DIRS = direction_grid(1.0)
_STATE = {}


def _init(tableau_lines):
    _STATE["grids"] = ov.tableau_grids(tableau_lines)
    _STATE["targets"] = ov.targets()
    _STATE["perms"] = ov.relabelings(200)


def _one(screen):
    r = ov.screen_sweep(screen, DIRS, _STATE["grids"], _STATE["targets"], _STATE["perms"])
    r["screen"] = screen.__dict__
    return r


def run_k4(output, tableau_lines, source):
    screens = list(grid_screens())
    t0 = time.time()
    with Pool(initializer=_init, initargs=(tableau_lines,)) as pool:
        rows = pool.map(_one, screens, chunksize=4)
    variants = list(rows[0]["variants"])
    summary = {}
    for v in variants:
        k4_max = max(r["variants"][v]["k4_max"] for r in rows)
        ctrl = np.max([r["variants"][v]["control_max"] for r in rows], axis=0)
        summary[v] = {"k4_max": k4_max,
                      "k4_full_screens": sum(r["variants"][v]["k4_full"] for r in rows),
                      "k4_best_ratio": max(r["variants"][v]["k4_best_ratio"] for r in rows),
                      "control_max_median": float(np.median(ctrl)), "control_max_max": int(ctrl.max()),
                      "controls_ge_k4": int((ctrl >= k4_max).sum()),
                      "rank_upper_tail": round((1 + int((ctrl >= k4_max).sum())) / 201, 4)}
    overall_ctrl = np.max([[r["variants"][v]["control_max"] for v in variants] for r in rows], axis=(0, 1))
    overall_k4 = max(s["k4_max"] for s in summary.values())
    support = any((s["k4_max"] >= 20 or s["k4_full_screens"] > 0) for s in summary.values())
    top = sorted(((r["variants"][v]["k4_max"], v, i) for i, r in enumerate(rows) for v in variants),
                 reverse=True)[:10]
    out = {"experiment": "physical overlay", "tableau_source": source, "screens": len(rows),
           "directions": len(DIRS), "controls": 200, "summary": summary,
           "overall": {"k4_max": overall_k4, "control_max_median": float(np.median(overall_ctrl)),
                       "control_max_max": int(overall_ctrl.max()),
                       "controls_ge_k4": int((overall_ctrl >= overall_k4).sum())},
           "support_rule_met": support,
           "top10": [{"m": m, "variant": v, "screen": rows[i]["screen"],
                      "direction_index": rows[i]["variants"][v]["best_direction_index"],
                      "direction_local": DIRS[rows[i]["variants"][v]["best_direction_index"]].round(5).tolist()}
                     for m, v, i in top],
           "per_screen": rows, "seconds": round(time.time() - t0, 1), "provenance": provenance()}
    out["top10_sun_times"] = sun_times([t["direction_local"] for t in out["top10"]])
    Path(output).write_text(json.dumps(out, indent=1, sort_keys=True, default=_default) + "\n")
    print(json.dumps({k: out[k] for k in ("overall", "support_rule_met", "seconds")}))


def sun_times(local_dirs, year=1990, step_min=2, tol_deg=0.5):
    """Front azimuths (both S hands) and 1990 times whose sun direction matches."""
    t0 = datetime(year, 1, 1, tzinfo=timezone.utc)
    times, vecs = [], []
    for k in range(0, 365 * 24 * 60, step_min):
        t = t0 + timedelta(minutes=k)
        v = sun_vector(t)
        if v[2] > 0:
            times.append(t)
            vecs.append(v)
    V = np.array(vecs)
    out = []
    cos_tol = np.cos(np.radians(tol_deg))
    for d in local_dirs:
        hits = []
        for hand, dd in ((1, np.array(d)), (-1, np.array([d[0], -d[1], d[2]]))):
            for az in range(360):
                a = np.radians(az - 180)
                site = np.array([dd[0] * np.cos(a) + dd[1] * np.sin(a), -dd[0] * np.sin(a) + dd[1] * np.cos(a), dd[2]])
                close = np.nonzero(V @ site >= cos_tol)[0]
                if len(close):
                    hits.append({"hand": hand, "front_azimuth": az, "matching_times": len(close),
                                 "first": times[close[0]].isoformat(), "last": times[close[-1]].isoformat()})
        out.append({"direction_local": d, "orientations_with_sun_match": len(hits), "examples": hits[:5]})
    return out


def validate(seed=2026123011):
    rng = random.Random(seed)
    grids = ov.tableau_grids()
    planted = []
    for trial in range(40):
        screen = Screen(length=rng.choice([18.0, 20.0, 22.0]), height=rng.choice([10.0, 12.0]),
                        bend_deg=rng.choice([45, 75, 105, 120]))
        line, col, _ = ov.overlay_cells(screen, DIRS)
        codes = ov.codes_for(line, col, grids)["letter"]
        h = (codes != ov.NONE).sum(axis=0)
        good = np.nonzero(h >= 10)[0]
        if not len(good):
            continue
        d = int(rng.choice(list(good)))
        target = np.where(codes[:, d] != ov.NONE, codes[:, d], np.array([rng.randrange(26) for _ in range(24)]))
        r = ov.best_matches(codes, target[None])
        planted.append({"trial": trial, "h": int(h[d]), "max_m": int(r["max_m"][0]), "full": bool(r["full"][0])})
    # independent solar check against pysolar (azimuth; elevation above 20 deg)
    try:
        from pysolar.solar import get_altitude, get_azimuth
        from .solar import SITE_LAT, SITE_LON, sun_position
        worst = [0.0, 0.0]
        for _ in range(500):
            t = datetime(1990, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=rng.randrange(60 * 24 * 365 * 30))
            az, el = sun_position(t)
            if el < 20:
                continue
            worst[0] = max(worst[0], abs((az - get_azimuth(SITE_LAT, SITE_LON, t) + 180) % 360 - 180))
            worst[1] = max(worst[1], abs(el - get_altitude(SITE_LAT, SITE_LON, t)))
        solar = {"max_azimuth_diff_deg": round(worst[0], 4), "max_elevation_diff_deg_above_20": round(worst[1], 4),
                 "note": "pysolar includes refraction; this engine does not"}
    except ImportError:
        solar = {"note": "pysolar not installed; solar cross-check skipped"}
    out = {"planted": planted, "planted_all_full": all(p["full"] and p["max_m"] >= p["h"] for p in planted),
           "solar_vs_pysolar": solar}
    return out


def provenance():
    files = ["PROTOCOL.md", "solar.py", "layout.py", "geometry.py", "overlay.py", "run.py", "inputs/transcript.json"]
    return {"python": sys.version.split()[0], "numpy": np.__version__,
            "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in files}}


def _default(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    raise TypeError(type(x))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("validate", "k4", "letter-map"))
    ap.add_argument("--output", required=True)
    ap.add_argument("--tableau", choices=("transcript", "reconstruction"), default="transcript")
    args = ap.parse_args(argv)
    if args.cmd == "validate":
        out = validate()
        Path(args.output).write_text(json.dumps(out, indent=1, default=_default) + "\n")
        print(json.dumps({"planted": len(out["planted"]), "planted_all_full": out["planted_all_full"],
                          "solar": out["solar_vs_pysolar"]}))
    elif args.cmd == "letter-map":
        Path(args.output).write_text(json.dumps(letter_map(), indent=1) + "\n")
    else:
        if args.tableau == "reconstruction":
            run_k4(args.output, tableau_hypothesis(), "reconstruction (layout.py)")
        else:
            run_k4(args.output, tableau_lines(), "transcript (inputs/transcript.json), identical to reconstruction")


if __name__ == "__main__":
    main()
