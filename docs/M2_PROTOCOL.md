# M2 measurement protocol

This protocol is specified before the M2 run. It extends our M1 plan, not an
additional course handout: no separate official M2 rubric is available here.

## What stays fixed

Both variants use the same Game, puzzle data, hint functions and per-game RNG.
The new policy, `last`, reveals the last incorrect or empty cell in entry order.
It neither draws a random number nor changes a solved word. Correct letters are
skipped; revealed letters are locked as before.

Three puzzles: the original 5x5 comb (11 cells), a fully crossed 3x3 word square
(9 cells), and a 7x7 comb (15 cells, including a seven-letter entry). These are
small test fixtures, not a representative sample of real crosswords.

## E0: behaviour

Compare HintResult and the entire snapshot, including Random.getstate(), after
every command. Cover all policies, all puzzles, wrong answers, erasure, locked
crossings, invalid commands and already solved entries. The benchmark also
compares each hint event/state for every seed in its configured batch before
starting measurements, then checks every timed batch against that final state.

## H1: one extension

Compare the three policy/dispatcher files with commit
`da07d62b9afd234586f7389f2e483dfdca5ee460`, the actual last committed source
before M2. Preserve the unified patch and count added/removed physical lines
(including spacing). Report the shared helper separately from each dispatcher.
Run the same two last-letter acceptance checks against the old and current code:
the old version should reject `last`, the new version should pass.

This is a source-change case study, not a timed developer study. It does not show
how long either author worked or prove that one approach is easier in general.
New grids, CLI support, tests and measurement scripts are outside this patch.
Strategy still needs an import/class and registry entry; it is not modification-free.

## H2: hint calls

Use three schedules on each puzzle:

- `mixed`: each entry receives first, random, last, word, random, in policy rounds;
- `random`: random hints for max-entry-length + 1 rounds across all entries;
- `repair`: the mixed schedule, starting from answers filled with X.

The final random rounds intentionally include no-ops. Entries share cells, so
some earlier calls may also be no-ops. Every scenario must solve the puzzle.
Preparation (including wrong answers) is outside the timer.

Default run: 7 fresh Python worker processes per case, sequentially launched.
Each worker performs 2 discarded warmup pairs and 5 measured pairs. The order
of variants is shuffled per pair using seed 2026 + worker index. Each batch
contains 256 games with seeds 2026 through 2281, reset for every batch.

Use perf_counter_ns. Collect garbage before each segment and disable automatic
collection only during timing. Accumulate complete timed batches until a sample
has at least 20 ms of timed work. Preparation, checksum, destruction and I/O are
outside those segments. Different samples may need different batch counts;
normalize by the actual hint count. This is not a continuous 20 ms loop.

## H3: construction and memory

Time batches of newly constructed games separately, with the same worker,
warmup, pairing and minimum-duration rules. Include Game, dispatcher, strategies,
Random(seed), empty cell dictionary and batch list; exclude puzzle definition
creation, import, startup and destruction.

Use separate fresh processes for tracemalloc: one paired batch per worker,
without timing or timing warmups. Record retained and peak Python-traced bytes
for 256 simultaneously live games, divided by 256. The shared puzzle exists
before tracing. Include the batch list. This is not RSS, total process memory
or a single object's shallow size.

## Analysis fixed in advance

For timing: compute a median per variant within each worker; report median and
inclusive Q1-Q3 of those 7 worker medians. Compute S/C in each trial pair,
then its median within each worker and finally the median across workers.
Do not treat individual games or the 35 pairs as independent replicates.
For memory: summarize the 7 per-worker values in the same descriptive way.

Keep all recorded samples, including slow ones. Report each case separately,
with no combined winner, p-values or causal claim about dispatch alone.
Do not compare the M1 and M2 absolute timings as a speedup experiment.
One machine, synthetic schedules and uncontrolled system load remain limitations.

## Reproduce

From the repository root, Python 3.10+ and standard library only:

```bash
python3 -m unittest discover -v
python3 -m scripts.extension_m2 --output results/m2-reproduced
python3 -m scripts.benchmark_m2 --workers 7 --repeats 5 --warmups 2 --games 256 --min-ms 20 --seed 2026 --output results/m2-timing-reproduced
```

The benchmark refuses a non-empty output directory. Original M1/M2 measurements
must not be overwritten when reproducing. Same seeds reproduce states, not times.

References carried forward from M1: [Strategy](https://refactoring.guru/design-patterns/strategy),
[pyperf measurement guidance](https://pyperf.readthedocs.io/en/latest/run_benchmark.html),
[tracemalloc](https://docs.python.org/3/library/tracemalloc.html).
The benchmark is stdlib code, not a pyperf run.
