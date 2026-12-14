import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from crosswords.engine import create_game
from crosswords.puzzle import Puzzle
from crosswords.puzzles import PUZZLES


PAGE = r"""<!doctype html>
<html lang="ro">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Crosswords</title>
  <style>
    :root { color-scheme: light; font-family: system-ui, sans-serif; }
    body { margin: 0; background: #eef2f7; color: #172033; }
    main { max-width: 760px; margin: 32px auto; padding: 0 16px; }
    h1 { margin-bottom: 4px; }
    #status { min-height: 24px; color: #45546b; }
    #grid {
      --size: 5;
      display: grid;
      grid-template-columns: repeat(var(--size), 52px);
      gap: 4px;
      margin: 20px 0;
      user-select: none;
    }
    .cell {
      width: 52px;
      height: 52px;
      border: 2px solid #26344a;
      background: white;
      display: grid;
      place-items: center;
      font-size: 24px;
      font-weight: 700;
      text-transform: uppercase;
    }
    .cell.empty { color: #a0a9b7; }
    .cell.locked { background: #dceaff; border-color: #2463b8; }
    .cell.block { border: 0; background: #26344a; }
    .cell.highlighted { background: #fff3b0; border-color: #d19a00; }
    .cell.selected-start { box-shadow: inset 0 0 0 3px #2463b8; }
    .cell-number {
      position: absolute;
      top: 2px;
      left: 3px;
      font-size: 10px;
      line-height: 1;
      color: #26344a;
    }
    .cell { position: relative; }
    .panel {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      align-items: start;
    }
    .card { background: white; border-radius: 10px; padding: 16px; box-shadow: 0 3px 12px #26344a18; }
    button, input, select { font: inherit; }
    button, select, input { border: 1px solid #aeb7c5; border-radius: 7px; padding: 9px 10px; }
    button { cursor: pointer; background: #fff; }
    button.primary { background: #2463b8; color: white; border-color: #2463b8; }
    button.selected { background: #e7effa; border-color: #2463b8; }
    #entries { display: grid; gap: 8px; }
    #answer-form { display: grid; gap: 10px; }
    #hint-row { display: grid; grid-template-columns: 1fr auto; gap: 8px; }
    @media (max-width: 620px) {
      .panel { grid-template-columns: 1fr; }
      #grid { grid-template-columns: repeat(var(--size), min(52px, calc((100vw - 64px) / var(--size))); }
    }
  </style>
</head>
<body>
<main>
  <h1>Crosswords</h1>
  <div id="status"></div>
  <div id="grid" aria-label="Grid de cuvinte incrucișate"></div>
  <div class="panel">
    <section class="card">
      <h2>Definiții</h2>
      <div id="entries"></div>
    </section>
    <section class="card">
      <h2>Răspuns</h2>
      <form id="answer-form">
        <input id="entry-id" readonly aria-label="Definiția aleasă">
        <input id="answer" maxlength="15" placeholder="Scrie răspunsul" autocomplete="off">
        <button class="primary" type="submit">Trimite răspunsul</button>
      </form>
      <h2>Hint</h2>
      <div id="hint-row">
        <select id="policy">
          <option>first</option>
          <option>random</option>
          <option>word</option>
          <option>last</option>
        </select>
        <button id="hint-button" type="button">Arată hint</button>
      </div>
    </section>
  </div>
</main>
<script>
let selectedEntry = null;
let entryCells = {};
let stateEntries = [];

async function api(path, body) {
  const response = await fetch(path, body ? {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  } : {});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Cererea a eșuat.");
  return data;
}

function selectEntry(entryId) {
  selectedEntry = entryId;
  document.querySelector("#entry-id").value = entryId;
  document.querySelectorAll("#entries button").forEach(button => {
    button.classList.toggle("selected", button.dataset.entryId === entryId);
  });
  document.querySelectorAll("#grid .cell").forEach(cell => {
    cell.classList.remove("highlighted", "selected-start");
  });
  (entryCells[entryId] || []).forEach(key => {
    const cell = document.querySelector('[data-cell="' + key + '"]');
    if (cell) cell.classList.add("highlighted");
  });
  const entry = stateEntries.find(item => item.id === entryId);
  if (entry) {
    const start = entry.cells[0];
    const startCell = document.querySelector('[data-cell="' + start.join(",") + '"]');
    if (startCell) startCell.classList.add("selected-start");
  }
}

async function refresh() {
  const state = await api("/api/state");
  const grid = document.querySelector("#grid");
  grid.style.setProperty("--size", state.width);
  grid.replaceChildren();

  state.rows.forEach((row, r) => {
    Array.from(row).forEach((solution, c) => {
      const cell = document.createElement("div");
      cell.className = "cell";
      cell.dataset.cell = r + "," + c;
      if (solution === "#") {
        cell.classList.add("block");
      } else {
        const letter = state.letters[r + "," + c] || "";
        cell.textContent = letter;
        if (!letter) cell.classList.add("empty");
        if (state.locked.includes(r + "," + c)) cell.classList.add("locked");
      }
      grid.appendChild(cell);
    });
  });

  stateEntries = state.entries;
  entryCells = {};
  state.entries.forEach(entry => {
    entryCells[entry.id] = entry.cells.map(cell => cell.join(","));
  });
  state.entries.forEach(entry => {
    const start = entry.cells[0];
    const startCell = document.querySelector('[data-cell="' + start.join(",") + '"]');
    if (startCell) {
      const number = document.createElement("span");
      number.className = "cell-number";
      number.textContent = entry.id;
      startCell.appendChild(number);
    }
  });

  const entries = document.querySelector("#entries");
  entries.replaceChildren();
  state.entries.forEach(entry => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.entryId = entry.id;
    button.textContent = entry.id + ": " + entry.clue;
    button.addEventListener("click", () => selectEntry(entry.id));
    entries.appendChild(button);
  });
  if (selectedEntry) selectEntry(selectedEntry);
  document.querySelector("#status").textContent =
    state.solved ? "Felicitări! Grila este rezolvată." :
    "Indicii folosite: " + state.hints_used;
}

document.querySelector("#answer-form").addEventListener("submit", async event => {
  event.preventDefault();
  if (!selectedEntry) return alert("Alege mai întâi o definiție.");
  try {
    await api("/api/answer", {entry_id: selectedEntry, text: document.querySelector("#answer").value});
    document.querySelector("#answer").value = "";
    await refresh();
  } catch (error) { alert(error.message); }
});

document.querySelector("#hint-button").addEventListener("click", async () => {
  if (!selectedEntry) return alert("Alege mai întâi o definiție.");
  try {
    await api("/api/hint", {
      entry_id: selectedEntry,
      policy: document.querySelector("#policy").value
    });
    await refresh();
  } catch (error) { alert(error.message); }
});

refresh().catch(error => alert(error.message));
</script>
</body>
</html>
"""


