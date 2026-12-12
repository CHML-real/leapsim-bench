"""Shared runner: run leapsim experiments with given seeds and world parameters."""
from __future__ import annotations

import json
import math
import platform
import time
from functools import partial
from importlib.metadata import version
from pathlib import Path
from typing import Any

from leapsim import experiments as ex
from leapsim.claims import evaluate_claims

PACKAGES = ("leapsim", "epistemic-space", "kledger", "epistemic-gate", "duens", "mapie", "numpy", "scipy")


def json_value(value: Any) -> Any:
    """Undefined statistics become JSON null."""
    if isinstance(value, dict):
        return {k: json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_value(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def run_all(seeds: range, world_kw: dict[str, Any] | None = None, log: bool = True) -> dict[str, Any]:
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
        if log:
            print(f"  {name} {time.monotonic() - start:.0f}s", flush=True)
    results = json_value(results)
    results["claims"] = evaluate_claims(results)
    results["config"] = environment(seeds, world_kw, time.monotonic() - start)
    return results


def environment(seeds: range, world_kw: dict[str, Any] | None, seconds: float) -> dict[str, Any]:
    return {
        "schema_version": 2,
        "seeds": list(seeds),
        "world_kw": world_kw or {},
        "versions": {p: version(p) for p in PACKAGES},
        "python": platform.python_version(),
        "machine": platform.machine(),
        "runtime_seconds": round(seconds, 1),
    }


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(json_value(data), indent=1, allow_nan=False) + "\n", encoding="utf-8")
    print("saved", path)
