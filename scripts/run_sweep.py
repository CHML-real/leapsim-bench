"""One-at-a-time sensitivity sweep of world parameters (configs/sweep.json)."""
import argparse
from pathlib import Path

from filelock import FileLock

from artifacts import claim_status, load_sweep, provenance, read_result, run_config, write_json
from common import run_all


def collect_existing(out: Path, configs: dict, selected: set[str]) -> dict:
    matrix = {}
    for name, expected in configs.items():
        path = out / f"{name}.json"
        if name not in selected and path.exists():
            matrix[name] = claim_status(read_result(path, expected), path)
    return matrix


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=Path("configs/sweep.json"))
    ap.add_argument("--out", type=Path, default=Path("results/sweep"))
    ap.add_argument("--only", nargs="+", help="run only these configuration names")
    args = ap.parse_args()
    try:
        seeds, world_configs = load_sweep(args.config)
        selected = set(args.only if args.only is not None else world_configs)
        unknown = selected - world_configs.keys()
        if unknown:
            raise ValueError(f"unknown sweep configurations: {', '.join(sorted(unknown))}")
        origin = provenance()
        expected = {name: run_config(seeds, world, "full", origin) for name, world in world_configs.items()}
        collect_existing(args.out, expected, selected)

        fresh = {}
        for name, world in world_configs.items():
            if name in selected:
                print(f"{name}: {world} ({len(seeds)} seeds)")
                fresh[name] = run_all(seeds, origin, world)
        fresh_status = {name: claim_status(data, args.out / f"{name}.json") for name, data in fresh.items()}

        args.out.mkdir(parents=True, exist_ok=True)
        with FileLock(str(args.out / ".sweep.lock")):
            matrix = collect_existing(args.out, expected, selected)
            matrix.update(fresh_status)
            for name, data in fresh.items():
                write_json(args.out / f"{name}.json", data)
            ordered = {name: matrix[name] for name in world_configs if name in matrix}
            write_json(args.out / "claims_matrix.json", ordered)
    except ValueError as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
