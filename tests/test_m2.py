import random
import unittest

from crosswords.engine import create_game
from crosswords.policies import POLICY_NAMES
from crosswords.puzzles import PUZZLES

VARIANTS = ("conditional", "strategy")


class LastHintTests(unittest.TestCase):
    def test_last_repairs_last_wrong_letter_and_locks_it_without_rng(self):
        for variant in VARIANTS:
            with self.subTest(variant=variant):
                game = create_game(variant)
                game.answer("1A", "-XL")
                rng_before = game.rng.getstate()
                event = game.hint("1A", "last")
                self.assertEqual(event.revealed, (((0, 1), "A"),))
                self.assertIn((0, 1), game.locked)
                self.assertEqual(game.rng.getstate(), rng_before)
                self.assertEqual(game.hints_used, 1)
                before = game.snapshot()
                with self.assertRaises(ValueError):
                    game.answer("1A", "---")
                self.assertEqual(game.snapshot(), before)

    def test_last_on_empty_partial_and_solved_word(self):
        for variant in VARIANTS:
            with self.subTest(variant=variant):
                game = create_game(variant)
                for expected in (((0, 2), "L"), ((0, 1), "A"), ((0, 0), "C")):
                    self.assertEqual(game.hint("1A", "last").revealed, (expected,))
                before = game.snapshot()
                self.assertEqual(game.hint("1A", "last").revealed, ())
                self.assertEqual(game.snapshot(), before)

    def test_last_crossing_updates_vertical_entry(self):
        for variant in VARIANTS:
            game = create_game(variant)
            game.hint("1D", "last")
            self.assertEqual(game.letters[(4, 0)], "L")
            self.assertEqual(game.hint("3A", "first").revealed, (((4, 1), "A"),))


class MultiPuzzleTests(unittest.TestCase):
    def test_all_policies_solve_all_puzzles_equivalently(self):
        for name, puzzle in PUZZLES.items():
            for policy in POLICY_NAMES:
                for seed in range(20):
                    with self.subTest(puzzle=name, policy=policy, seed=seed):
                        a, b = (create_game(v, seed, puzzle) for v in VARIANTS)
                        for entry in puzzle.entries:
                            for _ in range(len(entry.cells) + 1):
                                self.assertEqual(a.hint(entry.id, policy), b.hint(entry.id, policy))
                                self.assertEqual(a.snapshot(), b.snapshot())
                        self.assertTrue(a.solved)

    def test_mixed_answers_errors_erasure_and_rng_on_all_puzzles(self):
        for name, puzzle in PUZZLES.items():
            for seed in range(20):
                with self.subTest(puzzle=name, seed=seed):
                    a, b = (create_game(v, seed, puzzle) for v in VARIANTS)
                    schedule = random.Random(seed + 500)
                    for _ in range(100):
                        entry = schedule.choice(puzzle.entries)
                        if schedule.random() < 0.6:
                            method = "hint"
                            args = (entry.id, schedule.choice((*POLICY_NAMES, "invalid")))
                        else:
                            method = "answer"
                            args = (entry.id, schedule.choice((
                                puzzle.solution(entry), "-" * len(entry.cells),
                                "X" * len(entry.cells), "?", "",
                            )))
                        outcomes = []
                        for game in (a, b):
                            before = game.snapshot()
                            try:
                                outcomes.append(("ok", getattr(game, method)(*args)))
                            except ValueError as error:
                                outcomes.append(("error", str(error)))
                                self.assertEqual(game.snapshot(), before)
                        self.assertEqual(outcomes[0], outcomes[1])
                        self.assertEqual(a.snapshot(), b.snapshot())


if __name__ == "__main__":
    unittest.main()
