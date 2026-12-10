# Skills v0.4.1 on held-out CSP output

中文版：[report_zh.md](report_zh.md)

Run on 2026-12-10 (UTC) on a local CPU, 8 workers. Two runs: this folder (1,320 candidates, 316 seconds) and [`skills_csp_trial_20261210T0708Z`](../skills_csp_trial_20261210T0708Z/) (880 candidates, 218 seconds). No paid compute, no model calls.

## Why this run exists

The six defects found in the [first trial](../skills_csp_trial_20261210T0111Z/report.md) were fixed while looking at 880 structures, and the [re-run after the fixes](../skills_csp_trial_20261210T0217Z/report.md) used those same structures. That could only show that the fixes worked where they were developed. This run uses structures that played no part in the fixes.

**What was fixed before the run.** The skills and the label rule are the committed v0.4.1 code (`0b57e41`; both `config.json` files record that they had no uncommitted changes). The summary tables are the ones the earlier runs used. The only change to the script was to let it read any run folder. Nothing in the skills was changed after these results were seen.

**What is held out, and what is not.**

- Held out: 2,200 candidate structures from five other trained models, two further seeds of one training arm ([`csp_perov_seeds_eval_20261123T1025Z`](../csp_perov_seeds_eval_20261123T1025Z/report.md)) and three random-removal arms ([`csp_r_eval_20261124T0335Z`](../csp_r_eval_20261124T0335Z/report.md)). No file is byte-identical to any of the 880 development structures.
- Not held out: the 11 target compounds, the generator family, the relaxation step and the label rule are the same. This run says nothing about other chemistries.

## Results

| Measure | Development structures | Held out: other seeds | Held out: removal arms | Held out, together |
|---|---|---|---|---|
| Candidates (matching the reference) | 880 (274) | 880 (103) | 1,320 (618) | 2,200 (721) |
| Validator FAIL | 3 | 7 | 0 | 7 |
| Validator FAIL among matching candidates | 0 | 0 | 0 | 0 |
| Clash reports that list a pair breaking the rule | 3 of 3 | 7 of 7 | none flagged | 7 of 7 |
| XRD after relaxation: matching called MATCH | 135 of 137 | 47 of 54 | 303 of 311 | 350 of 365 |
| XRD after relaxation: non-matching called MATCH | 3 of 303 | 9 of 386 | 3 of 349 | 12 of 735 |
| XRD after relaxation: matching rejected on the strongest-peak test alone | 0 | 0 | 0 | 0 |
| XRD before relaxation: matching called MATCH | 13 of 137 | 0 of 49 | 28 of 307 | 28 of 356 |
| XRD before relaxation: non-matching called MATCH | 4 of 303 | 1 of 391 | 28 of 353 | 29 of 744 |
| Unrelaxed matching candidates with the reference space group under `symmetry.loose` | 84 of 137 | 37 of 49 | 182 of 307 | 219 of 356 |
| Chain: hull skill returned ERROR | 22 of 22 | 22 of 22 | 33 of 33 | 55 of 55 |
| Chain: matching, valid top-ranked candidates stopped | 1 of 12 | 4 of 10 | 2 of 24 | 6 of 34 |
| Chain: non-matching top-ranked candidates stopped | 10 of 10 | 10 of 12 | 9 of 9 | 19 of 21 |

## What the held-out structures show

1. **The fixed defects did not come back.** No matching candidate was rejected on the strongest-peak test alone. All seven clash reports name a pair that breaks the rule. The known compound Sr2MgIrO6 got two warnings and no charge failure. With no hull value the gate held every candidate that passed the other checks; it rejected none for the missing value.
2. **After relaxation the XRD check agrees with the project's rule on 350 of 365 matching candidates and 723 of 735 non-matching ones.** That is below the development figure (135 of 137), as expected for numbers measured where the fixes were made. The other-seeds run is the weak one: 47 of 54.
3. **The 15 rejected matching candidates are of two kinds.** Eight have patterns that do differ from the reference (five of the hydride ZrTi(NiH3)2, three of Sr2TmNbO6; peak recall 0.17 to 0.50, profile similarity 0.36 to 0.47), so the structure matcher and the diffraction check disagree about them. Seven pass the strongest-peak and profile tests and fail only on peak recall (six of Sr2MgIrO6, one of La2ZnRhO6; recall 0.29 to 0.71 against a required 0.75, profile similarity 0.81 to 0.89).
4. **The 12 non-matching candidates called MATCH all have a different space group from the reference** (six of Sr2CeIrO6, four of Sr2TmNbO6, two of La2ZnRhO6). Two of them were top-ranked, which is why the chain held 2 non-matching candidates.
5. **Before relaxation the XRD check is close to uninformative.** It called 28 of 356 matching and 29 of 744 non-matching candidates MATCH. In the removal-arm run the two rates are 28 of 307 and 28 of 353.
6. **The validator stays a light filter.** It failed 7 of 2,200, all unrelaxed and none matching the reference.

## What this does not show

- Anything about compounds outside these 11, or about another generator.
- Anything about the hull skill's numbers: the bundled table covered none of the compounds in any run, so the chain approved no candidate, and the reference energies still have no stated source.
- That the thresholds are right. The 0.75 recall threshold and the 50% strongest-peak rule were not tuned on these structures, and they were not justified independently either.
- The labels are the project's structure-matching rule, not diffraction truth. Points 3 and 4 are disagreements between two rules.

One XRD call out of 2,772 in this folder's run ended with a segmentation fault and produced no verdict (`R2_s43`, `mp-556434`, a non-matching relaxed candidate). Run again on its own it finished and returned `POLYMORPH_MISMATCH`. It is counted as "not called MATCH" in the table. The cause was not found.

## Later change to the skills (v0.4.2)

After this run, the decision gate's wording was corrected: its description no longer calls all of its rules pre-registered, a CSP outcome recomputed from a raw candidate table is reported as `recomputed_outcome` instead of `pre_registered_outcome`, and the thermal text states the 9.5% threshold the code applies. Decisions were not changed. This changed the script hashes recorded in `config.json`, because every skill's version string moved to 0.4.2. Both held-out runs were repeated with v0.4.2 (not kept): every validator and XRD verdict, every chain decision and every count in `summary.json` was identical, except that the XRD call that crashed in this run completed and returned `POLYMORPH_MISMATCH`.

## Files

Both folders hold `per_candidate.csv`, `chain_top_candidate.csv`, `summary.json` and `config.json`. Reproduce from the repository root (needs the public T180 reference structures under `data/raw/csp_ablation/T180_refs`):

```bash
.venv/bin/python evals/run_skills_csp_trial.py --run-dir results/csp_perov_seeds_eval_20261123T1025Z
.venv/bin/python evals/run_skills_csp_trial.py --run-dir results/csp_r_eval_20261124T0335Z
```
