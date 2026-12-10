---
name: phase-stability-hull
description: >
  Deterministic thermodynamic convex-hull phase stability evaluator using
  pymatgen PhaseDiagram. Computes exact energy above the convex hull
  (e_above_hull in eV/atom), formation energy per atom, and equilibrium phase
  decomposition products against competing phases, assigning an explicit R&D
  synthesis triage tier (stable <= 0.025, metastable 0.025-0.10, unstable > 0.10
  eV/atom).
metadata:
  publisher: dekunsun
  plugin: materials-intelligence
  version: "0.4.1"
---

# Thermodynamic Convex-Hull Phase Stability

## Prerequisites

1. **`uv`**: Ensure `uv` is available (`uv --version`). Inline PEP 723 metadata resolves `pymatgen==2026.10.24` automatically.

## Core Rules

- **Never equate negative formation energy (`E_form < 0`) with thermodynamic stability**: A ternary or quaternary compound can have strongly negative `E_form` (`-2.5 eV/atom`) yet still lie `+0.35 eV/atom` above competing binary oxide/sulfide phases on the convex hull (`PhaseDiagram`) and decompose immediately during synthesis.
- **Always use `scripts/evaluate_hull.py` with `--output <path.json>`**: Never attempt mental linear-programming hull projections in prose.
- **Stated Reproduction Level**: Remember that `e_above_hull` computed from DFT/MLIP energies reflects `0 K` computational enthalpy, not finite-temperature entropic stabilization or experimental synthesis kinetics.

## Utility Script

```bash
uv run skills/phase-stability-hull/scripts/evaluate_hull.py \
  --composition <formula> \
  --energy-per-atom <eV_per_atom> \
  [--reference skills/phase-stability-hull/references/reference_phases_dft.json] \
  --output <hull_result.json>
```

Alternatively, pass `--total-energy <eV>` (for the exact formula unit in `--composition`) or `--candidate-json <file.json>` containing `composition`, `energy_per_atom` (or `total_energy`), and optional `competing_phases`.

## R&D Synthesis Triage Tiers

| Tier | `e_above_hull` Window | `rd_gate_action` | Scientific & R&D Interpretation |
| :--- | :--- | :--- | :--- |
| **`stable`** | `<= 0.025 eV/atom` | `ADVANCE` | On or within room-temperature thermal energy (`~k_B T`) of the convex hull. Approve for synthesis/characterization gate (subject to XRD/geometry pass). |
| **`metastable`** | `0.025 < e_hull <= 0.100 eV/atom` | `HOLD_FOR_CALIBRATION` | Accessible metastable polymorph window for many oxides/nitrides/sulfides (e.g., anatase `TiO2`), but requires precursor/kinetic pathway check or DFT functional uncertainty audit before full synthesis spend. |
| **`unstable`** | `> 0.100 eV/atom` | `REJECT_THERMODYNAMIC_HULL` | Strong thermodynamic driving force to phase-separate into `decomposition_products`. Stop synthesis spend (`STOP_LINE`). |

## Bundled Reference Hull Table

A curated multi-system DFT reference table covering key `materials-intelligence` domains (`Li-La-Zr-O`, `Li-Fe-P-O`, `Li-P-S`, `Ti-O`, `Si-O`, `B-As`, `Al-N`, `Si-C`, `Ba-Ti-O`, `Ca-Ti-O`, `Sr-Ti-O`, `Na-Mg-Cl`) is bundled at [`references/reference_phases_dft.json`](references/reference_phases_dft.json). You may also supply any custom JSON or CSV competing-phase table via `--reference`.

**Coverage limit:** if the table has no entry for one of the candidate's elements, the script returns `verdict: "ERROR"` with `rd_gate_action: "HOLD_FOR_CALIBRATION"` and no hull value. On the 11 compounds of the CSP trial (`results/skills_csp_trial_*`) this happened every time, so for chemical systems outside the list above a competing-phase table has to be supplied.
