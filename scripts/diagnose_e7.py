"""Post-hoc diagnostics for E7 (not pre-registered; never used to change a claim verdict)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from e7.analyze import item_rows, load_samples  # noqa: E402


def rate(rows, key):
    return float(np.mean([x[key] for x in rows])) if rows else float("nan")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=Path("results/e7"))
    args = ap.parse_args()
    meta = json.loads((args.results / "run_meta.json").read_text(encoding="utf-8"))
    cfg = meta["config"]
    rows = item_rows(load_samples(args.results / "samples.jsonl"), cfg)
    t_lo, m_lo = min(cfg["taus"]), min(cfg["masks"])
    out = ["# E7 post-hoc diagnostics", "",
           "Not pre-registered. These numbers explain the registered results; they do not replace them.", "",
           "## Where the C2 error comes from (mask 0, tau 0.2, items the prompt supports)", "",
           "| Model | Items | Error | Abstained | Error among answered | Answered errors on rule exceptions | "
           "Answered errors on non-exceptions |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for model in cfg["models"]:
        r = [x for x in rows if x["model"] == model and x["tau"] == t_lo and x["mask"] == m_lo
             and x["kind"] != "unsupported"]
        ans = [x for x in r if x["answered"]]
        wrong = [x for x in ans if not x["correct"]]
        out.append(f"| {model} | {len(r)} | {1 - rate(r, 'correct'):.3f} | {1 - rate(r, 'answered'):.3f} | "
                   f"{1 - rate(ans, 'correct'):.3f} | {sum(x['exception'] for x in wrong)} | "
                   f"{sum(not x['exception'] for x in wrong)} |")
    out += ["", "## Abstention by item kind (all masks and temperatures)", "",
            "| Model | lookup | inference | unsupported |", "| --- | --- | --- | --- |"]
    for model in cfg["models"]:
        cells = []
        for kind in ("lookup", "inference", "unsupported"):
            r = [x for x in rows if x["model"] == model and x["kind"] == kind]
            cells.append(f"{1 - rate(r, 'answered'):.3f}")
        out.append(f"| {model} | " + " | ".join(cells) + " |")
    out += ["", "## Agreement confidence at tau 0.2 and 1.2 (mean over items)", "",
            "| Model | tau 0.2 | tau 1.2 |", "| --- | --- | --- |"]
    for model in cfg["models"]:
        lo = [x for x in rows if x["model"] == model and x["tau"] == min(cfg["taus"])]
        hi = [x for x in rows if x["model"] == model and x["tau"] == max(cfg["taus"])]
        out.append(f"| {model} | {rate(lo, 'confidence'):.3f} | {rate(hi, 'confidence'):.3f} |")
    (args.results / "DIAGNOSTICS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
