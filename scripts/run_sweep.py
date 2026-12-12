"""One-at-a-time sensitivity sweep of world parameters (configs/sweep.json).

Every configuration runs E1–E6b and the pre-registered claims; the claim
matrix shows whether each conclusion keeps its direction across the sweep.
"""
import argparse
import json
from pathlib import Path

from common import run_all, write_json


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=Path("configs/sweep.json"))
    ap.add_argument("--out", type=Path, default=Path("results/sweep"))
    ap.add_argument("--only", nargs="*", help="run only these configuration names")
    args = ap.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    seeds = range(cfg["seeds"])
    for item in cfg["configs"]:
        if args.only and item["name"] not in args.only:
            continue
        print(f"{item['name']}: {item['world_kw']} ({cfg['seeds']} seeds)")
        write_json(args.out / f"{item['name']}.json", run_all(seeds, item["world_kw"]))
    matrix = {}
    for item in cfg["configs"]:
        path = args.out / f"{item['name']}.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            matrix[item["name"]] = {c["id"]: c["passed"] for c in data["claims"]}
    write_json(args.out / "claims_matrix.json", matrix)


if __name__ == "__main__":
    main()
