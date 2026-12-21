"""Run synthetic latency checks. Optionally compare with a same-machine JSON baseline."""

import argparse
import json
import statistics
import time
from pathlib import Path

from helixio_ai import request
from helixio_ai.evaluation import BOOK

parser = argparse.ArgumentParser()
parser.add_argument("--baseline", type=Path)
parser.add_argument("--max-ratio", type=float, default=1.50)
args = parser.parse_args()
results = {}
for name, prompt in {
    "risk": "Risk: " + BOOK,
    "flows": "Explain: " + BOOK,
    "native_fx": "Native: FxOption 1 delta=0.30",
}.items():
    anchor = request(prompt)
    samples = []
    for _ in range(11):
        start = time.perf_counter_ns()
        result = request(prompt)
        samples.append((time.perf_counter_ns() - start) / 1e6)
        if result != anchor:
            raise SystemExit(f"{name} result changed between repeats")
    results[name] = {
        "median_ms": statistics.median(samples),
        "max_ms": max(samples),
        "digest": anchor["audit"]["sha256"],
    }
print(json.dumps(results, indent=2))
if args.baseline:
    baseline = json.loads(args.baseline.read_text())
    for name, row in results.items():
        if (
            row["digest"] != baseline[name]["digest"]
            or row["median_ms"] > args.max_ratio * baseline[name]["median_ms"]
        ):
            raise SystemExit(f"Regression in {name}")
