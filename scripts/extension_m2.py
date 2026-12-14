"""Compare the last-letter extension with the actual pre-M2 source snapshot."""

import argparse
from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from scripts.code_metrics import collect

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "da07d62b9afd234586f7389f2e483dfdca5ee460"
FILES = ("crosswords/policies.py", "crosswords/conditional.py", "crosswords/strategy.py")
PROBE = '''
import unittest
from crosswords.engine import create_game

class ExtensionTests(unittest.TestCase):
    def check_last(self, variant):
        game = create_game(variant)
        game.answer("1A", "-XL")
        before = game.rng.getstate()
        self.assertEqual(game.hint("1A", "last").revealed, (((0, 1), "A"),))
        self.assertEqual(game.rng.getstate(), before)

    def test_conditional(self):
        self.check_last("conditional")

    def test_strategy(self):
        self.check_last("strategy")

unittest.main(verbosity=2)
'''


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def probe(path: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    return subprocess.run([sys.executable, "-c", PROBE], cwd=path, env=env,
                          capture_output=True, text=True, check=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default=BASELINE)
    parser.add_argument("--output", type=Path, default=Path("results/m2"))
    args = parser.parse_args()
    baseline = git("rev-parse", "--verify", f"{args.baseline}^{{commit}}").strip()
    counts, patches = {}, []
    for name in FILES:
        before = git("show", f"{baseline}:{name}")
        after = (ROOT / name).read_text(encoding="utf-8")
        patch = list(difflib.unified_diff(
            before.splitlines(keepends=True), after.splitlines(keepends=True),
            fromfile=f"a/{name}", tofile=f"b/{name}",
        ))
        counts[name] = {
            "added": sum(line.startswith("+") and not line.startswith("+++") for line in patch),
            "removed": sum(line.startswith("-") and not line.startswith("---") for line in patch),
            "baseline_sha256": hashlib.sha256(before.encode()).hexdigest(),
            "current_sha256": hashlib.sha256(after.encode()).hexdigest(),
        }
        patches.extend(patch)
    with tempfile.TemporaryDirectory(prefix="sasps-extension-") as directory:
        base = Path(directory)
        names = git("ls-tree", "-r", "--name-only", baseline, "--", "crosswords").splitlines()
        for name in names:
            if name.endswith(".py"):
                path = base / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(git("show", f"{baseline}:{name}"), encoding="utf-8")
        previous = probe(base)
    current = probe(ROOT)
    baseline_log = previous.stdout + previous.stderr
    current_log = current.stdout + current.stderr
    if (previous.returncode == 0 or "errors=2" not in baseline_log
            or baseline_log.count("ValueError: Politica necunoscuta: last") != 2):
        raise RuntimeError(f"Baseline did not fail as expected:\n{baseline_log}")
    if current.returncode or "Ran 2 tests" not in current_log:
        raise RuntimeError(f"Current extension failed:\n{current_log}")
    args.output.mkdir(parents=True, exist_ok=True)
    patch_text = "".join(patches)
    (args.output / "extension.patch").write_text(patch_text, encoding="utf-8")
    (args.output / "extension_before.txt").write_text(baseline_log, encoding="utf-8")
    (args.output / "extension_after.txt").write_text(current_log, encoding="utf-8")
    result = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "baseline_commit": baseline,
        "baseline_note": "Last committed source before M2, not the older M1 tag.",
        "policy": "last unresolved cell; skips correct cells; no RNG draw; empty result if solved",
        "files": counts,
        "patch_sha256": hashlib.sha256(patch_text.encode()).hexdigest(),
        "probe": {"tests": 2, "baseline_errors": 2, "current_errors": 0,
                  "source": PROBE, "baseline_exit": previous.returncode, "current_exit": current.returncode},
        "dispatch_code_metrics": collect(),
        "interpretation": (
            "Descriptive source delta for one small extension. Shared helper counted separately. "
            "No developer time, retrospective individual contributions or maintainability score measured. "
            "Additional puzzles, CLI and experimental tooling are outside this isolated patch."
        ),
    }
    (args.output / "extension.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Extension delta and before/after probe: {args.output}")


if __name__ == "__main__":
    main()
