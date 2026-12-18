# E7 summary (real models, local Ollama)

Ollama 0.40.24, Windows-11-10.0.26200-SP0. Config: worlds [0], masks [0.0, 0.5], temperatures [0.2, 0.7, 1.2], 4 samples per item.

Claims were registered in PREREGISTRATION_E7.md before this run. Failures are reported as failures.

**Smoke run: smaller than the registered design (5 worlds, 6 samples). The verdicts below only check the pipeline; they are not claim evaluations.**

## qwen2.5:7b

| ID | Hypothesis | Claim | Value | 95% CI | Result |
| --- | --- | --- | --- | --- | --- |
| E7-C1a | H2 | Masking 0.5 lowers modal accuracy at tau=0.7 | 0.062 | [-0.083, 0.208] | **FAIL** |
| E7-C1b | H1 | Raising temperature 0.2->1.2 raises sample error (mask 0.0) | -0.026 | [-0.062, 0.000] | **FAIL** |
| E7-C1c | H1 | Hallucination rate (false, confidence >= 0.5) is lower at tau=1.2 than 0.2 | -0.062 | [-0.146, 0.000] | **FAIL** |
| E7-C1d | H1 | On answered non-lookup items (tau=0.7), grounding separates correct answers better than agreement confidence (AUROC gap > 0) | -0.136 | [-0.436, 0.094] | **FAIL** |
| E7-C2 | H2 | With every needed fact present (mask 0, tau low), the modal answer still errs (error > 0) | 0.667 | [0.542, 0.792] | pass |
| E7-C3 | H3 | Precision gate: mean unconditional violation share over alpha (0.1, 0.2, 0.3) <= 0.1 | 0.000 | — | pass |

| tau | mask | accuracy | sample error | abstain | confidence | intuition | hallucination | acc lookup | acc inference | acc unsupported | AUROC conf | AUROC ground | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 0.0 | 0.333 | 0.672 | 0.625 | 0.979 | 0.042 | 0.042 | 1.000 | 0.059 | — | 0.375 | 0.750 | 169 |
| 0.2 | 0.5 | 0.312 | 0.698 | 0.688 | 0.984 | 0.146 | 0.000 | 0.889 | 0.389 | 0.000 | — | — | 53 |
| 0.7 | 0.0 | 0.375 | 0.651 | 0.604 | 0.964 | 0.083 | 0.021 | 1.000 | 0.118 | — | 0.375 | 0.500 | 60 |
| 0.7 | 0.5 | 0.312 | 0.693 | 0.667 | 0.984 | 0.146 | 0.021 | 0.889 | 0.389 | 0.000 | 1.000 | 0.929 | 50 |
| 1.2 | 0.0 | 0.354 | 0.646 | 0.625 | 0.969 | 0.062 | 0.021 | 1.000 | 0.088 | — | 0.333 | 1.000 | 65 |
| 1.2 | 0.5 | 0.312 | 0.693 | 0.625 | 0.953 | 0.125 | 0.062 | 1.000 | 0.333 | 0.000 | 1.000 | 0.917 | 47 |

## Ensemble across models


E7-C4 (H4): Member errors are positively correlated (needs >= 3 models) — not evaluable.
