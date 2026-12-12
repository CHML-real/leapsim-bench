"""Shared runner: run leapsim experiments with given seeds and world parameters."""
from __future__ import annotations

import time
from functools import partial
from typing import Any

from leapsim import experiments as ex
from leapsim.claims import evaluate_claims

from artifacts import json_value, run_config


def run_all(seeds: range, origin: dict, world_kw: dict[str, Any] | None = None) -> dict[str, Any]:
    experiments = [
        ("E1", ex.e1_leap),
        ("E2", ex.e2_error_sources),
        ("E3", partial(ex.e3_boundaries, alphas=(0.4, 0.5, 0.6))),
        ("E4", ex.e4_dual_ensemble),
        ("E5", ex.e5_growth),
        ("E6", ex.e6_ontology),
        ("E6b", ex.e6b_twins),
    ]
    results: dict[str, Any] = {}
    start = time.monotonic()
    for name, run in experiments:
        results[name] = run(seeds=seeds, world_kw=world_kw)
        print(f"  {name} {time.monotonic() - start:.0f}s", flush=True)
    results = json_value(results)
    results["claims"] = evaluate_claims(results)
    results["config"] = {**run_config(seeds, world_kw, "full", origin),
                         "runtime_seconds": round(time.monotonic() - start, 6)}
    return results
