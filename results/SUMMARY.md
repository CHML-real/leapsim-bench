# leapsim-bench summary

Synthetic results only. leapsim commit `30ba9656291d`, on Python 3.12.16 (x86_64). The baseline took 215.6 s.

C3 was amended after the initial sweep (see [decision log](../docs/dev/decisions.md)). The main C3 column uses the amended definition. Original C3 averages the conditional violation rates over settings with admissions, using the original 0.10 limit. Both scores below use the same synthetic observations.

## Baseline, 30 seeds

| ID | Hypothesis | Claim | Value | Reference | Result |
| --- | --- | --- | --- | --- | --- |
| C1a | H2 | Prompt masking (0.5) lowers task value at tau=1: prompt_effect > 0 | 0.417 | 0.000 | pass |
| C1b | H2 | Model error (0.6) lowers task value at tau=1: model_effect > 0 | 0.251 | 0.000 | pass |
| C2 | H2 | A complete prompt still leaves world error > 0 (completeness is not truth) | 0.269 | 0.000 | pass |
| C3 | H3 | Validity gate: mean unconditional violation share over E3 settings <= 0.10 (abstention = no violation; amended 2026-12-12) | 0.005 | 0.100 | pass |
| C4a | H4 | Unanimous accuracy falls when shared error rises (rho 0 -> 0.9, same ontology) | 0.436 | 0.699 | pass |
| C4b | H4 | Crossed ontologies beat a shared ontology in plurality accuracy at every rho | 0.055 | 0.000 | pass |
| C5a | H5 | Self-admission without verification has negative net claims per cost | -2.809 | 0.000 | pass |
| C5b | H5 | Audit with retraction raises store precision over gate + verifier | 0.942 | 0.823 | pass |
| C5c | H5 | No condition shows explosive (power exponent > 1) growth of distinct novel classes | 0.000 | 1.000 | pass |
| C6 | H6 | MDL split choice beats budget-matched random splitting in held-out accuracy | 0.400 | 0.392 | pass |
| C6b | H6 | Bidirectional MDL ends closer (VI) to the true ontology than split-only or random | 0.003 | 0.337 | pass |

Original C3 was 0.005 (pass). The worst single-setting unconditional E3 violation share was 0.067. Mean test coverage across settings was 15.5%.

## One-at-a-time sweep, 10 seeds per configuration

| Configuration | World | C1a | C1b | C2 | C3 | C4a | C4b | C5a | C5b | C5c | C6 | C6b | Original C3 | E3 worst setting | Mean E3 coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | baseline | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.005 (pass) | 0.10 | 16.2% |
| signal_1.5 | signal=1.5 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.000 (pass) | 0.00 | 6.0% |
| signal_3.5 | signal=3.5 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.000 (pass) | 0.00 | 18.5% |
| known_0.3 | known_frac=0.3 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.021 (pass) | 0.10 | 15.6% |
| known_0.7 | known_frac=0.7 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.010 (pass) | 0.10 | 17.0% |
| m_12 | m=12 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.000 (pass) | 0.00 | 13.1% |
| m_24 | m=24 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | 0.157 (**FAIL**) | 0.10 | 16.4% |

## E6b temperature calibration of MDL gains (30 seeds, 74.3 s)

Final round, mean over seeds.

| Calibrated | Policy | VI to true ontology | Groups (true 18) | Twins merged (of 6) | False merged pairs | Held-out accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| True | mdl_bidirectional | 0.003 | 18.0 | 6.0 | 0.1 | 0.357 |
| True | mdl_split_only | 0.337 | 23.8 | 0.2 | 0.0 | 0.350 |
| True | no_change | 1.020 | 12.0 | 0.2 | 11.8 | 0.186 |
| True | always_random | 0.347 | 24.0 | 0.0 | 0.0 | 0.350 |
| False | mdl_bidirectional | 1.811 | 6.6 | 5.8 | 146.9 | 0.212 |
| False | mdl_split_only | 0.402 | 22.7 | 0.2 | 1.1 | 0.346 |
| False | no_change | 1.020 | 12.0 | 0.2 | 11.8 | 0.186 |
| False | always_random | 0.347 | 24.0 | 0.0 | 0.0 | 0.350 |
