"""E6b with and without temperature calibration of the MDL gains (N seeds)."""
import argparse
import time
from pathlib import Path

from leapsim.experiments import e6b_twins

from artifacts import positive_int, provenance, run_config, write_json


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=positive_int, default=30)
    ap.add_argument("--out", type=Path, default=Path("results/e6b_ablation/results.json"))
    args = ap.parse_args()
    try:
        origin = provenance()
    except ValueError as exc:
        ap.error(str(exc))
    seeds = range(args.seeds)
    start = time.monotonic()
    out = {f"calibrate_{flag}": e6b_twins(seeds=seeds, calibrate=flag) for flag in (True, False)}
    out["config"] = {**run_config(seeds, None, "e6b_ablation", origin),
                     "runtime_seconds": round(time.monotonic() - start, 6)}
    write_json(args.out, out)


if __name__ == "__main__":
    main()
