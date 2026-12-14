"""Paired M2 measurements. Each worker is a fresh Python process."""

import argparse
import csv
from datetime import datetime, timezone
import gc
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import statistics
import subprocess
import sys
from time import perf_counter_ns
import tracemalloc

from crosswords.engine import Game, create_game
from crosswords.puzzles import PUZZLES
from scripts.benchmark import VARIANTS, digest

ROOT = Path(__file__).resolve().parents[1]
WORKLOADS = ("mixed", "random", "repair")


def commands(puzzle_name: str, workload: str) -> tuple[tuple[str, str], ...]:
    puzzle = PUZZLES[puzzle_name]
    if workload == "random":
        policies = ("random",) * (max(len(entry.cells) for entry in puzzle.entries) + 1)
    elif workload in ("mixed", "repair"):
        policies = ("first", "random", "last", "word", "random")
    else:
        raise ValueError(f"Unknown workload: {workload}")
    return tuple((entry.id, policy) for policy in policies for entry in puzzle.entries)


def prepare(variant: str, games: int, seed: int, puzzle: str, workload: str) -> list[Game]:
    batch = [create_game(variant, seed + i, PUZZLES[puzzle]) for i in range(games)]
    if workload == "repair":
        for game in batch:
            for entry in game.puzzle.entries:
                game.answer(entry.id, "X" * len(entry.cells))
    return batch


def run(batch: list[Game], schedule: tuple[tuple[str, str], ...]) -> None:
    for game in batch:
        for entry_id, policy in schedule:
            game.hint(entry_id, policy)


def check_equivalence(puzzle: str, workload: str, games: int, seed: int) -> str:
    a, b = (prepare(v, games, seed, puzzle, workload) for v in VARIANTS)
    for ga, gb in zip(a, b):
        if ga.snapshot() != gb.snapshot():
            raise RuntimeError("Initial state/RNG mismatch.")
        for entry_id, policy in commands(puzzle, workload):
            if ga.hint(entry_id, policy) != gb.hint(entry_id, policy):
                raise RuntimeError("Hint events differ.")
            if ga.snapshot() != gb.snapshot():
                raise RuntimeError("State/RNG differs after a hint.")
        if not ga.solved:
            raise RuntimeError("Workload did not solve the puzzle.")
    return digest(a)


def timed_sample(variant: str, args: argparse.Namespace) -> dict:
    schedule = commands(args.puzzle, args.workload)
    elapsed, batches = 0, 0
    expected = None
    while elapsed < args.min_ms * 1_000_000:
        batch = (prepare(variant, args.games, args.seed, args.puzzle, args.workload)
                 if args.metric == "hint" else None)
        gc.collect()
        was_enabled = gc.isenabled()
        gc.disable()
        try:
            start = perf_counter_ns()
            if args.metric == "hint":
                run(batch, schedule)
            else:
                batch = prepare(variant, args.games, args.seed, args.puzzle, "mixed")
            elapsed += perf_counter_ns() - start
        finally:
            if was_enabled:
                gc.enable()
        observed = digest(batch)
        if expected is not None and observed != expected:
            raise RuntimeError("State checksum changed between batches.")
        expected = observed
        batches += 1
        del batch
    operations = batches * args.games * (len(schedule) if args.metric == "hint" else 1)
    return {
        "elapsed_ns": elapsed, "batches": batches, "operations": operations,
        "ns_per_operation": elapsed / operations, "state_sha256": expected,
    }


def memory_sample(variant: str, args: argparse.Namespace) -> dict:
    gc.collect()
    tracemalloc.start()
    try:
        before, _ = tracemalloc.get_traced_memory()
        batch = prepare(variant, args.games, args.seed, args.puzzle, "mixed")
        current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {
        "games": args.games, "retained_bytes": current - before, "peak_bytes": peak - before,
        "retained_bytes_per_game": (current - before) / args.games,
        "peak_bytes_per_game": (peak - before) / args.games, "state_sha256": digest(batch),
    }


def worker(args: argparse.Namespace) -> list[dict]:
    rows = []
    rng = random.Random(args.seed + args.worker_index)
    if args.worker == "timing":
        for _ in range(args.warmups):
            for variant in VARIANTS:
                timed_sample(variant, args)
    for trial in range(1, (args.repeats if args.worker == "timing" else 1) + 1):
        order = list(VARIANTS)
        rng.shuffle(order)
        for position, variant in enumerate(order, 1):
            result = (timed_sample(variant, args) if args.worker == "timing"
                      else memory_sample(variant, args))
            rows.append({
                "worker": args.worker_index, "pid": os.getpid(), "trial": trial,
                "order": position, "puzzle": args.puzzle,
                "workload": args.workload if args.metric == "hint" else "new",
                "metric": args.metric, "variant": variant, **result,
            })
    return rows


