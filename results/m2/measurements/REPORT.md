# M2 measurements

Recorded 2026-12-14T10:03:05.492726+00:00. 7 fresh processes per case; 5 measured pairs and 2 warmup pairs per timing worker. 256 games per batch; at least 20 ms of accumulated timed work per sample. Warmups and process startup are excluded.

Each process contributes one median, not a set of independent observations per game. Q1-Q3 below describes the worker medians. Ratios are computed within pairs, then median within each worker, then median across workers.

## Hint calls

| Puzzle / workload | if/elif median [Q1-Q3], us | Strategy median [Q1-Q3], us | Paired S/C |
|---|---:|---:|---:|
| demo / mixed | 0.953 [0.950-0.957] | 0.992 [0.985-1.002] | 1.043 |
| demo / random | 0.966 [0.963-0.967] | 0.999 [0.998-1.005] | 1.039 |
| demo / repair | 0.967 [0.965-0.969] | 1.006 [1.005-1.012] | 1.043 |
| square / mixed | 0.898 [0.897-0.900] | 0.940 [0.938-0.949] | 1.047 |
| square / random | 0.948 [0.945-0.960] | 0.983 [0.978-0.987] | 1.039 |
| square / repair | 0.899 [0.896-0.904] | 0.944 [0.940-0.947] | 1.050 |
| program / mixed | 1.000 [0.999-1.023] | 1.043 [1.036-1.071] | 1.038 |
| program / random | 1.003 [0.995-1.009] | 1.045 [1.040-1.047] | 1.036 |
| program / repair | 0.990 [0.989-1.047] | 1.034 [1.031-1.108] | 1.043 |

Times include context creation, dispatch, selection and mutation. They do not numerically isolate dispatch. Preparation, validation, checksums, I/O and game destruction are outside the timed regions. The schedules deliberately include hints on already solved words.

## Construction and Python-traced memory

| Puzzle | if/elif us/game | Strategy us/game | S/C | if/elif retained B/game | Strategy retained B/game |
|---|---:|---:|---:|---:|---:|
| demo | 6.429 | 6.586 | 1.025 | 4705.0 | 5253.6 |
| square | 6.127 | 6.309 | 1.028 | 4297.0 | 4845.6 |
| program | 7.042 | 7.191 | 1.017 | 4961.0 | 5509.6 |

Construction includes a dispatcher, Random(seed), cell dictionary and Game for every instance, plus the batch list. Puzzle definitions are shared and created before measurement. Tracemalloc runs in separate workers, never during timing. Retained/peak bytes cover traced Python allocations, not RSS or all native memory. Peak summaries are in summary.json.

## Limits

One machine, one interpreter, three hand-written tiny puzzles, fixed synthetic schedules. Fresh processes reduce within-process dependence but do not control CPU frequency, temperature or background activity. Timing segments are summed to meet the minimum duration; games are prepared and checksummed between segments. No p-values or claim that either design is universally faster or more maintainable. The old M1 numbers are not a before/after speedup baseline.

Raw samples: raw_timing.csv and raw_memory.csv. Environment, source hashes, schedules, checksums and worker-level summaries: summary.json.
