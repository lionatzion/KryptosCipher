"""Letter map of the copper screen, with the provenance of every line.

Cipher side (left half seen from the courtyard), 28 lines:
- Lines 15-28 hold K3, its closing "?", and K4: 337 + 97 = 434 = 14 x 31.
  NSA notes that line 15 begins "END" (start of K3); the repository's CIA panel
  transcription puts K4 as 4 + 31 + 31 + 31 letters. Lines 25-28 are therefore
  documented; lines 15-24 at 31 letters each are inferred until checked.
- Lines 1-14 hold K1 and K2 (435 characters). Their breaks are unknown here.
Tableau side (right half, cut to read from the back), 28 lines: a header, rows
A-Z of the KRYPTOS alphabet shifted by row, and a repeated header; one extra L
ends line 15. This reconstruction is a HYPOTHESIS until checked against the
transcript; it agrees with two independent published facts (extra L at the end
of line 15, and HILL reading down the right column through that L).
"""
from __future__ import annotations

import json
from pathlib import Path

from kryptos.constants import K1_CIPHERTEXT, K2_CIPHERTEXT, K3_CIPHERTEXT, K4_CIPHERTEXT, KRYPTOS, STD

LINE = 31
HEADER = " " + (STD + STD)[:30]
TRANSCRIPT = Path(__file__).resolve().parent / "inputs" / "transcript.json"


def transcript():
    """Gwyn/Dunin line-by-line transcript, checked against the repository fixtures."""
    t = json.loads(TRANSCRIPT.read_text())
    cip = [l["text"] for l in t["cipher_side"]]
    if "".join(cip[:14]) != K1_CIPHERTEXT + K2_CIPHERTEXT or "".join(cip[14:]) != K3_CIPHERTEXT + K4_CIPHERTEXT:
        raise ValueError("Transcript does not match the K1-K4 fixtures")
    return t


def cipher_lines():
    return [{"line": l["line"], "text": l["text"], "provenance": "transcript"} for l in transcript()["cipher_side"]]


def tableau_lines():
    return [{"line": l["line"], "text": l["text"], "provenance": "transcript"} for l in transcript()["tableau_side"]]


def cipher_bottom_half():
    return cipher_lines()[14:]


def k4_cells():
    """(line, column) of each K4 position, zero-based column, 1-based line."""
    cells, k = {}, 0
    lines = cipher_lines()
    for entry in lines[24:]:                       # K4 starts after K3's "?" on line 25
        start = entry["text"].index("?") + 1 if entry["line"] == 25 else 0
        for col in range(start, len(entry["text"])):
            cells[k] = (entry["line"], col)
            k += 1
    assert k == 97 and "".join(lines[l - 1]["text"][c] for l, c in cells.values()) == K4_CIPHERTEXT
    return cells


def tableau_hypothesis():
    lines = [{"line": 1, "text": HEADER, "provenance": "hypothesis"}]
    for i, label in enumerate(STD):
        row = label + "".join(KRYPTOS[(i + j) % 26] for j in range(30))
        if label == "N":
            row += "L"                             # published extra L at the end of line 15
        lines.append({"line": i + 2, "text": row, "provenance": "hypothesis"})
    lines.append({"line": 28, "text": HEADER, "provenance": "hypothesis"})
    return lines


def tableau_letter(lines, line, col):
    text = lines[line - 1]["text"]
    if 0 <= col < len(text) and text[col] != " ":
        return text[col]
    return None


def letter_map():
    tab = tableau_lines()
    last = "".join(t["text"][-1] for t in tab[12:16])      # lines 13-16, rows L-O
    return {
        "units": "line 1 is the top line; column 0 is the first letter in reading order",
        "source": {k: transcript()[k] for k in ("source", "attribution", "retrieved", "note")},
        "cipher_side": {"lines": cipher_lines(), "seen_from_courtyard": "left half"},
        "tableau_side": {"lines": tab, "seen_from_courtyard": "right half",
                         "mirrored": "cut to read correctly from the back (CIA)"},
        "counts": {"cipher_characters": sum(len(l["text"]) for l in cipher_lines()),
                   "cipher_letters": sum(c.isalpha() for l in cipher_lines() for c in l["text"]),
                   "tableau_letters": sum(c.isalpha() for l in tab for c in l["text"]),
                   "cia_stated_letters": 1735},
        "reconstruction_matches_transcript": [l["text"] for l in tableau_hypothesis()] == [l["text"] for l in tab],
        "checks": {"last_letters_lines_13_16": last, "hill_check": last == "HILL",
                   "line15_tableau_length": len(tab[14]["text"])},
        "anomalies": [
            {"side": "cipher", "line": 15, "note": "Y, A, R of ENDYAHR raised (NSA, 1992)"},
            {"side": "tableau", "line": 15, "note": "extra L at line end (NSA, 1992)"},
            {"side": "cipher", "note": "K2 missing S (Sanborn, 2006), restored in corrected K2"}],
        "k4_cells": {k: list(v) for k, v in k4_cells().items()},
    }
