# Kryptos K4 research update, December 12, 2026

[Download the interactive report](https://github.com/lionatzion/KryptosCipher/raw/refs/heads/main/research/december_20261212/Kryptos-K4-2026-12-12.html) and open the saved HTML file in a browser. It has
the ciphertext, 24 public plaintext positions, the results and citations, and
an offline lookup for a hypothetical additional letter. It sends no data.

## Decisions

| Experiment | Decision | Evidence |
|---|---|---|
| 1 | Exclude the direct decimal (5,4) recurrence with this catalog of ciphertext alphabets, either sign and an arbitrary plaintext permutation. | [Summary](results/catalog_summary.json) |
| 2 | In the same recurrence with unrestricted alphabets, 39 primers still fit. Ordinary keyword prefixes must each have at least 10 distinct letters. With both sides keyed this way, the larger count is at least 15 and their sum at least 26. | [Per primer bounds and witnesses](results/bounds.json) |
| 3 | Exclude periods below 23 under separate carved line phases and directions. Moving a single break anywhere in a known block still excludes periods below 21. | [Row models](results/rows.json) |
| 4 | Exclude the six specified affine projections through order five, allowing any inner alphabet. Alternating parity in general remains open. | [Recurrence audit](results/parity.json) |
| 5 | A confirmed letter at position 53 leaves at most 19 decimal primers. There are 27 individually incompatible pairs at 19 positions. | [Complete predictions](results/next_letter.json) |
| 6 | The public SolveKryptos reconstruction and the tested decimal method cannot both hold. Neither proposal is authenticated by this comparison. | [Conditional check](results/comparison.json) |

The experiments recovered no additional confirmed plaintext. They used no
language scoring or paid verifier. The [November roadmap](https://github.com/lionatzion/KryptosCipher/blob/2f87cdb3258471e50b282b90b3dd5f49afbc5cd4/docs/ACTIVE_ROADMAP.md)
supersedes the historical preference for period 27. The December work is a
standalone supplement using exactly the same 97 letters and anchor indices.
The original July ledger prefix remains byte identical. The December delta is
included as [12 appended records](results/ledger_delta.jsonl). The ledger
fields about P27 are inapplicable and are left empty or zero. A failed
hypothesis can be a successfully executed exclusion. A passed bounds experiment
does not imply K4 is solved.

The numbered protocol files describe the registered questions, controls and
limits. Ordinary keyword alphabets use the first occurrence of each letter
followed by unused A to Z letters. The shortest lengths are mathematical
bounds, not evidence that a constructed prefix was historically used. Witness
arrays in the bounds data give a completed alphabet, an arbitrary prefix and
its zero based start in that alphabet. Unknown segments are completed only for
checking the bound. No completed alphabet is ranked as a plaintext candidate.

## Reproduction

Use Python 3.11 or newer without optimization. No Python packages are required.
C++17 is needed for the compiled searches. Set CXX to a compiler path if needed.
Run these commands from the directory containing this README.

```sh
python3 audit.py
python3 audit.py --replay
python3 audit.py --replay --catalog
node check_report.cjs
```

The first command checks registrations, inputs, outputs and package hashes.
The second also replays the mathematical tests and their independent checks.
The third includes the complete dictionary run. Its all zero synthetic control
produces 1,235,464 equivalent hits, so allow several gigabytes of memory. The
original uncompressed results are about 515 MiB. The [results directory](results/) stores the original gzip stream in six numbered
parts. The audit joins them in memory and verifies the original hashes. To extract
the single file on macOS or Linux, run
`cat results/gromark.json.gz.part0[1-6] > gromark.json.gz`. The experiment 1 ledger hash applies
to the decompressed bytes. The slim summary describes that control without
printing every duplicate. This was a planted control, not a real K4 result.

The optional Node check exercises the embedded JavaScript using a minimal
document substitute. It checks all 1,898 lookups, the selector, shortcuts and
fixed letters. It does not check visual layout. To rebuild the HTML, run
`python3 make_report.py`. The catalog and fixed controls are included.
To regenerate them from the same system word list, run `python3 setup_inputs.py`
in a disposable copy with the stated web2 input hash. The frozen catalog is
sorted ASCII, LF terminated and gzip compressed. The 74 additional keywords
and procedures match the October project. The input list itself is not needed
for a replay. The registration scripts are provenance, not replay steps.

To repeat the conditional comparison, copy only the continuous text from
[the cited public proposal](https://solvekryptos.com/solution) to a local text
file and run `python3 compare.py < proposal.txt`. Match the normalized SHA256
against the recorded value. The original article is not redistributed.
Tests of hypothetical letters are conditional on current positions, and each
column only adds one letter to the 24. Intersecting nonempty single letter sets
cannot prove compatibility of a longer phrase. Multiple letters share the same
two alphabet permutations, so they must be tested jointly.

The scripts were run with Python 3.13.7 and Apple Clang 21.0.0. The main
report gives the primary sources, historical caveats and next evidence needed.
