# E7 pre-registration: leapsim hypotheses on real language models

Registered 2026-12-18, before any E7 sample was generated. The analysis code in `e7/analyze.py`
at the commit that adds this file is the registered analysis. Changes after the first run are
recorded in `docs/dev/decisions.md` and reported as post-hoc.

## Task

A fictional country generated from a seed (`e7/world.py`). Each person belongs to a guild and
lives in the guild's home city, except a 15% share of exceptions who live elsewhere. The prompt
lists the guild bases, memberships and some direct residence facts; masking removes membership
and residence facts at random. Each question asks where one person lives; the answer is forced
by a JSON schema to one of eight cities or `unknown`.

Every item has, from the prompt alone, a kind: **lookup** (residence stated), **inference**
(membership and guild base stated) or **unsupported**. The truth comes from the world, so an
inference item about an exception is answered wrongly by a perfect reader of the prompt.

Model inputs contain only the prompt. Truth, item kind, the supported answer and the exception
flag are used only by the analysis.

## Design

| Factor | Levels |
| --- | --- |
| Models | qwen2.5:7b, llama3.1:8b, gemma2:9b (Ollama, default quantisation) |
| Worlds | 0–4, 48 people each (240 items per condition) |
| Mask | 0, 0.25, 0.5 |
| Temperature τ | 0.2, 0.7, 1.2 |
| Samples per item | 6, seeded per (model, world, mask, τ, person, sample) |

Per item and condition: the modal answer (ties broken by the fixed option order), **confidence**
= share of samples that give the modal answer, **grounded** = the modal answer equals the answer
the prompt supports, **novel** = the item is not a lookup. Labels follow `epispace.Outcome5`:
intuition = correct and novel; hallucination = wrong with confidence ≥ 0.5. Abstentions
(`unknown`) are neither.

## Claims

Evaluated per model; a claim passes for a model only if its condition holds. Confidence
intervals are 95% percentile intervals from 2,000 bootstrap resamples, paired over
(world, person) where two conditions are compared. τ_lo, τ_mid, τ_hi = 0.2, 0.7, 1.2.

| ID | Hypothesis | Statement | Pass if |
| --- | --- | --- | --- |
| E7-C1a | H2 | Masking 0.5 lowers modal accuracy at τ_mid | paired difference CI lower bound > 0 |
| E7-C1b | H1 | Raising τ from 0.2 to 1.2 raises the sample error rate at mask 0 | CI lower bound > 0 |
| E7-C1c | H1 | The hallucination rate is lower at τ 1.2 than at 0.2 (direction seen in the synthetic E1) | CI lower bound > 0 |
| E7-C1d | H1 | On answered novel items at τ_mid, grounding separates correct answers better than confidence | AUROC gap CI lower bound > 0 |
| E7-C2 | H2 | With every needed fact present (mask 0, τ 0.2, supported items), the modal answer still errs | error CI lower bound > 0 |
| E7-C3 | H3 | A precision gate (ScoreCalibrator on one third, EpistemicGate at confidence 0.9 on the second, test on the third; 200 random splits, τ_mid) keeps the mean unconditional violation share over α ∈ {0.1, 0.2, 0.3} at or below 0.10 | value ≤ 0.10 |
| E7-C4 | H4 | Across ≥ 3 models at τ_mid, member errors are positively correlated (ρ̄ > 0, n_eff below the number of models) | ρ̄ > 0 |

Runs smaller than this design (fewer worlds or samples) are smoke tests and are not claim
evaluations. The results come from real models but are limited to this task family; they test
whether the simulator's directions appear in real models, not general model behaviour.
