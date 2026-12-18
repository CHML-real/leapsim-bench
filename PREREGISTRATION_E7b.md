# E7b pre-registration: second round on real language models

Registered 2026-12-19, after the first E7 round (`results/e7/`) and before any E7b sample was
generated. The registered analysis is `claims_e7b` in `e7/analyze.py` at the commit that adds this
file. Changes after the first E7b run are recorded in `docs/dev/decisions.md` and reported as post-hoc.

## Why a second round

The first round (see `results/e7/DIAGNOSTICS.md`, post-hoc) showed two design problems:

1. Models answered `unknown` on most inference items (qwen2.5 74%, gemma2 63%), so the error counts
   mixed abstention with wrong answers, and the leap the hypotheses are about was mostly declined.
2. Temperature 0.2 → 1.2 hardly changed the answers of two models (agreement 0.99 → 0.96), so the
   temperature claims had a weak manipulation.

The first-round claims and verdicts stand as reported. E7b does not re-test them on the old data.

## Changes

| | E7 | E7b |
| --- | --- | --- |
| Worlds | 0–4 | 5–9 (new, unseen) |
| Mask | 0, 0.25, 0.5 | 0, 0.5 |
| Temperature τ | 0.2, 0.7, 1.2 | 0.2, 1.0, 2.0 |
| Unknown allowed | yes | yes, and a **forced-guess** condition (prompt and JSON schema without `unknown`) |
| Samples per item | 6 | 5 |
| Models | qwen2.5:7b, llama3.1:8b, gemma2:9b | same tags |

Task, labels and statistics are as in `PREREGISTRATION_E7.md` (confidence = modal agreement,
grounded = modal answer equals the answer the prompt supports, novel = not a lookup;
intuition = correct and novel, hallucination = wrong with confidence ≥ 0.5; 95% percentile
intervals from 2,000 bootstrap resamples, paired by (world, mask, person) across the abstention
factor and by (world, person) within it). τ_lo, τ_mid, τ_hi = 0.2, 1.0, 2.0.

## Claims

Evaluated per model.

| ID | Hypothesis | Statement | Pass if |
| --- | --- | --- | --- |
| E7b-C1 | H1 | Forcing a guess raises accuracy on inference items at τ_mid (the model can make the leap it otherwise declines) | paired difference CI lower bound > 0 |
| E7b-C2a | H1 | Forcing a guess raises the intuition rate at τ_mid | CI lower bound > 0 |
| E7b-C2b | H1 | Forcing a guess raises the hallucination rate at τ_mid (with C2a: both come from the same leap) | CI lower bound > 0 |
| E7b-C3 | H1 | Forced guesses: raising τ from 0.2 to 2.0 raises the sample error rate at mask 0 | CI lower bound > 0 |
| E7b-C4 | H1 | Forced guesses: the hallucination rate is lower at τ 2.0 than at 0.2 (synthetic E1 direction) | CI lower bound > 0 |
| E7b-C5 | H2 | Forced guesses with every needed fact present (mask 0, τ 0.2, supported items): the modal answer still errs | error CI lower bound > 0 |
| E7b-C6 | H2 | Forced guesses: masking 0.5 lowers accuracy at τ_mid | CI lower bound > 0 |
| E7b-C7 | H1 | Forced guesses, novel items at τ_mid: grounding separates correct answers better than agreement confidence | AUROC gap CI lower bound > 0 |
| E7b-C8 | H3 | Forced guesses, τ_mid: precision gate mean unconditional violation share over α ∈ {0.1, 0.2, 0.3} ≤ 0.10 | value ≤ 0.10 |
| E7b-C9 | H4 | Forced guesses, τ_mid, three models: member errors are positively correlated | ρ̄ > 0 |

Runs smaller than this design (other worlds, fewer samples) are smoke tests, not claim evaluations.