def launch(args: argparse.Namespace, mode: str, metric: str, puzzle: str,
           workload: str, index: int) -> list[dict]:
    command = [
        sys.executable, "-m", "scripts.benchmark_m2", "--worker", mode,
        "--metric", metric, "--puzzle", puzzle, "--workload", workload,
        "--worker-index", str(index), "--games", str(args.games),
        "--seed", str(args.seed), "--repeats", str(args.repeats),
        "--warmups", str(args.warmups), "--min-ms", str(args.min_ms),
    ]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(f"Worker failed: {command}\n{result.stdout}\n{result.stderr}")
    return json.loads(result.stdout)


def distribution(values: list[float]) -> dict:
    quartiles = statistics.quantiles(values, n=4, method="inclusive")
    return {"median": statistics.median(values), "q1": quartiles[0], "q3": quartiles[2],
            "min": min(values), "max": max(values)}


def summarize(rows: list[dict], value: str, workers: int) -> dict:
    medians = {
        variant: [
            statistics.median(row[value] for row in rows
                              if row["worker"] == index and row["variant"] == variant)
            for index in range(workers)
        ] for variant in VARIANTS
    }
    ratios = []
    for index in range(workers):
        pairs = {}
        for row in rows:
            if row["worker"] == index:
                pairs.setdefault(row["trial"], {})[row["variant"]] = row[value]
        ratios.append(statistics.median(pair["strategy"] / pair["conditional"]
                                        for pair in pairs.values()))
    return {
        "worker_medians": medians,
        "metrics": {variant: distribution(values) for variant, values in medians.items()},
        "worker_paired_ratios": ratios,
        "median_paired_strategy_over_conditional": statistics.median(ratios),
    }


