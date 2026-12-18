"""Analyse E7 samples and evaluate the pre-registered claims."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from e7.analyze import analyse, load_samples  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from artifacts import json_value  # noqa: E402


def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and x != x):
        return "—"
    return f"{x:.{nd}f}" if isinstance(x, float) else str(x)


def verdict(p):
    return "not evaluable" if p is None else ("pass" if p else "**FAIL**")


def summary_md(res: dict, meta: dict) -> str:
    cfg = meta["config"]
    out = ["# E7 summary (real models, local Ollama)", "",
           f"Ollama {meta.get('ollama_version')}, {meta.get('platform')}. Config: worlds {cfg['worlds']}, "
           f"masks {cfg['masks']}, temperatures {cfg['taus']}, {cfg['samples']} samples per item.", "",
           f"Claims were registered in {'PREREGISTRATION_E7b.md' if cfg.get('claims') == 'e7b' else 'PREREGISTRATION_E7.md'} before this run. Failures are reported as failures.", ""]
    registered = {"e7": ([0, 1, 2, 3, 4], 6), "e7b": ([5, 6, 7, 8, 9], 5)}[cfg.get("claims", "e7")]
    if cfg["worlds"] != registered[0] or cfg["samples"] < registered[1]:
        out += ["**Smoke run: smaller than the registered design (5 worlds, 6 samples). "
                "The verdicts below only check the pipeline; they are not claim evaluations.**", ""]
    for model, claims in res["claims"].items():
        out += [f"## {model}", "", "| ID | Hypothesis | Claim | Value | 95% CI | Result |",
                "| --- | --- | --- | --- | --- | --- |"]
        for c in claims:
            ci = "—" if c["ci95"][0] != c["ci95"][0] else f"[{fmt(c['ci95'][0])}, {fmt(c['ci95'][1])}]"
            out.append(f"| {c['id']} | {c['hypothesis']} | {c['statement']} | {fmt(c['value'])} | {ci} | "
                       f"{verdict(c['passed'])} |")
        forced = len(cfg.get("allow_unknown", [True])) > 1
        out += ["", ("| unknown allowed " if forced else "") + "| tau | mask | accuracy | sample error | abstain | confidence | intuition | hallucination "
                "| acc lookup | acc inference | acc unsupported | AUROC conf | AUROC ground | seconds |",
                ("| --- " if forced else "") + "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in res["models"][model]:
            out.append((f"| {'yes' if r['allow_unknown'] else 'no'} " if forced else "") + f"| {r['tau']} | {r['mask']} | {fmt(r['accuracy'])} | {fmt(r['sample_error'])} | "
                       f"{fmt(r['abstain'])} | {fmt(r['confidence'])} | {fmt(r['intuition_rate'])} | "
                       f"{fmt(r['hallucination_rate'])} | {fmt(r['accuracy_lookup'])} | "
                       f"{fmt(r['accuracy_inference'])} | {fmt(r['accuracy_unsupported'])} | "
                       f"{fmt(r['auroc_confidence_novel'])} | {fmt(r['auroc_grounding_novel'])} | "
                       f"{fmt(r['seconds'], 0)} |")
        out.append("")
    e, c = res["ensemble"], res["ensemble_claim"]
    out += ["## Ensemble across models" + (" (forced guesses)" if cfg.get("claims") == "e7b" else ""), ""]
    if e.get("evaluable"):
        out.append(f"{e['members']} models, {e['items']} items: rho_bar {fmt(e['rho_bar'])}, n_eff "
                   f"{fmt(e['n_eff'], 2)}, plurality accuracy {fmt(e['plurality_accuracy'])}, unanimous "
                   f"{fmt(e['unanimous_rate'])} with accuracy {fmt(e['unanimous_accuracy'])}.")
    out += ["", f"{c['id']} ({c['hypothesis']}): {c['statement']} — {verdict(c['passed'])}.", ""]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=Path("results/e7"))
    args = ap.parse_args()
    meta = json.loads((args.results / "run_meta.json").read_text(encoding="utf-8"))
    samples = load_samples(args.results / "samples.jsonl")
    res = analyse(samples, meta["config"])
    res["meta"] = meta
    (args.results / "results.json").write_text(json.dumps(json_value(res), indent=1, allow_nan=False) + "\n", encoding="utf-8")
    (args.results / "SUMMARY.md").write_text(summary_md(res, meta), encoding="utf-8")
    print("saved", args.results / "results.json", "and SUMMARY.md")


if __name__ == "__main__":
    main()
