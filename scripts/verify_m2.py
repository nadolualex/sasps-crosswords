"""Verify M2 raw data, source provenance, tests, demos and presentation."""

import csv
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from crosswords.puzzles import PUZZLES
from scripts.benchmark import check_equivalence as check_m1
from scripts.benchmark import digest
from scripts.benchmark_m2 import (
    ROOT, VARIANTS, WORKLOADS, check_equivalence, commands, prepare, report, source_hashes, summarize,
)
from scripts.extension_m2 import BASELINE

RESULTS = ROOT / "results/m2"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_csv(path: Path) -> list[dict]:
    integers = {"worker", "pid", "trial", "order", "elapsed_ns", "batches", "operations",
                "games", "retained_bytes", "peak_bytes"}
    floats = {"ns_per_operation", "retained_bytes_per_game", "peak_bytes_per_game"}
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for key in integers & row.keys():
            row[key] = int(row[key])
        for key in floats & row.keys():
            row[key] = float(row[key])
            require(math.isfinite(row[key]), f"Nonfinite {key}.")
    return rows


def validate_case(rows: list[dict], config: dict, expected: str,
                  operations_per_game: int, *, timed: bool) -> None:
    repeats = config["repeats"] if timed else 1
    require(len(rows) == config["workers"] * repeats * 2, "Wrong raw sample count.")
    require({r["worker"] for r in rows} == set(range(config["workers"])), "Missing worker.")
    pids = []
    for index in range(config["workers"]):
        worker_rows = [r for r in rows if r["worker"] == index]
        require(len({r["pid"] for r in worker_rows}) == 1, "Worker changed process.")
        pid = worker_rows[0]["pid"]
        require(pid > 0, "Invalid process id.")
        pids.append(pid)
        require({r["trial"] for r in worker_rows} == set(range(1, repeats + 1)), "Missing trial.")
        rng = random.Random(config["seed"] + index)
        for trial in range(1, repeats + 1):
            pair = [r for r in worker_rows if r["trial"] == trial]
            require(len(pair) == 2 and {r["variant"] for r in pair} == set(VARIANTS),
                    "Missing/duplicate paired variant.")
            order = list(VARIANTS)
            rng.shuffle(order)
            require({r["order"] for r in pair} == {1, 2}, "Invalid pair order.")
            require([r["variant"] for r in sorted(pair, key=lambda r: r["order"])] == order,
                    "Order does not match the recorded seed.")
    require(len(set(pids)) == config["workers"], "Case did not use distinct worker processes.")
    for row in rows:
        require(row["state_sha256"] == expected, "State/RNG checksum mismatch.")
        if timed:
            require(row["batches"] >= 1, "Invalid batch count.")
            require(row["elapsed_ns"] >= config["min_ms"] * 1_000_000, "Sample too short.")
            operations = row["batches"] * config["games"] * operations_per_game
            require(row["operations"] == operations, "Incorrect operation count.")
            require(math.isclose(row["ns_per_operation"], row["elapsed_ns"] / operations,
                                 rel_tol=1e-12), "Incorrect normalized timing.")
        else:
            require(row["games"] == config["games"], "Wrong memory batch size.")
            require(0 < row["retained_bytes"] <= row["peak_bytes"], "Invalid memory delta.")
            for key in ("retained", "peak"):
                require(row[f"{key}_bytes_per_game"] == row[f"{key}_bytes"] / row["games"],
                        "Incorrect normalized memory.")


