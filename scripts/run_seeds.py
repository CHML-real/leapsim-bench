"""Full E1–E6b run at the baseline world with N seeds (default 30)."""
import argparse
from pathlib import Path

from artifacts import positive_int, provenance, write_json
from common import run_all


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=positive_int, default=30)
    ap.add_argument("--out", type=Path, default=Path("results/seeds30/results.json"))
    args = ap.parse_args()
    try:
        origin = provenance()
    except ValueError as exc:
        ap.error(str(exc))
    print(f"baseline, {args.seeds} seeds")
    write_json(args.out, run_all(range(args.seeds), origin))


if __name__ == "__main__":
    main()
