# leapsim-bench

Benchmark runs of [leapsim](https://github.com/CHML-real/leapsim): the stage-3 results (30 seeds, a one-at-a-time
sensitivity sweep, and the E6b calibration ablation), with the exact package versions that produced them.

All results are **synthetic**. They test the simulator's pre-registered claims (`leapsim.claims`, C1a–C6b);
they are not validation on real language models (planned experiment E7).

See [results/SUMMARY.md](results/SUMMARY.md) for the tables.

## Reproduce

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt           # pinned commits of leapsim and its four sibling packages
python scripts/run_seeds.py --seeds 30              # ~2.5 min on 2 CPU cores  -> results/seeds30/
python scripts/run_sweep.py                         # ~6 min                    -> results/sweep/
python scripts/run_e6b_ablation.py                  # ~40 s                     -> results/e6b_ablation/
python scripts/summarize.py                         #                           -> results/SUMMARY.md
```

Every result file records the seeds, world parameters, package versions, Python version and runtime.
Undefined statistics are JSON `null`.

## Layout

| Path | Content |
| --- | --- |
| `requirements.txt` | pinned commits: leapsim, epistemic-space, kledger, epistemic-gate, duens |
| `configs/sweep.json` | sweep configurations (signal, known class share, context size) |
| `scripts/` | runners and the summary writer |
| `results/seeds30/` | baseline world, seeds 0–29 |
| `results/sweep/` | one file per configuration and `claims_matrix.json` |
| `results/e6b_ablation/` | E6b with and without temperature-calibrated MDL gains |

## Contributors

- 이채문 (Chaemun Lee) — [CHML-real](https://github.com/CHML-real), author
- Claude (Anthropic) — co-author

## License

MIT