def source_hashes() -> dict[str, str]:
    paths = sorted((ROOT / "crosswords").glob("*.py")) + [
        ROOT / "scripts/benchmark.py", ROOT / "scripts/benchmark_m2.py",
    ]
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths}


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(summary: dict) -> str:
    config = summary["config"]
    text = (
        "# M2 measurements\n\n"
        f"Recorded {summary['measured_at_utc']}. {config['workers']} fresh processes per case; "
        f"{config['repeats']} measured pairs and {config['warmups']} warmup pairs per timing worker. "
        f"{config['games']} games per batch; at least {config['min_ms']} ms of accumulated "
        "timed work per sample. Warmups and process startup are excluded.\n\n"
        "Each process contributes one median, not a set of independent observations per game. "
        "Q1-Q3 below describes the worker medians. Ratios are computed within pairs, "
        "then median within each worker, then median across workers.\n\n"
        "## Hint calls\n\n"
        "| Puzzle / workload | if/elif median [Q1-Q3], us | Strategy median [Q1-Q3], us | Paired S/C |\n"
        "|---|---:|---:|---:|\n"
    )
    for case in summary["cases"]:
        m = case["timing"]["metrics"]
        cells = [f"{m[v]['median']/1000:.3f} [{m[v]['q1']/1000:.3f}-{m[v]['q3']/1000:.3f}]"
                 for v in VARIANTS]
        text += (f"| {case['puzzle']} / {case['workload']} | {' | '.join(cells)} | "
                 f"{case['timing']['median_paired_strategy_over_conditional']:.3f} |\n")
    text += (
        "\nTimes include context creation, dispatch, selection and mutation. "
        "They do not numerically isolate dispatch. Preparation, validation, checksums, "
        "I/O and game destruction are outside the timed regions. "
        "The schedules deliberately include hints on already solved words.\n\n"
        "## Construction and Python-traced memory\n\n"
        "| Puzzle | if/elif us/game | Strategy us/game | S/C | if/elif retained B/game | Strategy retained B/game |\n"
        "|---|---:|---:|---:|---:|---:|\n"
    )
    for case in summary["construction"]:
        timing, memory = case["timing"], case["memory_retained"]
        text += (
            f"| {case['puzzle']} | {timing['metrics']['conditional']['median']/1000:.3f} | "
            f"{timing['metrics']['strategy']['median']/1000:.3f} | "
            f"{timing['median_paired_strategy_over_conditional']:.3f} | "
            f"{memory['metrics']['conditional']['median']:.1f} | "
            f"{memory['metrics']['strategy']['median']:.1f} |\n"
        )
    text += (
        "\nConstruction includes a dispatcher, Random(seed), cell dictionary and Game for every "
        "instance, plus the batch list. Puzzle definitions are shared and created before measurement. "
        "Tracemalloc runs in separate workers, never during timing. Retained/peak bytes "
        "cover traced Python allocations, not RSS or all native memory. Peak summaries are in summary.json.\n\n"
        "## Limits\n\n"
        "One machine, one interpreter, three hand-written tiny puzzles, fixed synthetic schedules. "
        "Fresh processes reduce within-process dependence but do not control CPU frequency, "
        "temperature or background activity. Timing segments are summed to meet the minimum duration; "
        "games are prepared and checksummed between segments. No p-values or claim that either design "
        "is universally faster or more maintainable. The old M1 numbers are not a before/after speedup baseline.\n\n"
        "Raw samples: raw_timing.csv and raw_memory.csv. Environment, source hashes, schedules, "
        "checksums and worker-level summaries: summary.json.\n"
    )
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--warmups", type=int, default=2)
    parser.add_argument("--games", type=int, default=256)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--min-ms", type=int, default=20)
    parser.add_argument("--output", type=Path, default=Path("results/m2-reproduced"))
    parser.add_argument("--worker", choices=("timing", "memory"), help=argparse.SUPPRESS)
    parser.add_argument("--metric", choices=("hint", "construction", "memory"), default="hint",
                        help=argparse.SUPPRESS)
    parser.add_argument("--puzzle", choices=tuple(PUZZLES), default="demo", help=argparse.SUPPRESS)
    parser.add_argument("--workload", choices=WORKLOADS, default="mixed", help=argparse.SUPPRESS)
    parser.add_argument("--worker-index", type=int, default=0, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if min(args.workers, args.repeats) < 2 or min(args.games, args.min_ms) < 1 or args.warmups < 1:
        parser.error("workers/repeats >= 2; games/min-ms/warmups >= 1")
    if args.worker:
        print(json.dumps(worker(args)))
        return
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Output directory is not empty; choose a new path.")
    initial_hashes = source_hashes()
    cases, construction, timing_rows, memory_rows = [], [], [], []
    for puzzle in PUZZLES:
        for workload in WORKLOADS:
            expected = check_equivalence(puzzle, workload, args.games, args.seed)
            rows = []
            for index in range(args.workers):
                rows.extend(launch(args, "timing", "hint", puzzle, workload, index))
            if any(row["state_sha256"] != expected for row in rows):
                raise RuntimeError("Timed worker state differs from equivalence check.")
            timing_rows.extend(rows)
            cases.append({
                "puzzle": puzzle, "workload": workload, "commands": commands(puzzle, workload),
                "state_sha256": expected,
                "timing": summarize(rows, "ns_per_operation", args.workers),
            })
            print(f"Measured hints: {puzzle}/{workload}", flush=True)
        rows, memory = [], []
        expected = digest(prepare("conditional", args.games, args.seed, puzzle, "mixed"))
        for index in range(args.workers):
            rows.extend(launch(args, "timing", "construction", puzzle, "mixed", index))
            memory.extend(launch(args, "memory", "memory", puzzle, "mixed", index))
        if any(row["state_sha256"] != expected for row in rows + memory):
            raise RuntimeError("Constructed state differs between workers.")
        timing_rows.extend(rows)
        memory_rows.extend(memory)
        construction.append({
            "puzzle": puzzle, "state_sha256": expected,
            "timing": summarize(rows, "ns_per_operation", args.workers),
            "memory_retained": summarize(memory, "retained_bytes_per_game", args.workers),
            "memory_peak": summarize(memory, "peak_bytes_per_game", args.workers),
        })
        print(f"Measured construction/memory: {puzzle}", flush=True)
    if initial_hashes != source_hashes():
        raise RuntimeError("Source changed during measurement; refusing mixed-revision results.")
    summary = {
        "status": "intermediate_single_machine_descriptive",
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
        "config": {key: getattr(args, key) for key in
                   ("workers", "repeats", "warmups", "games", "seed", "min_ms")},
        "timer": "time.perf_counter_ns; GC collected before and disabled only during timed segments",
        "memory": "separate fresh processes; tracemalloc retained/peak deltas; no RSS measurement",
        "source_sha256": initial_hashes,
        "puzzles": {name: {"rows": p.rows, "cells": len(p.cells), "entries": len(p.entries)}
                    for name, p in PUZZLES.items()},
        "cases": cases, "construction": construction,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "raw_timing.csv", timing_rows)
    write_csv(args.output / "raw_memory.csv", memory_rows)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (args.output / "REPORT.md").write_text(report(summary), encoding="utf-8")
    print(f"Results: {args.output}")


if __name__ == "__main__":
    main()
