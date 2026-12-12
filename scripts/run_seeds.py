"""Full E1–E6b run at the baseline world with N seeds (default 30)."""
import argparse
from pathlib import Path

from common import run_all, write_json


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--out", type=Path, default=Path("results/seeds30/results.json"))
    args = ap.parse_args()
    print(f"baseline, {args.seeds} seeds")
    write_json(args.out, run_all(range(args.seeds)))


if __name__ == "__main__":
    main()
