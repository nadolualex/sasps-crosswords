# Crosswords: Strategy or if/elif?

Nadolu Alex and Dalya Tobescu. SASPS, milestone 2.

Same crossword, two versions. The grid, the rules, and the hint algorithms are shared. The only difference is how the game picks a hint: `if/elif`, or the Strategy pattern.

M2 adds a fourth hint policy, two puzzles, an extension case study, and separate-process timing and memory measurements. The final analysis and paper are for M3.

## Run

Python 3.10 or newer. The game, the tests, and the benchmark use only the standard library.

## Web interface

Run the browser interface:

```bash
python3 -m crosswords.web --variant strategy --puzzle patterns --seed 42 --port 8000
```

Open `http://127.0.0.1:8000`. The grid is rendered as individual boxes, with
separate controls for answers and hints. Use `Ctrl+C` in the terminal to stop
the server.

```bash
python3 -m crosswords --variant strategy --seed 42
python3 -m crosswords --variant conditional --seed 42
```

Commands: `clues`, `show`, `answer 1A CAL`, `hint 2A random`, `quit`.

Hint policies are `first`, `random`, `word`, and `last` (new in M2). They reveal the first unresolved cell, a random unresolved cell, all unresolved cells, or the last unresolved cell. A cell is unresolved if it is empty or wrong. A `-` in an answer clears that cell.

- A hinted letter stays locked. An answer that contradicts it is rejected.
- A hint fixes wrong letters and leaves correct ones alone.
- A hint on a solved word does nothing, and does not draw a random number.
- The grid is won when every playable cell is correct.

Demo, no typing. It solves the grid:

```bash
python3 -m crosswords --variant conditional --seed 42 --demo
python3 -m crosswords --variant strategy --seed 42 --demo
```

The default grid is 5×5, with four entries: CAL, DOR, LAC, and CODUL. M2 also has `square` (3×3, fully crossed) and `program` (7×7, with a seven-letter vertical word).

Try the M2 demo, including `last`, on either variant:

```bash
python3 -m crosswords --variant conditional --puzzle square --seed 42 --demo
python3 -m crosswords --variant strategy --puzzle square --seed 42 --demo
```

Keep the whole command on one line. Without `--demo`, enter commands at the `>` prompt. Exit with `quit`.

## Tests and timings

```bash
python3 -m unittest discover -v
python3 -m scripts.extension_m2 --output results/m2-extension-reproduced
python3 -m scripts.benchmark_m2 --workers 7 --repeats 5 --warmups 2 --games 256 --min-ms 20 --seed 2026 --output results/m2-timing-reproduced
```

The benchmark refuses a non-empty output directory. Times change from run to run; the state/RNG checksums should not. It measures hint calls and construction separately. Python-traced memory is measured in different processes, with no tracing during timing.

The M2 run has 9 hint scenarios, 7 fresh processes per case, and raw data in [`results/m2/measurements/`](results/m2/measurements/). Read the [M2 report](docs/M2.md) and [measurement protocol](docs/M2_PROTOCOL.md) for what was measured and what was not. No universal performance or maintainability claim follows from these small examples.

The web interface also has a 7×7 design-pattern crossword:

```bash
python3 -m crosswords.web --variant strategy --puzzle patterns --seed 42 --port 8000
```

A separate benchmark run on this computer is stored in
[`results/m2-this-pc/`](results/m2-this-pc/). It is a new replication and must
not be combined with the original M2 timings as a before/after experiment.

The [M1 measurements](results/m1/REPORT.md) are preserved unchanged. The older `scripts.benchmark` can still reproduce that workload; its numbers are not a before/after speedup baseline for M2.

## Slides

The [M2 PowerPoint](presentation/m2/SASPS_M2_Crosswords.pptx) has 12 slides with speaker notes, planned for 9 minutes 30 seconds. The [PDF](presentation/m2/SASPS_M2_Crosswords_slides.pdf) is a preview from the same layout, not a PowerPoint rendering or the M3 paper.

The supplied [M1 PowerPoint](presentation/SASPS_M1_Crosswords.pptx) is unchanged. Its older PDF and generator are not an exact copy of that imported deck. Do not run `scripts.build_presentation` on the current checkout to rebuild M1: it would replace the supplied file. M1 results and its legacy verifier belong to the historical source version.

Rebuild needs `python-pptx`, `reportlab`, and `pypdf`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install python-pptx reportlab pypdf
.venv/bin/python -m scripts.build_presentation_m2
.venv/bin/python -m scripts.verify_m2
```

`verify_m2` runs tests and all six demos, recomputes summaries from raw pairs, verifies state/RNG checksums, rechecks the extension against its baseline, checks slides/notes, and writes `results/m2/validation.json`. It also confirms that the original M1 results and presentation files have not changed. It does not rerun the timing experiment.

## Layout

| Path | What is there |
|---|---|
| `crosswords/` | engine, grid, policies, both ways of picking a hint |
| `tests/` | rules, errors, and checks that the two versions match |
| `scripts/` | benchmark, code counts, slide builder, release check |
| `results/m1/` | raw timings and the M1 reports |
| `results/m2/` | extension patch, raw timing/memory data, validation and demos |
| `docs/` | methodology, architecture, plan, contributions |
| `presentation/` | supplied M1 deck; separate M2 PPTX, PDF and manifest in `m2/` |

Code: https://github.com/nadolualex/sasps-crosswords. `M1` is the earlier tagged snapshot; later M1 refinements are on main. The M2 extension baseline is commit `da07d62`, immediately before the M2 work. The M2 work is on main; there is no `M2` tag yet. The course handout is not in the repo.

Individual task ownership is not recorded here; the [contributions register](docs/CONTRIBUTIONS.md) still needs the authors' actual allocation.
