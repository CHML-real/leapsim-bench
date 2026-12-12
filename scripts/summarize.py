"""Write results/SUMMARY.md from the result files."""
import json
from pathlib import Path

R = Path("results")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def claims_table(claims):
    lines = ["| ID | Hypothesis | Claim | Value | Reference | Result |", "| --- | --- | --- | --- | --- | --- |"]
    for c in claims:
        res = "pass" if c["passed"] else ("not evaluable" if c["passed"] is None else "**FAIL**")
        lines.append(f"| {c['id']} | {c['hypothesis']} | {c['statement']} | {fmt(c['value'])} | "
                     f"{fmt(c['reference'])} | {res} |")
    return "\n".join(lines)


def unconditional_violation(results):
    """Post-hoc diagnostic: violation share over all seeds (abstention = no violation),
    the quantity Learn-then-Test controls. Worst row across profiles."""
    worst = 0.0
    for p in results["E3"]["profiles"]:
        for row in p["rows"]:
            if row["risk_violation"] is not None:
                worst = max(worst, row["risk_violation"] * (1 - row["empty_gate_frac"]))
    return worst


def main():
    s30 = load(R / "seeds30/results.json")
    cfg = s30["config"]
    out = ["# leapsim-bench summary", "",
           f"Synthetic results only (not validated on real models). leapsim {cfg['versions']['leapsim']}, "
           f"Python {cfg['python']}, {cfg['machine']}; baseline run {cfg['runtime_seconds']} s.", "",
           f"## Baseline, {len(cfg['seeds'])} seeds", "", claims_table(s30["claims"]), "",
           f"Post-hoc diagnostic (not a pre-registered claim): worst unconditional E3 violation share "
           f"= {unconditional_violation(s30):.3f} (target ≤ 0.10).", ""]

    sweep_cfg = load("configs/sweep.json")
    matrix = load(R / "sweep/claims_matrix.json")
    ids = list(next(iter(matrix.values())))
    out += [f"## One-at-a-time sweep, {sweep_cfg['seeds']} seeds per configuration", "",
            "| Configuration | World | " + " | ".join(ids) + " | E3 unconditional (post hoc) |",
            "| --- | --- | " + " | ".join("---" for _ in ids) + " | --- |"]
    for item in sweep_cfg["configs"]:
        name = item["name"]
        if name not in matrix:
            continue
        data = load(R / f"sweep/{name}.json")
        cells = ["pass" if matrix[name][i] else ("—" if matrix[name][i] is None else "**FAIL**") for i in ids]
        world = ", ".join(f"{k}={v}" for k, v in item["world_kw"].items()) or "baseline"
        out.append(f"| {name} | {world} | " + " | ".join(cells) + f" | {unconditional_violation(data):.2f} |")
    out.append("")

    abl = load(R / "e6b_ablation/results.json")
    out += ["## E6b: temperature calibration of MDL gains (final round, mean over seeds)", "",
            "| Calibrated | Policy | VI to true ontology | Groups (true 18) | Twins merged (of 6) | "
            "False merged pairs | Held-out accuracy |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for key in ("calibrate_True", "calibrate_False"):
        for policy in ("mdl_bidirectional", "mdl_split_only", "no_change", "always_random"):
            z = abl[key][policy][-1]
            out.append(f"| {key.split('_')[1]} | {policy} | {fmt(z['vi'])} | {fmt(z['groups'], 1)} | "
                       f"{fmt(z['twins_merged'], 1)} | {fmt(z['false_merged_pairs'], 1)} | {fmt(z['held_acc'])} |")
    out.append("")
    Path(R / "SUMMARY.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("saved", R / "SUMMARY.md")


if __name__ == "__main__":
    main()
