# Trial of the four v0.4 skills on real CSP output

中文版：[report_zh.md](report_zh.md)

> **Follow-up.** This report describes skills v0.4.0. The defects below were worked on in v0.4.1; the same trial on the fixed skills is in [`skills_csp_trial_20261210T0217Z`](../skills_csp_trial_20261210T0217Z/report.md). The command at the end of this page now runs the current skills, so it reproduces that later run, not this one.

Run on 2026-12-10 (UTC) on a local CPU. 1,848 skill calls took 188 seconds with 8 workers. No paid compute, no model calls.

## What this is, and what it replaces

The four skills under `skills/` were first evaluated on 20 hand-built crystals. In that benchmark the expected answers were computed by the skills themselves, and the two baselines were written by the same author to miss specific cases. Its 20/20 therefore shows that the pipeline agrees with itself. Its config and its results were written 21 seconds apart in one run, so "pre-registered" did not describe it. That run is kept as [`superseded_antigravity_v04_eval_circular_labels`](../superseded_antigravity_v04_eval_circular_labels/REPORT.md), and its "40% to 100%" result is withdrawn.

This trial asks a narrower question with outside labels: **what happens when the skills, at their default settings, are pointed at structures a generative model actually produced?**

- **Input:** the 880 candidates of [`csp_g0_score_20261122T174350Z`](../csp_g0_score_20261122T174350Z/report.md): 2 trained models × 11 target compounds × 20 candidates, before and after relaxation.
- **Labels:** the rule this project already used to score that run ([`src/csp/g0/score.py`](../../src/csp/g0/score.py)): pymatgen's StructureMatcher against the reference structure. 274 of the 880 candidates match their reference.
- **Calls:** every skill is called through its documented command line, one process per call.

This is exploratory. The questions and tables were chosen after a first look at the data. Nothing here was pre-registered.

## Results

### 1. `cif-structure-validator`

| | Before relaxation | After relaxation |
|---|---|---|
| Candidates | 440 | 440 |
| FAIL | 7 (3 steric clash, 4 charge imbalance) | 0 |
| FAIL among candidates that match the reference | 0 of 137 | 0 of 137 |

The validator never rejected a candidate that matches its reference. It also removed little: 7 of 880. A PASS says a structure is physically plausible, not that it is the right structure: 599 of the 606 non-matching candidates passed.

### 2. `xrd-pattern-check` against the reference structure

| | Before relaxation | After relaxation |
|---|---|---|
| Matching candidates called MATCH | 8 of 137 | 113 of 137 |
| Non-matching candidates called MATCH | 2 of 303 | 5 of 303 |

After relaxation the check agrees with the project's rule on 113 of 137 matching candidates. Before relaxation it rejects 129 of 137, and each rejection is a `STOP_LINE`. Those candidates have the right topology with cell volumes between 0.91 and 1.14 times the reference.

Counted per target (does any of the 20 candidates hit?), the relaxed numbers are 8 and 4 targets by the project's rule, 7 and 4 by the XRD check, with one target lost in each model and one gained in the second.

### 3. Full chain on the top-ranked relaxed candidate of each target

| | Count |
|---|---|
| Targets (11 compounds × 2 models) | 22 |
| `phase-stability-hull` returned ERROR | 22 |
| `rd-campaign-decision-gate` decision `STOP_LINE` | 22 |
| of which the candidate matches the reference and passed the validator | 12 |

The bundled reference table has no entries for at least one element of every target (Mn, Pr, Ir, Ru, Rh, Zn, Os, U, Ni, Er, Sb, Ce, Nb, Tm, Ag, Bi, H). The hull skill reports this clearly and suggests `HOLD_FOR_CALIBRATION`. The gate then turns the missing value into a rejection. So the chain could not approve any candidate from this run, including 12 that reproduce the known structure.

## Defects found

1. **The gate treats "no hull value" as "unstable".** Nine matching candidates were stopped with the label `REJECT_THERMODYNAMIC_HULL` and the rationale "Candidate lies None eV/atom above the convex hull". `--hull-json` is required, so the step cannot be skipped either.
2. **The XRD strongest-peak test is unstable.** Of the 24 matching relaxed candidates it rejected, 22 pass the peak-recall and profile tests and fail only the strongest-peak test. Twenty of them are one compound, LiPr2OsO6 (mp-12449): at least 13 of 14 major peaks agree within 0.15°, profile similarity is 0.96 to 0.99, and the reported strongest-peak difference is 0.70° to 0.76°. In the relaxed cell the reflections near 31.8° to 32.0° are listed as separate entries of about 97 each, so a different reflection at 32.5° becomes "the strongest".
3. **The XRD check is not usable before relaxation, and SKILL.md does not say so.**
4. **`CHARGE_IMBALANCE` fired on a known compound.** All four flags are Sr2MgIrO6 (mp-16307). The other 75 candidates of the same composition passed. When bond-valence assignment fails on a distorted geometry, the fallback list of common oxidation states cannot balance this formula.
5. **The clash report names the wrong pair.** The JSON gives only the shortest pair. In 2 of the 3 flagged structures that pair does not break the rule (distance ≥ 1.00 Å and ratio ≥ 0.70), and the pair that does is not listed.
6. **The default symmetry tolerance is too tight for generated structures.** At the validator's default (`symprec 0.01`), 365 of 440 unrelaxed candidates are reported as P1, and none of the 137 matching ones gets its reference space group. The project's rule (`symprec 0.1`) recovers 84 of 137.

## What this does not show

- The labels come from a structure matcher with loose tolerances. It is the rule this project and the source paper use, not diffraction truth. A disagreement in section 2 is a disagreement between two rules. Defect 2 does not depend on the labels: it follows from the skill's own numbers.
- One generative model, one seed, 11 compounds of one formula family. Default settings only.
- The hull skill's numbers were not tested at all, because no target was covered. The bundled reference energies still have no stated source.
- The skills were run with the project's Python environment. The `uv run` path that SKILL.md documents, including its first-time download, was not exercised. `--runner uv` does that.
- None of the defects was fixed at the time of this run.

## Files

- `per_candidate.csv`: one row per candidate, with both skills' verdicts and the label.
- `chain_top_candidate.csv`: the four-skill chain for the 22 top-ranked relaxed candidates.
- `summary.json`: every count quoted above.
- `config.json`: inputs, settings, script hashes, package versions, timestamps.

Reproduce from the repository root (needs the public T180 reference structures under `data/raw/csp_ablation/T180_refs`):

```bash
.venv/bin/python evals/run_skills_csp_trial.py
```