def verify_measurements(summary: dict, timing: list[dict], memory: list[dict]) -> None:
    c = summary["config"]
    require(min(c["workers"], c["repeats"]) >= 2 and
            min(c["games"], c["warmups"], c["min_ms"]) >= 1, "Invalid configuration.")
    require(summary["source_sha256"] == source_hashes(), "Measured sources have changed.")
    puzzles = {name: {"rows": list(p.rows), "cells": len(p.cells), "entries": len(p.entries)}
               for name, p in PUZZLES.items()}
    require(summary["puzzles"] == puzzles, "Puzzle metadata differs from sources.")
    expected_cases = set(itertools.product(PUZZLES, WORKLOADS))
    require(len(summary["cases"]) == len(expected_cases) and
            {(case["puzzle"], case["workload"]) for case in summary["cases"]} == expected_cases,
            "Missing/duplicate scenario.")
    require(len(timing) == (len(expected_cases) + len(PUZZLES)) * c["workers"] * c["repeats"] * 2,
            "Extra/missing timing rows.")
    require(len(memory) == len(PUZZLES) * c["workers"] * 2, "Extra/missing memory rows.")
    for case in summary["cases"]:
        puzzle, workload = case["puzzle"], case["workload"]
        expected = check_equivalence(puzzle, workload, c["games"], c["seed"])
        require(case["commands"] == [list(item) for item in commands(puzzle, workload)],
                "Workload differs from recorded commands.")
        require(case["state_sha256"] == expected, "Equivalence digest changed.")
        rows = [r for r in timing if r["metric"] == "hint" and
                r["puzzle"] == puzzle and r["workload"] == workload]
        validate_case(rows, c, expected, len(case["commands"]), timed=True)
        require(summarize(rows, "ns_per_operation", c["workers"]) == case["timing"],
                "Hint summary does not match raw pairs.")
    require(len(summary["construction"]) == len(PUZZLES) and
            {case["puzzle"] for case in summary["construction"]} == set(PUZZLES),
            "Missing/duplicate construction case.")
    for case in summary["construction"]:
        puzzle = case["puzzle"]
        expected = digest(prepare("conditional", c["games"], c["seed"], puzzle, "mixed"))
        require(case["state_sha256"] == expected, "Construction checksum changed.")
        rows = [r for r in timing if r["metric"] == "construction" and
                r["puzzle"] == puzzle and r["workload"] == "new"]
        mem = [r for r in memory if r["metric"] == "memory" and
               r["puzzle"] == puzzle and r["workload"] == "new"]
        validate_case(rows, c, expected, 1, timed=True)
        validate_case(mem, c, expected, 1, timed=False)
        require(not ({r["pid"] for r in rows} & {r["pid"] for r in mem}),
                "Timing and tracing used the same process.")
        require(summarize(rows, "ns_per_operation", c["workers"]) == case["timing"],
                "Construction summary mismatch.")
        for key in ("retained", "peak"):
            require(summarize(mem, f"{key}_bytes_per_game", c["workers"]) == case[f"memory_{key}"],
                    "Memory summary mismatch.")
    require((RESULTS / "measurements/REPORT.md").read_text(encoding="utf-8") == report(summary),
            "Measurement report differs from raw-data summary.")


def command(*args: str) -> str:
    result = subprocess.run([sys.executable, *args], cwd=ROOT, text=True,
                            capture_output=True, check=False)
    require(result.returncode == 0, f"{args}\n{result.stdout}\n{result.stderr}")
    return result.stdout + result.stderr


def verify_extension() -> None:
    recorded = json.loads((RESULTS / "extension.json").read_text())
    with tempfile.TemporaryDirectory(prefix="sasps-extension-check-") as directory:
        command("-m", "scripts.extension_m2", "--baseline", recorded["baseline_commit"],
                "--output", directory)
        current = json.loads((Path(directory) / "extension.json").read_text())
        for key in ("baseline_commit", "files", "probe", "patch_sha256", "dispatch_code_metrics"):
            require(current[key] == recorded[key], f"Extension audit changed: {key}")
        require((Path(directory) / "extension.patch").read_bytes() ==
                (RESULTS / "extension.patch").read_bytes(), "Extension patch changed.")


def verify_m1_unchanged() -> dict:
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASELINE, "--", "results/m1", "presentation"],
        cwd=ROOT, text=True,
    ).splitlines()
    hashes = {}
    for name in paths:
        original = subprocess.check_output(["git", "show", f"{BASELINE}:{name}"], cwd=ROOT)
        require((ROOT / name).read_bytes() == original, f"M1 artifact was modified: {name}")
        hashes[name] = hashlib.sha256(original).hexdigest()
    m1 = json.loads((ROOT / "results/m1/summary.json").read_text())
    require(check_m1(m1["games_per_trial"], m1["seed"]) == m1["equivalence_state_sha256"],
            "The original M1 workload changed behaviour.")
    return hashes


