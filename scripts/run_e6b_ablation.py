"""E6b with and without temperature calibration of the MDL gains (N seeds)."""
import argparse
from pathlib import Path

from common import environment, write_json
from leapsim.experiments import e6b_twins


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--out", type=Path, default=Path("results/e6b_ablation/results.json"))
    args = ap.parse_args()
    seeds = range(args.seeds)
    out = {f"calibrate_{flag}": e6b_twins(seeds=seeds, calibrate=flag) for flag in (True, False)}
    out["config"] = environment(seeds, None, 0.0)
    write_json(args.out, out)


if __name__ == "__main__":
    main()
