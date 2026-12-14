import argparse
import copy
import random
import unittest

from crosswords.puzzles import PUZZLES
from scripts.benchmark import digest
from scripts.benchmark_m2 import (
    WORKLOADS, check_equivalence, commands, memory_sample, prepare, run, summarize, timed_sample,
)
from scripts.verify_m2 import validate_case


class M2BenchmarkTests(unittest.TestCase):
    def args(self, metric="hint"):
        return argparse.Namespace(
            puzzle="square", workload="mixed", games=3, seed=42, metric=metric, min_ms=1,
        )

    def test_schedules_solve_and_reproduce_every_puzzle(self):
        for puzzle in PUZZLES:
            for workload in WORKLOADS:
                with self.subTest(puzzle=puzzle, workload=workload):
                    expected = check_equivalence(puzzle, workload, 3, 42)
                    batch = prepare("strategy", 3, 42, puzzle, workload)
                    run(batch, commands(puzzle, workload))
                    self.assertTrue(all(game.solved for game in batch))
                    self.assertEqual(digest(batch), expected)

    def test_timing_meets_threshold_and_counts_actual_operations(self):
        for metric in ("hint", "construction"):
            with self.subTest(metric=metric):
                args = self.args(metric)
                row = timed_sample("conditional", args)
                multiplier = len(commands(args.puzzle, args.workload)) if metric == "hint" else 1
                self.assertGreaterEqual(row["elapsed_ns"], 1_000_000)
                self.assertEqual(row["operations"], row["batches"] * args.games * multiplier)
                self.assertEqual(row["ns_per_operation"], row["elapsed_ns"] / row["operations"])
                batch = prepare("strategy", args.games, args.seed, args.puzzle, "mixed")
                if metric == "hint":
                    run(batch, commands(args.puzzle, args.workload))
                self.assertEqual(row["state_sha256"], digest(batch))

    def test_memory_is_unplayed_constructed_state_and_not_timed(self):
        args = self.args("memory")
        row = memory_sample("strategy", args)
        self.assertGreater(row["retained_bytes"], 0)
        self.assertGreaterEqual(row["peak_bytes"], row["retained_bytes"])
        self.assertEqual(row["retained_bytes_per_game"], row["retained_bytes"] / args.games)
        self.assertEqual(row["state_sha256"], digest(
            prepare("conditional", args.games, args.seed, args.puzzle, "mixed")
        ))
        self.assertNotIn("elapsed_ns", row)

    def test_summary_uses_worker_medians_and_pairs_not_pooled_trials(self):
        rows = [
            {"worker": w, "trial": t, "variant": variant, "value": value}
            for w, samples in enumerate((
                ((1, 2), (10, 10), (100, 50)),
                ((100, 300), (100, 300), (100, 300)),
            ))
            for t, pair in enumerate(samples)
            for variant, value in zip(("conditional", "strategy"), pair)
        ]
        result = summarize(rows, "value", 2)
        self.assertEqual(result["worker_medians"]["conditional"], [10, 100])
        self.assertEqual(result["worker_medians"]["strategy"], [10, 300])
        self.assertEqual(result["worker_paired_ratios"], [1, 3])
        self.assertEqual(result["median_paired_strategy_over_conditional"], 2)


class M2RawDataTests(unittest.TestCase):
    def setUp(self):
        self.config = {"workers": 2, "repeats": 2, "games": 2, "seed": 42, "min_ms": 1}
        self.rows = []
        for worker in range(2):
            rng = random.Random(42 + worker)
            for trial in range(1, 3):
                order = ["conditional", "strategy"]
                rng.shuffle(order)
                for position, variant in enumerate(order, 1):
                    self.rows.append({
                        "worker": worker, "pid": 100 + worker, "trial": trial,
                        "order": position, "variant": variant, "state_sha256": "expected",
                        "elapsed_ns": 1_000_000, "batches": 1, "operations": 2,
                        "ns_per_operation": 500_000,
                    })

    def test_valid_pairs_pass_but_corrupt_raw_samples_fail(self):
        validate_case(self.rows, self.config, "expected", 1, timed=True)
        for key, value in (("state_sha256", "wrong"), ("elapsed_ns", 999_999),
                           ("operations", 3), ("ns_per_operation", 0), ("order", 3),
                           ("trial", 10), ("worker", 10), ("pid", -1)):
            with self.subTest(field=key):
                rows = copy.deepcopy(self.rows)
                rows[0][key] = value
                with self.assertRaises(ValueError):
                    validate_case(rows, self.config, "expected", 1, timed=True)

    def test_missing_and_duplicate_variants_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_case(self.rows[:-1], self.config, "expected", 1, timed=True)
        rows = copy.deepcopy(self.rows)
        rows[0]["variant"] = rows[1]["variant"]
        with self.assertRaises(ValueError):
            validate_case(rows, self.config, "expected", 1, timed=True)

    def test_memory_normalization_is_checked(self):
        rows = [dict(row, games=2, retained_bytes=100, peak_bytes=120,
                     retained_bytes_per_game=50, peak_bytes_per_game=60)
                for row in self.rows if row["trial"] == 1]
        validate_case(rows, self.config, "expected", 1, timed=False)
        rows[0]["peak_bytes_per_game"] = 1
        with self.assertRaises(ValueError):
            validate_case(rows, self.config, "expected", 1, timed=False)


if __name__ == "__main__":
    unittest.main()