def verify_slides(summary: dict) -> int:
    from pptx import Presentation
    from pypdf import PdfReader
    from scripts.build_presentation import AUTHORS
    from scripts.build_presentation_m2 import OUT, build_pages

    extension = json.loads((RESULTS / "extension.json").read_text())
    pages = build_pages(summary, extension)
    deck_path = OUT / "SASPS_M2_Crosswords.pptx"
    with ZipFile(deck_path) as archive:
        require(archive.testzip() is None, "Corrupt PPTX ZIP.")
        for name in archive.namelist():
            if name.endswith((".xml", ".rels")):
                ET.fromstring(archive.read(name))
    deck = Presentation(deck_path)
    pdf = PdfReader(OUT / "SASPS_M2_Crosswords_slides.pdf", strict=True)
    manifest = json.loads((OUT / "manifest.json").read_text())
    require(len(deck.slides) == len(pdf.pages) == len(pages) == 12, "Wrong slide count.")
    require(sum(p.seconds for p in pages) == manifest["total_seconds"] == 570,
            "Incorrect talk duration.")
    require(manifest["authors"] == list(AUTHORS) and manifest["contributors_count"] == 2,
            "Incorrect authors.")
    require(deck.core_properties.author == pdf.metadata.author == "; ".join(AUTHORS),
            "Incorrect author metadata.")
    texts = []
    for index, (slide, page, pdf_page) in enumerate(zip(deck.slides, pages, pdf.pages)):
        text = "\n".join(shape.text for shape in slide.shapes if shape.has_text_frame)
        texts.append(text)
        notes = slide.notes_slide.notes_text_frame.text
        require(page.notes in notes and f"{page.seconds} secunde" in notes, "Incorrect notes.")
        require(manifest["slides"][index] == {
            "number": index + 1, "title": page.title, "seconds": page.seconds,
            "speaker_notes": page.notes,
        }, "Manifest does not match slide source.")
        expected = [line for item in page.items if item["kind"] == "text" for line in item["lines"]]
        require(all(line in text for line in expected), "Stale/missing slide text.")
        extracted = pdf_page.extract_text()
        require(all(line in extracted for line in expected), "Stale/missing PDF text.")
        for shape in slide.shapes:
            require(min(shape.left, shape.top) >= 0 and
                    shape.left + shape.width <= deck.slide_width + 2 and
                    shape.top + shape.height <= deck.slide_height + 2, "Shape outside slide.")
    require(all(author in texts[0] for author in AUTHORS), "Authors missing on title.")
    require("last_cells" in texts[3], "Missing shared-helper architecture diagram.")
    require(not any(account in "\n".join(texts).lower()
                    for account in ("nadolualex", "rnadolu_adobe")), "Account in academic slides.")
    return len(pages)


def main() -> None:
    summary = json.loads((RESULTS / "measurements/summary.json").read_text())
    timing = read_csv(RESULTS / "measurements/raw_timing.csv")
    memory = read_csv(RESULTS / "measurements/raw_memory.csv")
    verify_measurements(summary, timing, memory)
    verify_extension()
    m1_hashes = verify_m1_unchanged()
    output = command("-m", "unittest", "discover", "-v")
    match = re.search(r"Ran (\d+) tests", output)
    require(match is not None, "Test count missing.")
    (RESULTS / "tests.txt").write_text(output, encoding="utf-8")
    for puzzle in PUZZLES:
        demos = {v: command("-m", "crosswords", "--variant", v, "--puzzle", puzzle,
                            "--seed", "42", "--demo") for v in VARIANTS}
        require(demos["conditional"].splitlines()[1:] == demos["strategy"].splitlines()[1:],
                f"Demo mismatch: {puzzle}")
        for variant, text in demos.items():
            require("Felicitari! Grila rezolvata." in text, "Unsolved demo.")
            (RESULTS / f"demo_{puzzle}_{variant}.txt").write_text(text, encoding="utf-8")
    slides = verify_slides(summary)
    paths = sorted(path for path in RESULTS.rglob("*")
                   if path.is_file() and path.name != "validation.json")
    paths += sorted((ROOT / "presentation/m2").glob("*"))
    paths += sorted((ROOT / "docs").glob("M2*.md"))
    paths += [ROOT / "README.md", ROOT / "scripts/build_presentation.py",
              ROOT / "scripts/build_presentation_m2.py", ROOT / "scripts/extension_m2.py",
              ROOT / "scripts/verify_m2.py"]
    validation = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "tests_passed": int(match.group(1)), "demos": 6,
        "timing_rows_verified": len(timing), "memory_rows_verified": len(memory),
        "equivalence": "event/state/RNG after every hint, all puzzles/workloads and configured seeds",
        "extension": "same acceptance probe fails on baseline and passes after the extension; patch verified",
        "slides": slides, "presentation_seconds": 570,
        "visual_check": "not established by this script; PDF is a layout preview, not a PowerPoint rendering",
        "m1_preserved_sha256": m1_hashes,
        "sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "publication": "local files only; this verifier does not commit, push or create a tag",
    }
    (RESULTS / "validation.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8")
    print(f"OK: {match.group(1)} tests; 6 demos; {len(timing)} timing / {len(memory)} memory rows; "
          f"{slides} slides; M1 artifacts unchanged.")


if __name__ == "__main__":
    main()
