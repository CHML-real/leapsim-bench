"""Validate a complete benchmark run and write its summary."""
import argparse
import json
from pathlib import Path
from statistics import fmean

from artifacts import claim_status, load_sweep, read_json, read_result, result_provenance, run_config, write_text

C3_LIMIT = 0.10


def fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def verdict(passed):
    if passed is None:
        return "not evaluable"
    return "pass" if passed else "**FAIL**"


def claims_table(claims):
    lines = ["| ID | Hypothesis | Claim | Value | Reference | Result |", "| --- | --- | --- | --- | --- | --- |"]
    for c in claims:
        lines.append(f"| {c['id']} | {c['hypothesis']} | {c['statement']} | {fmt(c['value'])} | "
                     f"{fmt(c['reference'])} | {verdict(c['passed'])} |")
    return "\n".join(lines)


def e3_diagnostics(results):
    rows = [row for profile in results["E3"]["profiles"] for row in profile["rows"]]
    # The original C3 averaged conditional rates over settings with defined rates.
    conditional = [row["risk_violation"] for row in rows if row["risk_violation"] is not None]
    unconditional = [(row["risk_violation"] or 0.0) * (1 - row["empty_gate_frac"]) for row in rows]
    return (fmean(conditional) if conditional else None, max(unconditional),
            fmean(row["coverage"] for row in rows))


def original_c3(rate):
    return f"{fmt(rate)} ({verdict(None if rate is None else rate <= C3_LIMIT)})"


def build_summary(root: Path, sweep_config: Path) -> str:
    base_path = root / "seeds30/results.json"
    baseline = read_result(base_path)
    cfg = baseline["config"]
    origin = result_provenance(cfg, base_path)
    seeds = cfg["seeds"]
    if seeds != list(range(len(seeds))) or cfg.get("world_kw") != {} or cfg.get("experiment") != "full":
        raise ValueError(f"{base_path}: expected a baseline run with consecutive seeds starting at 0.")
    ids = list(claim_status(baseline, base_path))

    original, worst, coverage = e3_diagnostics(baseline)
    out = ["# leapsim-bench summary", "",
           f"Synthetic results only. leapsim commit `{origin['commits']['leapsim'][:12]}`, "
           f"on Python {cfg['python']} ({cfg['machine']}). The baseline took {cfg['runtime_seconds']:.1f} s.", "",
           "C3 was amended after the initial sweep (see [decision log](../docs/dev/decisions.md)). "
           "The main C3 column uses the amended definition. Original C3 averages the conditional "
           "violation rates over settings with admissions, using the original 0.10 limit. "
           "Both scores below use the same synthetic observations.", "",
           f"## Baseline, {len(seeds)} seeds", "", claims_table(baseline["claims"]), "",
           f"Original C3 was {original_c3(original)}. The worst single-setting unconditional E3 violation "
           f"share was {worst:.3f}. Mean test coverage across settings was {coverage:.1%}.", ""]

    sweep_seeds, configs = load_sweep(sweep_config)
    matrix_path = root / "sweep/claims_matrix.json"
    matrix = {}
    out += [f"## One-at-a-time sweep, {len(sweep_seeds)} seeds per configuration", "",
            "| Configuration | World | " + " | ".join(ids)
            + " | Original C3 | E3 worst setting | Mean E3 coverage |",
            "| --- | --- | " + " | ".join("---" for _ in ids) + " | --- | --- | --- |"]
    for name, world_kw in configs.items():
        path = root / f"sweep/{name}.json"
        data = read_result(path, run_config(sweep_seeds, world_kw, "full", origin))
        status = claim_status(data, path)
        if status.keys() != set(ids):
            raise ValueError(f"{path}: claim IDs differ from the baseline. Regenerate this result.")
        matrix[name] = status
        cells = [verdict(status[i]) for i in ids]
        world = ", ".join(f"{k}={v}" for k, v in data["config"]["world_kw"].items()) or "baseline"
        original, worst, coverage = e3_diagnostics(data)
        out.append(f"| {name} | {world} | " + " | ".join(cells)
                   + f" | {original_c3(original)} | {worst:.2f} | {coverage:.1%} |")
    if json.dumps(read_json(matrix_path), sort_keys=True) != json.dumps(matrix, sort_keys=True):
        raise ValueError(f"{matrix_path}: claim matrix differs from the result files. Regenerate the sweep.")
    out.append("")

    abl_path = root / "e6b_ablation/results.json"
    abl = read_result(abl_path, run_config(range(len(seeds)), None, "e6b_ablation", origin))
    runtime = abl["config"]["runtime_seconds"]
    out += [f"## E6b temperature calibration of MDL gains ({len(seeds)} seeds, {runtime:.1f} s)", "",
            "Final round, mean over seeds.", "",
            "| Calibrated | Policy | VI to true ontology | Groups (true 18) | Twins merged (of 6) | "
            "False merged pairs | Held-out accuracy |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for key in ("calibrate_True", "calibrate_False"):
        for policy in ("mdl_bidirectional", "mdl_split_only", "no_change", "always_random"):
            z = abl[key][policy][-1]
            out.append(f"| {abl[key]['calibrated']} | {policy} | {fmt(z['vi'])} | {fmt(z['groups'], 1)} | "
                       f"{fmt(z['twins_merged'], 1)} | {fmt(z['false_merged_pairs'], 1)} | {fmt(z['held_acc'])} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=Path("configs/sweep.json"))
    ap.add_argument("--results", type=Path, default=Path("results"))
    args = ap.parse_args()
    try:
        summary = build_summary(args.results, args.config)
        write_text(args.results / "SUMMARY.md", summary)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
