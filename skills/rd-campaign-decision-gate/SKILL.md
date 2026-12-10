---
name: rd-campaign-decision-gate
description: >
  Deterministic R&D resource-allocation and candidate synthesis decision gate
  wrapping materials-intelligence's pre-registered statistical rules across CSP
  structural extrapolation, chip-cooling thermal DFT-vs-experiment audits,
  solid-state battery series-grouped experiment campaigns, and single-crystal
  candidate triage. Outputs ADVANCE, HOLD_FOR_CALIBRATION, or STOP_LINE with
  full provenance.
metadata:
  publisher: dekunsun
  plugin: materials-intelligence
  version: "0.4.1"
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

## Decision Output Taxonomy

| Decision | Portfolio Board Equivalent | Meaning |
| :--- | :--- | :--- |
| **`ADVANCE`** | `Approve` / `Approve (limited scope)` | All physical sanity checks and pre-registered 95% confidence lower bounds clear domain baselines. |
| **`HOLD_FOR_CALIBRATION`** | `Candidate investment` / `Watch` / `Defer` | Promising signal (`partial` or `metastable`), thermodynamic stability not evaluated (`HULL_NOT_EVALUATED`), overlapping CI against domain heuristic, or uncalibrated DFT-to-experiment gap. Pivot budget to targeted calibration or small exploratory batch. |
| **`STOP_LINE`** | `Do not fund` / Candidate Rejection | Steric clash / charge violation (`REJECT_UNPHYSICAL`), `e_above_hull > 0.10 eV/atom` (`REJECT_THERMODYNAMIC_HULL`), wrong XRD polymorph (`POLYMORPH_MISMATCH`), or statistical failure to beat zero-cost baseline. |
