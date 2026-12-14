# M2 measurements

Recorded 2026-12-14T13:47:53.694025+00:00. 7 fresh processes per case; 5 measured pairs and 2 warmup pairs per timing worker. 256 games per batch; at least 20 ms of accumulated timed work per sample. Warmups and process startup are excluded.

Each process contributes one median, not a set of independent observations per game. Q1-Q3 below describes the worker medians. Ratios are computed within pairs, then median within each worker, then median across workers.

## Hint calls

| Puzzle / workload | if/elif median [Q1-Q3], us | Strategy median [Q1-Q3], us | Paired S/C |
|---|---:|---:|---:|
| demo / mixed | 1.621 [1.615-1.647] | 1.683 [1.674-1.705] | 1.037 |
| demo / random | 1.610 [1.605-1.618] | 1.641 [1.637-1.680] | 1.023 |
| demo / repair | 1.627 [1.610-1.634] | 1.691 [1.685-1.707] | 1.038 |
| square / mixed | 1.478 [1.477-1.479] | 1.531 [1.527-1.548] | 1.033 |
| square / random | 1.536 [1.532-1.590] | 1.593 [1.584-1.621] | 1.034 |
| square / repair | 1.489 [1.485-1.501] | 1.544 [1.536-1.555] | 1.034 |
| program / mixed | 1.623 [1.619-1.630] | 1.677 [1.672-1.693] | 1.033 |
| program / random | 1.597 [1.581-1.604] | 1.624 [1.620-1.638] | 1.025 |
| program / repair | 1.641 [1.639-1.658] | 1.704 [1.696-1.716] | 1.034 |
| expert / mixed | 2.123 [2.116-2.135] | 2.171 [2.167-2.180] | 1.027 |
| expert / random | 2.031 [2.026-2.034] | 2.073 [2.070-2.089] | 1.022 |
| expert / repair | 2.142 [2.132-2.149] | 2.186 [2.183-2.193] | 1.024 |
| patterns / mixed | 1.923 [1.907-1.925] | 1.962 [1.956-1.969] | 1.037 |
| patterns / random | 1.942 [1.923-1.944] | 1.978 [1.975-1.988] | 1.026 |
| patterns / repair | 1.928 [1.910-1.934] | 1.987 [1.984-2.009] | 1.033 |

Times include context creation, dispatch, selection and mutation. They do not numerically isolate dispatch. Preparation, validation, checksums, I/O and game destruction are outside the timed regions. The schedules deliberately include hints on already solved words.

## Construction and Python-traced memory

| Puzzle | if/elif us/game | Strategy us/game | S/C | if/elif retained B/game | Strategy retained B/game |
|---|---:|---:|---:|---:|---:|
| demo | 9.030 | 9.348 | 1.030 | 4688.2 | 5200.2 |
| square | 8.381 | 8.702 | 1.038 | 4280.2 | 4792.2 |
| program | 9.918 | 10.231 | 1.030 | 4944.2 | 5456.2 |
| expert | 15.427 | 15.616 | 1.018 | 10112.2 | 10624.2 |
| patterns | 10.010 | 10.238 | 1.028 | 4944.2 | 5456.2 |

Construction includes a dispatcher, Random(seed), cell dictionary and Game for every instance, plus the batch list. Puzzle definitions are shared and created before measurement. Tracemalloc runs in separate workers, never during timing. Retained/peak bytes cover traced Python allocations, not RSS or all native memory. Peak summaries are in summary.json.

## Limits

One machine, one interpreter, three hand-written tiny puzzles, fixed synthetic schedules. Fresh processes reduce within-process dependence but do not control CPU frequency, temperature or background activity. Timing segments are summed to meet the minimum duration; games are prepared and checksummed between segments. No p-values or claim that either design is universally faster or more maintainable. The old M1 numbers are not a before/after speedup baseline.

Raw samples: raw_timing.csv and raw_memory.csv. Environment, source hashes, schedules, checksums and worker-level summaries: summary.json.
