---
name: rd-campaign-decision-gate
description: >
  Deterministic R&D decision gate for materials-intelligence results. For CSP
  extrapolation runs it reads the outcome of the CSP module's pre-registered
  rules; for chip-cooling thermal audits, solid-state battery campaigns and
  single-crystal candidate triage it applies rules written for this skill. Outputs ADVANCE, HOLD_FOR_CALIBRATION, or STOP_LINE with
  full provenance.
metadata:
  publisher: dekunsun
  plugin: materials-intelligence
  version: "0.4.2"
---

# R&D Campaign & Candidate Synthesis Decision Gate

## Prerequisites

1. **`uv`**: Ensure `uv` is available (`uv --version`). Inline PEP 723 metadata resolves `numpy==2.5.5`, `scipy==1.18.1`, and `pandas==3.1.1` automatically.

## Core Rules

- **Headline benchmark scores never justify R&D spend alone**:
  - In **CSP & stability screening**, high overall F1 on near-prototype substitutions can mask prototype dependence or double-extrapolation drop-offs (`src/csp/far_stage2_decide.py`, `src/csp/init_pilot_decide.py`).
  - In **chip cooling (`thermal`)**, 62 models saturate on 103 binary compounds while the DFT 3-phonon reference underpredicts measured $\kappa$ by `10–27%` on `6/7` high-conductivity crystals (`src/thermal/analyze_thermal.py`).
  - In **solid-state electrolytes (`battery`)**, holding out entire doping series shrinks ML's advantage over a zero-cost `"test sulfides first"` (`family_rule`) heuristic to `~3–4` experiments with overlapping 95% intervals (`src/battery/analyze.py`).
- **Always invoke `scripts/evaluate_gate.py` with `--output <path.json>`** to convert raw metrics or upstream skill JSONs into an auditable **`ADVANCE` / `HOLD_FOR_CALIBRATION` / `STOP_LINE`** decision.

## Utility Script & Four Operating Modes

### 1. Single-Candidate Synthesis Triage (`--mode candidate_triage`)

Combines outputs of `cif-structure-validator`, `phase-stability-hull`, and (optional) `xrd-pattern-check`:

```bash
uv run skills/rd-campaign-decision-gate/scripts/evaluate_gate.py \
  --mode candidate_triage \
  --validator-json /tmp/val.json \
  [--hull-json /tmp/hull.json] \
  [--xrd-json /tmp/xrd.json] \
  --output /tmp/gate_candidate.json
```

If the hull skill returned `ERROR` (for example the reference table has no entries for one of the elements) or `--hull-json` is omitted, the decision is `HOLD_FOR_CALIBRATION` with label `HULL_NOT_EVALUATED`. A missing hull value never produces a rejection, and without a hull value the gate never returns `ADVANCE`.

### 2. CSP Extrapolation Campaign Gate (`--mode csp_extrapolation`)

Evaluates committed `results/csp_*` run directories or candidate tables (`e_hull`, `pred_e_hull`, `cell`, `framework`) using Somers' `D` (`2*AUC - 1`), retention ratio `r`, and 1,000-resample framework-cluster bootstrap (`seed=11`):

```bash
uv run skills/rd-campaign-decision-gate/scripts/evaluate_gate.py \
  --mode csp_extrapolation \
  --input results/csp_far_stage2_20261125T1725Z \
  --output /tmp/gate_csp.json
```

### 3. Chip-Cooling DFT-vs-Experiment Reality Gate (`--mode thermal_reality_check`)

Audits leaderboard saturation against Slack's tetrahedral-mass baseline and checks PBE 3-phonon underprediction against primary experimental measurements:

```bash
uv run skills/rd-campaign-decision-gate/scripts/evaluate_gate.py \
  --mode thermal_reality_check \
  --input results/thermal_20261121T174521Z \
  --output /tmp/gate_thermal.json
```

### 4. Solid-State Battery Grouped-Split Campaign Gate (`--mode battery_campaign`)

