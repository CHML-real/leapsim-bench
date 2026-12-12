# leapsim-bench — working rules

- Scripts, README and commit messages are in English. Explanations to the maintainer (채문) are in Korean, short.
- `docs/dev/decisions.md` (Korean): record every run and design change (date — decision — reason).
- Hard rules:
  - Results are produced only from the pinned commits in requirements.txt; bump pins and re-run together.
  - Never edit result files by hand. Regenerate them with the scripts.
  - Pre-registered claims are not changed to make a run pass. Failures are reported as failures;
    post-hoc diagnostics are labelled as such.
  - Synthetic results are never called validated.
- Commits are authored by Chaemun Lee; Claude is added only as `Co-authored-by`.
