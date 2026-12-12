---
license: mit
pretty_name: leapsim-bench
tags:
  - synthetic
  - simulation
  - uncertainty
  - conformal-prediction
  - ensembles
---

# leapsim-bench

Result files from [leapsim](https://github.com/CHML-real/leapsim) runs: a 30-seed baseline, a one-at-a-time
sensitivity sweep (7 configurations, 10 seeds each) and the E6b calibration ablation.
The scripts, decision log and history are in [CHML-real/leapsim-bench](https://github.com/CHML-real/leapsim-bench).

All results are **synthetic**. They test the simulator claims in `leapsim.claims` (C1a–C6b). They are not
validation on real language models. C3 was amended after the initial sweep; `results/SUMMARY.md` reports
the original and amended verdicts side by side.

| Path | Content |
| --- | --- |
| `results/seeds30/results.json` | baseline world, seeds 0–29 |
| `results/sweep/*.json` | sweep configurations and `claims_matrix.json` |
| `results/e6b_ablation/results.json` | E6b with and without temperature calibration |
| `results/SUMMARY.md` | summary tables |
| `configs/sweep.json`, `requirements.txt` | sweep definition and pinned dependencies |

Each result file records its seeds, world overrides, package versions, Git commits, Python version,
machine and runtime. Undefined statistics are JSON `null`.
