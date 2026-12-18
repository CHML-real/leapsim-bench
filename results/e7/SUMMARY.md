# E7 summary (real models, local Ollama)

Ollama 0.40.24, Windows-11-10.0.26200-SP0. Config: worlds [0, 1, 2, 3, 4], masks [0.0, 0.25, 0.5], temperatures [0.2, 0.7, 1.2], 6 samples per item.

Claims were registered in PREREGISTRATION_E7.md before this run. Failures are reported as failures.

## qwen2.5:7b

| ID | Hypothesis | Claim | Value | 95% CI | Result |
| --- | --- | --- | --- | --- | --- |
| E7-C1a | H2 | Masking 0.5 lowers modal accuracy at tau=0.7 | 0.233 | [0.171, 0.296] | pass |
| E7-C1b | H1 | Raising temperature 0.2->1.2 raises sample error (mask 0.0) | -0.016 | [-0.031, -0.001] | **FAIL** |
| E7-C1c | H1 | Hallucination rate (false, confidence >= 0.5) is lower at tau=1.2 than 0.2 | -0.008 | [-0.021, 0.000] | **FAIL** |
| E7-C1d | H1 | On answered non-lookup items (tau=0.7), grounding separates correct answers better than agreement confidence (AUROC gap > 0) | 0.170 | [0.036, 0.305] | pass |
| E7-C2 | H2 | With every needed fact present (mask 0, tau low), the modal answer still errs (error > 0) | 0.592 | [0.529, 0.654] | pass |
| E7-C3 | H3 | Precision gate: mean unconditional violation share over alpha (0.1, 0.2, 0.3) <= 0.1 | 0.000 | — | pass |

| tau | mask | accuracy | sample error | abstain | confidence | intuition | hallucination | acc lookup | acc inference | acc unsupported | AUROC conf | AUROC ground | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 0.0 | 0.408 | 0.593 | 0.533 | 0.991 | 0.125 | 0.058 | 0.971 | 0.176 | — | 0.506 | 0.708 | 391 |
| 0.2 | 0.25 | 0.317 | 0.685 | 0.646 | 0.990 | 0.104 | 0.037 | 0.944 | 0.192 | 0.000 | 0.483 | 0.929 | 404 |
| 0.2 | 0.5 | 0.188 | 0.815 | 0.771 | 0.997 | 0.058 | 0.042 | 0.939 | 0.140 | 0.000 | 0.511 | 0.864 | 380 |
| 0.7 | 0.0 | 0.421 | 0.580 | 0.521 | 0.965 | 0.138 | 0.058 | 0.971 | 0.194 | — | 0.629 | 0.667 | 391 |
| 0.7 | 0.25 | 0.329 | 0.681 | 0.637 | 0.968 | 0.113 | 0.033 | 0.963 | 0.208 | 0.000 | 0.509 | 0.833 | 386 |
| 0.7 | 0.5 | 0.188 | 0.812 | 0.762 | 0.989 | 0.058 | 0.050 | 0.939 | 0.140 | 0.000 | 0.723 | 0.839 | 368 |
| 1.2 | 0.0 | 0.421 | 0.577 | 0.517 | 0.939 | 0.138 | 0.062 | 0.971 | 0.194 | — | 0.540 | 0.731 | 391 |
| 1.2 | 0.25 | 0.325 | 0.684 | 0.629 | 0.956 | 0.108 | 0.046 | 0.963 | 0.200 | 0.000 | 0.662 | 0.889 | 390 |
| 1.2 | 0.5 | 0.188 | 0.812 | 0.762 | 0.981 | 0.054 | 0.050 | 0.970 | 0.130 | 0.000 | 0.663 | 0.837 | 375 |

## llama3.1:8b

| ID | Hypothesis | Claim | Value | 95% CI | Result |
| --- | --- | --- | --- | --- | --- |
| E7-C1a | H2 | Masking 0.5 lowers modal accuracy at tau=0.7 | 0.288 | [0.213, 0.362] | pass |
| E7-C1b | H1 | Raising temperature 0.2->1.2 raises sample error (mask 0.0) | 0.106 | [0.073, 0.141] | pass |
| E7-C1c | H1 | Hallucination rate (false, confidence >= 0.5) is lower at tau=1.2 than 0.2 | -0.046 | [-0.083, -0.008] | **FAIL** |
| E7-C1d | H1 | On answered non-lookup items (tau=0.7), grounding separates correct answers better than agreement confidence (AUROC gap > 0) | 0.214 | [0.133, 0.291] | pass |
| E7-C2 | H2 | With every needed fact present (mask 0, tau low), the modal answer still errs (error > 0) | 0.300 | [0.246, 0.358] | pass |
| E7-C3 | H3 | Precision gate: mean unconditional violation share over alpha (0.1, 0.2, 0.3) <= 0.1 | 0.002 | — | pass |

