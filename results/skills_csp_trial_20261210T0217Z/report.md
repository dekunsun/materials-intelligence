# Skills v0.4.1 on the same real CSP output: after the fixes

中文版：[report_zh.md](report_zh.md)

Run on 2026-12-10 (UTC) on a local CPU. 1,848 skill calls took 180 seconds with 8 workers. No paid compute, no model calls.

## What this is

The [first trial](../skills_csp_trial_20261210T0111Z/report.md) ran the four skills (v0.4.0) on 880 real crystal-structure-prediction candidates and found six defects. This run repeats it, unchanged, on v0.4.1, where those defects were worked on. The input, the labels and the script are the same.

**Read the "after" numbers as a regression check, not as validation.** The fixes were developed while looking at these 880 structures, and the new strongest-peak rule and its 50% threshold were chosen after seeing them. An independent test needs structures that played no part in the fixes; that test was run afterwards on 2,200 held-out structures: [`skills_csp_trial_20261210T0712Z`](../skills_csp_trial_20261210T0712Z/report.md).

## Before and after

| Measure | v0.4.0 | v0.4.1 |
|---|---|---|
| Validator FAIL, before relaxation | 7 of 440 | 3 of 440 |
| Validator FAIL among candidates matching the reference | 0 of 274 | 0 of 274 |
| `CHARGE_IMBALANCE` on the known compound Sr2MgIrO6 | 4 | 0 (4 warnings instead) |
| Clash reports that list a pair breaking the rule | 1 of 3 | 3 of 3 |
| Unrelaxed matching candidates with the reference space group reported | 0 of 137 | 84 of 137 (under `symmetry.loose`) |
| XRD, after relaxation: matching candidates called MATCH | 113 of 137 | 135 of 137 |
| XRD, after relaxation: non-matching candidates called MATCH | 5 of 303 | 3 of 303 |
| XRD, before relaxation: matching candidates called MATCH | 8 of 137 | 13 of 137 |
| XRD, before relaxation: non-matching candidates called MATCH | 2 of 303 | 4 of 303 |
| Chain: matching, valid top-ranked candidates stopped | 12 of 12 | 1 of 12 |
| Chain: non-matching top-ranked candidates stopped | 10 of 10 | 10 of 10 |

Candidate by candidate, no relaxed candidate that was correctly called MATCH before is rejected now. Among unrelaxed candidates one was lost and six were gained.

## What changed in the skills

1. **Gate.** A missing hull value now gives `HOLD_FOR_CALIBRATION` with the label `HULL_NOT_EVALUATED`, and `--hull-json` is optional. Without a hull value the gate never returns `ADVANCE`. A hull value that was computed and is above the ceiling still stops the candidate.
2. **XRD strongest-peak test.** It is now computed on the two broadened profiles: the highest point of each must have a maximum of at least 50% height in the other at the same position. The old value is still reported as `strongest_entry_delta_deg_old_rule`. The peak-recall and profile tests are unchanged.
3. **XRD before relaxation.** Documented only: SKILL.md now says to compare after relaxation and to read a mismatch on an unrelaxed structure as "not comparable yet".
4. **Charge check.** If bond valence and the common oxidation states both fail, the formula may still balance with an uncommon state of a d- or f-block metal while the leading anion keeps its standard charge. That gives PASS with the warning `UNCOMMON_OXIDATION_STATE`. Main-group metals keep their common states, so MgNa3Cl4, NaCl2 and CaO3 are still rejected.
5. **Clash report.** `geometry_check.clashing_pairs` lists the pairs that break the rule, worst first.
6. **Symmetry.** A second space group at `symprec 0.1` is reported under `symmetry.loose`. The strict value and its default are unchanged.

One more defect, found in the earlier code review and not by this trial, was fixed in the same function: the 1.00 Å floor no longer applies to pairs with hydrogen, so an O–H bond of 0.96 Å is not a clash.

The contract tests grew from 34 to 40 checks: one new check per code change above.

## What is still not solved

- **The chain still cannot approve anything from this run.** The bundled hull table covers none of the 11 compounds, so every candidate that passes the other checks ends in `HOLD_FOR_CALIBRATION`. That is the correct answer for missing data. The hull numbers themselves remain untested, and the bundled reference energies still have no stated source.
- **The XRD check is still not usable before relaxation**: 13 of 137. An option that scaled the cell to the target's volume was tried and removed. In an intermediate run that was not kept it recovered 10 of 137, because the unrelaxed cells differ in shape and not only in size.
- **Two relaxed candidates of Sr2TmNbO6 (mp-557387) are still rejected** although the structure matcher accepts them. Their patterns do differ (peak recall 0.38 to 0.50, profile similarity 0.45 to 0.47). The two rules disagree here, and this trial cannot say which is right. It is also the one matching top-ranked candidate the chain stops.
- **Three relaxed non-matching candidates are still called MATCH** (two of mp-557387, one of mp-6603).
- One generative model, one seed, 11 compounds of one formula family, default settings, project Python environment instead of `uv run`. All as in the first trial.

## Files

- `per_candidate.csv`, `chain_top_candidate.csv`, `summary.json`: same layout as the first trial, plus the new output fields.
- `config.json`: inputs, settings, script hashes, package versions, timestamps. It records that the skills had uncommitted changes when this ran; the script hashes identify the exact code.

Reproduce from the repository root (needs the public T180 reference structures under `data/raw/csp_ablation/T180_refs`):

```bash
.venv/bin/python evals/run_skills_csp_trial.py
```