class CrosswordsServer(ThreadingHTTPServer):
    game = None
    puzzle_name = "demo"
    variant = "strategy"
    seed = 42


class Handler(BaseHTTPRequestHandler):
    server: CrosswordsServer

    def send_json(self, status: int, data: dict) -> None:
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/state":
            self.send_json(200, state(self.server.game))
            return
        self.send_json(404, {"error": "Ruta nu a fost găsită."})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self.send_json(400, {"error": "JSON invalid."})
            return

        try:
            if path == "/api/answer":
                self.server.game.answer(body["entry_id"], body["text"])
            elif path == "/api/hint":
                self.server.game.hint(body["entry_id"], body["policy"])
            else:
                self.send_json(404, {"error": "Ruta nu a fost găsită."})
                return
            self.send_json(200, state(self.server.game))
        except (KeyError, ValueError) as error:
            self.send_json(400, {"error": str(error)})

    def log_message(self, format: str, *args) -> None:
        print(format % args)


def state(game) -> dict:
    puzzle: Puzzle = game.puzzle
    return {
        "rows": puzzle.rows,
        "width": len(puzzle.rows[0]),
        "letters": {f"{r},{c}": letter for (r, c), letter in game.letters.items()},
        "locked": [f"{r},{c}" for r, c in game.locked],
        "hints_used": game.hints_used,
        "solved": game.solved,
        "entries": [{
            "id": entry.id,
            "clue": entry.clue,
            "cells": entry.cells,
        } for entry in puzzle.entries],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Interfața web pentru Crosswords")
    parser.add_argument("--variant", choices=("conditional", "strategy"), default="strategy")
    parser.add_argument("--puzzle", choices=tuple(PUZZLES), default="patterns")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = CrosswordsServer(("127.0.0.1", args.port), Handler)
    server.game = create_game(args.variant, args.seed, PUZZLES[args.puzzle])
    server.variant = args.variant
    server.puzzle_name = args.puzzle
    server.seed = args.seed
    print(f"Crosswords: http://127.0.0.1:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
