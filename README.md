# KryptosCipher

A reproducible Python workbench for investigating Kryptos K4, the final
97-character passage on Jim Sanborn's sculpture.

**December 30, 2026.** The project has 24 confirmed letters. The encryption
method and the other 73 letters remain unverified.

[Read the December 30 exact eliminations](research/exact_families_20261230/README.md) ·
[See the 3D sunlight model](research/physical_20261230/README.md) ·
[Read the joint solver and randomized controls](research/joint_gromark_20261218/README.md) ·
[Read the December findings](research/december_20261212/README.md) ·
[Download the interactive clue checker](https://github.com/lionatzion/KryptosCipher/raw/refs/heads/main/research/december_20261212/Kryptos-K4-2026-12-12.html) ·
[Browse the evidence](research/december_20261212/results/)

The [December 30 study](research/exact_families_20261230/README.md) tests seven
families that earlier work had not covered. Sanborn's clues name ciphertext letters,
so standard transpositions (columnar, rail fence, decimation) cannot be combined
with any letter-wise substitution. Short periodic keys stay impossible even with
three key interruptions anywhere. Compound two-keyword keys, mixed KRYPTOS/STD
layers, 2×2 and 3×3 Hill, ciphertext autokey to lag 70, Porta, Enigma-type machines
and Playfair-family final layers are excluded within stated scopes. 256 matched
controls show K4 behaves like random text under every one of these families.

A [physical model](research/physical_20261230/README.md) adds a verified
line-by-line letter map, a solar model for the site, a parametric 3D screen and a
Blender scene. Light passing through the tableau onto K4's crib letters showed no
signal across 576 assumed screen shapes; measured geometry would make the test
decisive. Both physical anomalies (raised YAR and the extra L) sit on line 15.

The December 12 study rules out the tested catalog of 617,732 ciphertext alphabets
under a specific decimal Gromark rule, even with an arbitrary plaintext
alphabet. Allowing two unrestricted alphabets leaves 39 possible five digit
primers. If a new letter were confirmed at position 53, at most 19 of those
primers could remain. These are conditional tests of the model.

The new joint solver checks multiple proposed letters using the same two alphabet
permutations. All 25.7 million checks in its registered randomized comparison
completed: 19 of 128 shuffled controls and 27 of 128 uniform controls had at most
K4's 39 surviving seeds. The seed count alone gives limited support for this model.
No additional plaintext was recovered.

Open the downloaded HTML file in a browser to try all 1,898 possible new
letter and position pairs offline. Each HTML query tests one additional letter;
use the [joint solver](research/joint_gromark_20261218/README.md#use-and-reproduction)
for multiple letters or phrases.

## Where the project stands

| Area | Current status |
|---|---|
| K1–K3 | Expected plaintexts and exact ciphertext round trips pass, including both carved and corrected K2 |
| K4 plaintext | 24 public anchor letters; the remaining 73 positions are unconfirmed |
| Implementation | Anchor constraints, both substitution/transposition orders, explicit key completion budgets, diagnostics and separate scoring windows |
| Validation | 94 project tests, independent Python/C++ checks of 74,022 single-letter cells, and CI on Python 3.11 and 3.13 |
| Language scoring | Scorer and matched controls implemented; production English calibration still requires an external quadgram count table |
| December tests | Six registered experiments, including keyword bounds, line breaks, parity and a conditional check of a published proposal |
| Joint solver and controls | All 39 baseline seeds reproduced; 128 shuffles and 128 uniform controls scanned over all 100,000 seeds each |
| December 30 exact families | Seven registered experiments, planted positives, independent cross-checks and 256 matched controls; prior Astra and December results reproduced |

The four confirmed anchors are fixed at these **one-based positions**. Code uses
zero-based indices.

| Plaintext | Positions | Ciphertext |
|---|---|---|
| EAST | 22–25 | FLRV |
| NORTHEAST | 26–34 | QQPRNGKSS |
| BERLIN | 64–69 | NYPVTT |
| CLOCK | 70–74 | MZFPK |

The [research dossier](docs/RESEARCH_DOSSIER.md) separates creator statements and
archive history from locally tested models. It records the Alexanderplatz World
Clock identification. That referent does not establish a 24-step key generator.
YAR, the extra L and sculpture geometry remain physical research leads requiring
an explicit, testable interpretation.

## Verified results and their limits

| Finding | What the result actually covers |
|---|---|
| Direct periods 1–26 conflict with the anchors | Original alignment, STD/STD or KRYPTOS/KRYPTOS alphabets, Vigenere, Beaufort and variant Beaufort; no added masking or transposition |
| A constant gap between intact crib blocks does not rescue periods 1–23 | Every relative phase in those six fixed tableau conventions |
| The tested numeric World Clock catalog has no exact anchor match | 243,648 schedule/route configurations; other clock constructions remain open |
| The tested base-12 recurrence has no exact fit | 1,492,992 model/primer checks across six defined models, five-digit primers and fixed taps (5,4) |
| Period 27 is compatible but not established | The 24 anchors occupy distinct residues, giving zero independent repeat checks and leaving three free key values |
| Crib parity is an observed relation | It does not prove that the whole key alternates parity or identify the order of cipher layers |
| Standard transpositions contradict the clue wording | Columnar widths 2–48, rail fence 2–75 rails, decimation mod 97; any letter-wise substitution in either order |
| Interrupted periodic keys still fail | Fixed STD/KRYPTOS tableaux, periods 1–19 with up to three key jumps anywhere |
| Compound and stacked keys fail where testable | Every two-key pair with at least two checks; mixed-alphabet layers wherever chance survival is below 5% |
| Hill 2×2, 3×3 and linear 4×4 fail | Direct alignment, STD or KRYPTOS numbering, every block offset; n ≥ 5 is untestable from the cribs |
| Porta, Enigma-type and Playfair-family ciphers fail | Fixed points S→S and K→K, and all 26 letters present in K4 |

The [hypothesis ledger](docs/HYPOTHESIS_LEDGER.json) gives assumptions and evidence
for each exclusion. The [executed November evidence](out/november_20261123/README.md)
contains commands, outputs, controls and hashes. These are bounded conclusions,
not an elimination of all classical or multilayer ciphers.

The earlier preferred period 27 model, function-word acceptance rules and lamp
clock interpretation are no longer active guidance. The claimed Gemini campaign
of 61.8 million configurations has not been reproduced here and is not counted as
local evidence. Historical candidate scores are not validated English rankings.
See the [retired claims](docs/RETIRED_CLAIMS.md) for the corrections.

## Run the workbench

Use Python 3.11 or newer. Run these commands from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m unittest discover -s tests -v
python -m kryptos verify
python -m kryptos diagnostics --output out/local/diagnostics.json
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead. The
`kryptos` package uses the standard library; the full tests and research audits
also use NumPy and JSON Schema validation, installed by the `test` extra.

`verify` checks K1, carved K2, corrected K2 and K3. It does not verify a K4 answer.
The root `python kryptos_analysis.py verify` command provides the same interface
after installation.

Reproduce the recorded audits without overwriting the committed evidence:

```bash
python -m research.verify_report_claims --output out/local/independently_checked.json
python -m research.review_checks --output out/local/review_checks.json
python -m research.november_audit --output out/local/algebraic_audit.json
python -m kryptos clock --routes grids --output out/local/clock.json
```

For search options, run `python -m kryptos --help`. Scored searches require
`--quadgrams /path/to/english_quadgrams.txt`. No English corpus is bundled.
Without it, output is unscored enumeration order. Searches that reach a budget
report `complete: false`; they must not be reported as exhaustive exclusions.

## Next experiments

The [research roadmap](docs/ACTIVE_ROADMAP.md) links the new results to
the November proposals. Further work should focus on independently sourced
alphabet construction, measured panel geometry or a new authenticated
plaintext letter. Multiple interruptions within the known passages still
need a rule that determines where they occur.

The [December reproduction guide](research/december_20261212/README.md#reproduction)
covers the separate Python and C++ checks, including planted examples.
The [joint solver guide](research/joint_gromark_20261218/README.md) adds simultaneous
clue queries and full randomized replay. The seed-count comparison supplies no
strong reason by itself to prioritize unrestricted Gromark over other open models.

## Evidence required from a new experiment

- Freeze the model, input hashes, parameters, budget and seeds before inspecting
  K4 results. Demonstrate recovery on novel synthetic messages and keys.
- Enforce the known anchors and report free parameters. Collision counts describe
  evidence strength; they are not a hard rejection rule for a consistent model.
- Keep quadgram windows separate: 64 entirely unknown, 12 crossing an anchor
  boundary, 18 entirely within anchors, and 94 in the full text. Do not splice the
  73 unknown letters together to invent adjacencies.
- Compare the complete search with both histogram-preserving shuffles and uniform
  controls under the same budgets. Do not transfer an old score cutoff to a new
  corpus or scoring method.
- `--evaluation-holdout` withholds BERLINCLOCK from fitting, but both public cribs
  influenced the research. It is not an untouched blind test.
- Require ciphertext reconstruction and independently supported plaintext. A
  round trip or a fluent sentence produced by a flexible model is not a solution.

No command submits candidates to an external verifier or incurs verification fees.

## Project navigation

| Path | Purpose |
|---|---|
| [src/kryptos/](src/kryptos/) | Current primitives, constraints, scoring, diagnostics and command line interface |
| [tests/](tests/) | Known answers, synthetic recovery controls and research regressions |
| [docs/ACTIVE_ROADMAP.md](docs/ACTIVE_ROADMAP.md) | Current next experiments |
| [docs/RESEARCH_DOSSIER.md](docs/RESEARCH_DOSSIER.md) | Source references, interpretation and methodological limits |
| [docs/HYPOTHESIS_LEDGER.json](docs/HYPOTHESIS_LEDGER.json) | Scoped exclusions, open models and unverified reports |
| [out/november_20261123/](out/november_20261123/) | Recorded audit outputs and provenance manifest |
| [December study](research/december_20261212/README.md) | Clue checker, calculations, protocols, controls and replay instructions |
| [Joint solver study](research/joint_gromark_20261218/README.md) | Shared alphabet constraints, 256 randomized controls, validation and replay |
| [Exact families study](research/exact_families_20261230/README.md) | Transpositions under clue wording, interrupted and compound keys, Hill, autokey, structural exclusions |
| [Physical model](research/physical_20261230/README.md) | Letter map, solar model, parametric 3D screen, Blender renders and the overlay test |
| [research/](research/) | Reproduction scripts and earlier experiment implementations |
| [docs/LEGACY_ARTIFACTS.md](docs/LEGACY_ARTIFACTS.md) | File-specific treatment of older scripts, notebooks and exports |

Older notes and results are retained for provenance, not as current instructions.
The export audit distinguishes 110 rows requiring phase 26, 155 reproducing at
phase 0, and two incomplete records. These are consistency findings, not candidate
solutions. Start new work from this README, the active roadmap and the ledger.