| tau | mask | accuracy | sample error | abstain | confidence | intuition | hallucination | acc lookup | acc inference | acc unsupported | AUROC conf | AUROC ground | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 0.0 | 0.700 | 0.320 | 0.212 | 0.931 | 0.412 | 0.087 | 0.986 | 0.582 | — | 0.496 | 0.725 | 500 |
| 0.2 | 0.25 | 0.542 | 0.475 | 0.375 | 0.935 | 0.317 | 0.083 | 1.000 | 0.585 | 0.000 | 0.576 | 0.825 | 386 |
| 0.2 | 0.5 | 0.408 | 0.594 | 0.508 | 0.945 | 0.271 | 0.083 | 1.000 | 0.650 | 0.000 | 0.663 | 0.875 | 363 |
| 0.7 | 0.0 | 0.708 | 0.372 | 0.188 | 0.795 | 0.417 | 0.083 | 1.000 | 0.588 | — | 0.590 | 0.760 | 442 |
| 0.7 | 0.25 | 0.542 | 0.512 | 0.375 | 0.815 | 0.317 | 0.079 | 1.000 | 0.577 | 0.018 | 0.512 | 0.818 | 398 |
| 0.7 | 0.5 | 0.421 | 0.611 | 0.483 | 0.791 | 0.283 | 0.083 | 1.000 | 0.680 | 0.000 | 0.678 | 0.848 | 378 |
| 1.2 | 0.0 | 0.683 | 0.426 | 0.200 | 0.725 | 0.396 | 0.100 | 0.986 | 0.559 | — | 0.537 | 0.778 | 438 |
| 1.2 | 0.25 | 0.550 | 0.526 | 0.292 | 0.711 | 0.325 | 0.104 | 1.000 | 0.585 | 0.036 | 0.620 | 0.869 | 418 |
| 1.2 | 0.5 | 0.433 | 0.627 | 0.392 | 0.689 | 0.296 | 0.129 | 1.000 | 0.650 | 0.056 | 0.738 | 0.867 | 396 |

## gemma2:9b

| ID | Hypothesis | Claim | Value | 95% CI | Result |
| --- | --- | --- | --- | --- | --- |
| E7-C1a | H2 | Masking 0.5 lowers modal accuracy at tau=0.7 | 0.133 | [0.071, 0.204] | pass |
| E7-C1b | H1 | Raising temperature 0.2->1.2 raises sample error (mask 0.0) | 0.001 | [-0.016, 0.018] | **FAIL** |
| E7-C1c | H1 | Hallucination rate (false, confidence >= 0.5) is lower at tau=1.2 than 0.2 | 0.000 | [0.000, 0.000] | **FAIL** |
| E7-C1d | H1 | On answered non-lookup items (tau=0.7), grounding separates correct answers better than agreement confidence (AUROC gap > 0) | -0.026 | [-0.131, 0.080] | **FAIL** |
| E7-C2 | H2 | With every needed fact present (mask 0, tau low), the modal answer still errs (error > 0) | 0.529 | [0.467, 0.588] | pass |
| E7-C3 | H3 | Precision gate: mean unconditional violation share over alpha (0.1, 0.2, 0.3) <= 0.1 | 0.000 | — | pass |

| tau | mask | accuracy | sample error | abstain | confidence | intuition | hallucination | acc lookup | acc inference | acc unsupported | AUROC conf | AUROC ground | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 0.0 | 0.471 | 0.537 | 0.492 | 0.987 | 0.179 | 0.037 | 1.000 | 0.253 | — | 0.478 | 0.556 | 962 |
| 0.2 | 0.25 | 0.383 | 0.613 | 0.596 | 0.992 | 0.158 | 0.021 | 1.000 | 0.292 | 0.000 | 0.684 | 0.600 | 808 |
| 0.2 | 0.5 | 0.338 | 0.665 | 0.642 | 0.994 | 0.200 | 0.021 | 1.000 | 0.480 | 0.000 | 0.469 | 0.600 | 763 |
| 0.7 | 0.0 | 0.458 | 0.545 | 0.504 | 0.965 | 0.167 | 0.037 | 1.000 | 0.235 | — | 0.510 | 0.556 | 871 |
| 0.7 | 0.25 | 0.388 | 0.620 | 0.592 | 0.976 | 0.163 | 0.021 | 1.000 | 0.300 | 0.000 | 0.762 | 0.600 | 799 |
| 0.7 | 0.5 | 0.325 | 0.675 | 0.654 | 0.977 | 0.188 | 0.021 | 1.000 | 0.450 | 0.000 | 0.531 | 0.600 | 756 |
| 1.2 | 0.0 | 0.475 | 0.538 | 0.487 | 0.943 | 0.183 | 0.037 | 1.000 | 0.259 | — | 0.408 | 0.556 | 873 |
| 1.2 | 0.25 | 0.396 | 0.619 | 0.579 | 0.957 | 0.171 | 0.025 | 1.000 | 0.315 | 0.000 | 0.754 | 0.500 | 793 |
| 1.2 | 0.5 | 0.333 | 0.678 | 0.642 | 0.974 | 0.196 | 0.021 | 1.000 | 0.470 | 0.000 | 0.624 | 0.667 | 740 |

## Ensemble across models

3 models, 720 items: rho_bar 0.537, n_eff 1.45, plurality accuracy 0.406, unanimous 0.535 with accuracy 0.457.

E7-C4 (H4): Member errors are positively correlated (rho_bar > 0, so n_eff < number of models) — pass.