Tests whether an active-learning / screening policy statistically outperforms the zero-cost `"test sulfides first"` (`family_rule`) baseline under doping-series holdout:

```bash
uv run skills/rd-campaign-decision-gate/scripts/evaluate_gate.py \
  --mode battery_campaign \
  --input results/battery_grouped0.3_20261121T164150Z \
  --policy screen_rf \
  --output /tmp/gate_battery.json
```

## Where the Rules Come From

Only the CSP thresholds are pre-registered. The rest was written for this skill on 2026-12-08, after the module results were known. Treat those rules as a proposed reading of the results, not as rules the results were tested against.

| Mode | Rule applied | Source |
| :--- | :--- | :--- |
| `csp_extrapolation`, run folder | Reads the recorded outcome (`holds`, `partial`, `too_small`, `fails`) from the run's `decision.json`. | Pre-registered in the CSP module's decision scripts: `src/csp/far_decide.py` (stage 1), `far_stage2_decide.py` (stage 2: `r` bounds `0.8` / `0.5`, `D` bound `0.2`), `init_pilot_decide.py` and `r_decision.py` (random-removal control). |
| `csp_extrapolation`, candidate table | Recomputes `r` and `D` with the stage 2 thresholds, for one model and without the module's source-sensitivity step. | A simplified re-implementation, not the module's pre-registered outcome. The output reports it as `recomputed_outcome` (v0.4.2 on; `pre_registered_outcome` before) and says so in `outcome_source`. |
| Mapping of CSP outcomes | `holds` → `ADVANCE`; `partial`, `too_small` → `HOLD_FOR_CALIBRATION`; `fails` → `STOP_LINE`. Random-removal control: `template_specific`, `inconclusive` → `HOLD_FOR_CALIBRATION`; `stop_G0_failed` → `STOP_LINE`; any other outcome → `ADVANCE`. | Written for this skill. |
| `thermal_reality_check` | `STOP_LINE` if the question is leaderboard model scaling and at least 10 models score recall@10 = 1. Otherwise `HOLD_FOR_CALIBRATION` if at least half of the reference crystals are underpredicted by DFT by `9.5%` or more. Otherwise `ADVANCE`. | Written for this skill. The thermal module pre-registered no decision rule. |
| `battery_campaign` | `STOP_LINE` if the policy's mean experiments-to-5-hits is no better than `family_rule`'s, or its upper bound reaches random's lower bound. `ADVANCE` if its 95% interval lies entirely below `family_rule`'s and at most 10% of its runs are censored. Otherwise `HOLD_FOR_CALIBRATION`. | Written for this skill. The battery module fixed only the conductivity threshold (`1e-3 S/cm`) before running. |
| `candidate_triage` | Validator `PASS`, no XRD mismatch, hull tier at `0.025` / `0.100 eV/atom`. | Written for the skills. |

## Decision Output Taxonomy

The board column is an approximate correspondence. No test checks the gate against `data/board/decisions.csv`, and two board entries ("Done: prototype dependence held", "Hypothesis") fit none of the three decisions.

| Decision | Closest Portfolio Board Labels | Meaning |
| :--- | :--- | :--- |
| **`ADVANCE`** | `Approve` / `Approve (limited scope)` | All physical sanity checks pass and the mode's rule for advancing is met (table above). |
| **`HOLD_FOR_CALIBRATION`** | `Candidate investment` / `Watch` / `Defer` | Promising signal (`partial` or `metastable`), thermodynamic stability not evaluated (`HULL_NOT_EVALUATED`), overlapping CI against domain heuristic, or uncalibrated DFT-to-experiment gap. Pivot budget to targeted calibration or small exploratory batch. |
| **`STOP_LINE`** | `Do not fund` / Candidate Rejection | Steric clash / charge violation (`REJECT_UNPHYSICAL`), `e_above_hull > 0.10 eV/atom` (`REJECT_THERMODYNAMIC_HULL`), wrong XRD polymorph (`POLYMORPH_MISMATCH`), or statistical failure to beat zero-cost baseline. |
