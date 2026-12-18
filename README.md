# leapsim-bench

[![Hugging Face dataset](https://img.shields.io/badge/%F0%9F%A4%97%20dataset-leapsim--bench-yellow)](https://huggingface.co/datasets/CHML-real/leapsim-bench) [![License: CHML Restricted](https://img.shields.io/badge/license-CHML%20Restricted-red.svg)](LICENSE)

Benchmark runs of [leapsim](https://github.com/CHML-real/leapsim): the stage-3 results (30 seeds, a one-at-a-time
sensitivity sweep, and the E6b calibration ablation), with a lock for the runtime dependencies.

All results are **synthetic**. They test the simulator claims in `leapsim.claims` (C1a–C6b).
C3 was amended after the initial sweep. The summary reports both definitions using the same observations.
Validation on real language models is planned as E7.

See [results/SUMMARY.md](results/SUMMARY.md) for the tables. The same result files are published as the
Hugging Face dataset [CHML-real/leapsim-bench](https://huggingface.co/datasets/CHML-real/leapsim-bench).

```python
from huggingface_hub import hf_hub_download

path = hf_hub_download("CHML-real/leapsim-bench", "results/seeds30/results.json", repo_type="dataset")
```

## Reproduce

The checked-in results were regenerated on Python 3.12.16 (x86_64). The pinned commits have the same
package code as the PyPI releases leapsim 0.2.0 and epistemic-space, kledger, epistemic-gate and duens 0.1.1;
only the version strings differ.

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt           # pinned Git commits and runtime package versions
python scripts/run_seeds.py --seeds 30              # ~2.5 min on 2 CPU cores  -> results/seeds30/
python scripts/run_sweep.py                         # ~6 min                    -> results/sweep/
python scripts/run_e6b_ablation.py                  # ~40 s                     -> results/e6b_ablation/
python scripts/summarize.py                         #                           -> results/SUMMARY.md
```

Each experiment result records the seeds, world overrides, installed package versions and Git commits,
Python version, machine architecture, and elapsed runtime. Undefined statistics are JSON `null`.

Use `run_sweep.py --only NAME` to refresh one or more configurations under the same conditions. A
partial sweep can start in an empty output directory. Existing unselected results must match the
requested seeds, world overrides, and environment. After changing these conditions, run the
entire sweep or use a fresh output directory. The summary requires a complete sweep and verifies
the claims matrix against the underlying results. Baseline and ablation must use the same seeds.

The runners support `--out`. For results in a separate directory with the same layout, use
`summarize.py --results DIRECTORY`. Pass the same `--config` to the sweep and summary when using
a custom configuration. Historical schema-2 results are available at commit `0c7a15b`. Regenerate
them with the current runners to use them in the current summary.

Run the workflow regression tests with `python -m unittest discover -s tests -v` after installing
the locked dependencies.

## E7: real models on your own GPU

E7 runs the same hypotheses on real language models served locally by [Ollama](https://ollama.com).
The claims and analysis are fixed in [PREREGISTRATION_E7.md](PREREGISTRATION_E7.md).

```bash
ollama pull qwen2.5:7b && ollama pull llama3.1:8b && ollama pull gemma2:9b   # each fits in 12 GB VRAM
python scripts/run_e7.py --config configs/e7_quick.json --out results/e7_quick   # smoke test, ~1,150 requests
python scripts/run_e7.py                         # full run -> results/e7/ (12,960 requests per model, resumable)
python scripts/analyze_e7.py                     # -> results/e7/results.json and SUMMARY.md
```

On Windows, `scripts/windows/run_e7.bat` does all of this in one double-click without installing anything
system-wide: it clones or updates `%USERPROFILE%\leapsim-bench`, creates `.venv`, downloads a portable
Ollama and the three models into `.ollama` (about 17 GB), serves it on port 11435, runs the smoke test
and the full run, and stops that Ollama at the end. Deleting the folder removes everything.

Round 2 (E7b, [PREREGISTRATION_E7b.md](PREREGISTRATION_E7b.md)) adds a forced-guess condition and a wider
temperature range on new worlds: `scripts/windows/run_e7b.bat`, or `run_e7.py --config configs/e7b.json --out results/e7b`.

The runner appends one line per sample to `samples.jsonl` and skips samples already there, so
it can be stopped and restarted. `--models` runs a subset; models can be added to the same run
later. `run_meta.json` records the config, the Ollama version and the model digests.

## Layout

| Path | Content |
| --- | --- |
| `requirements.txt` | pinned Git commits and Python runtime dependencies |
| `configs/sweep.json` | sweep configurations (signal, known class share, context size) |
| `scripts/` | runners and the summary writer |
| `results/seeds30/` | baseline world, seeds 0–29 |
| `results/sweep/` | one file per configuration and `claims_matrix.json` |
| `results/e6b_ablation/` | E6b with and without temperature-calibrated MDL gains |
| `e7/`, `configs/e7*.json` | E7 task world, Ollama client, runner and analysis |
| `results/e7/` | E7 samples and results (written on your machine) |
| `tests/` | regression tests for result reuse and the summary |
| `hf/README.md` | dataset card for the Hugging Face copy |
| `.github/workflows/hf-upload.yml` | manual upload of `results/`, `configs/` and `requirements.txt` to Hugging Face (secret `HF_TOKEN`) |

## Related packages

| Package | Role |
| --- | --- |
| [epistemic-space](https://pypi.org/project/epistemic-space/) | shared types: predictive simplex, partition lattice, prompt lattice, five-axis outcome, cost ledger |
| [kledger](https://pypi.org/project/kledger/) | two-store knowledge ledger with an append-only event log |
| [epistemic-gate](https://pypi.org/project/epistemic-gate/) | validity gate, efficiency frontier and ontology gate on a MAPIE backend |
| [duens](https://pypi.org/project/duens/) | dual ensembles, error-correlation estimates and minority hypotheses |
| [leapsim](https://pypi.org/project/leapsim/) | simulation testbed built on the four packages above |
| **leapsim-bench** (this repository) | benchmark runs; results also on [Hugging Face](https://huggingface.co/datasets/CHML-real/leapsim-bench) |

## Contributors

- 이채문 (Chaemun Lee) — [CHML-real](https://github.com/CHML-real), author
- Claude (Anthropic) — co-author

## License

CHML Restricted License (Korea Exclusion) v1.0 — see [LICENSE](LICENSE).
Use by nationals and legal entities of the Republic of Korea is not permitted, except for the author, Chaemun Lee (이채문).
Versions released before 2026-12-17 remain under the MIT License.
