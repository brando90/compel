"""Take a one-shot, score-blind inventory and privately preserve completed cells."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

EXPECTED = tuple("_".join(cell) for cell in itertools.product(
    ("fineweb", "dclm"), (f"p{i}" for i in range(6)), ("cr2048_low", "minlen2048")
))


def preserve(source, destination):
    """Byte copy only. Never parse, print or overwrite a final or an exploratory result."""
    raw = source.read_bytes()
    if not raw:
        raise ValueError(f"Empty artifact {source.name}")
    digest = hashlib.sha256(raw).hexdigest()
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as work:
        temp = Path(work) / "copy"
        temp.write_bytes(raw)
        try:
            os.link(temp, destination)
        except FileExistsError:
            pass
    if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Snapshot conflicts with {source.name}")
    return digest


def harvest(root, private):
    failures = root / "logs" / "failed_cells10.log"
    counts = Counter()
    if failures.is_file():
        counts.update(line.split()[1].replace(":", "_") for line in failures.read_text().splitlines()
                      if line.startswith("FAILED "))
    cells = {}
    for name in EXPECTED:
        folder = root / "runs" / name
        snapshot = private / "runs" / name
        hashes = {}
        final = folder / "final.json"
        marker = folder / "lmeval" / "done"
        row = {"files": hashes, "final_present": final.is_file(), "exploratory_done": marker.is_file(),
               "failed_queue_attempts": counts[name], "held": (folder / "lmeval" / "HELD").exists()}
        meta_path = folder / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text())
            if meta["seed"] != int(name.split("_")[1][1:]) or Path(meta["out"]).name != name:
                raise ValueError(f"Unexpected identity {name}")
            row["planned_steps"] = meta["steps"]
            hashes["meta.json"] = preserve(meta_path, snapshot / "meta.json")
        if final.is_file():
            if not meta_path.exists():
                raise ValueError(f"Missing metadata {name}")
            hashes["final.json"] = preserve(final, snapshot / "final.json")
        if marker.is_file():
            results = list(marker.parent.glob("*/results_*.json"))
            if not final.is_file() or not results:
                raise ValueError(f"Orphan exploratory marker {name}")
            for item in sorted(results):
                rel = item.relative_to(folder)
                hashes[str(rel)] = preserve(item, snapshot / rel)
        if not final.is_file():
            owner = root / "claims" / name / "owner"
            if owner.exists():
                parts = owner.read_text().split()
                if len(parts) == 4 and parts[0] in ("mercury1", "mercury2"):
                    row["claim"] = {"host": parts[0], "gpu": int(parts[1].removeprefix("gpu")),
                                    "daemon_pid": int(parts[2])}
            trainlog = folder / "train_log.jsonl"
            if trainlog.exists():
                # step is zero-based, no intermediate metric is retained
                lines = trainlog.read_text().splitlines(keepends=True)
                logged = [ln for ln in lines if ln.endswith("\n")]
                if logged:
                    row["last_logged_step"] = int(json.loads(logged[-1])["step"])
        cells[name] = row
    totals = {"expected": len(EXPECTED), "started": sum("planned_steps" in r for r in cells.values()),
              "finals": sum(r["final_present"] for r in cells.values()),
              "exploratory": sum(r["exploratory_done"] for r in cells.values()),
              "queue_failures": sum(r["failed_queue_attempts"] for r in cells.values()),
              "held": sum(r["held"] for r in cells.values())}
    return {"as_of_utc": datetime.now(UTC).isoformat(timespec="seconds"), "totals": totals,
            "cells": cells}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    report = harvest(args.root, args.private)
    path = args.private / "receipt.json"
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(report["as_of_utc"], report["totals"], hashlib.sha256(path.read_bytes()).hexdigest())
