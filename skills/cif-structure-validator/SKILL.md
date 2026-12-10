---
name: cif-structure-validator
description: >
  Deterministic solid-state crystal structure sanity validator using pymatgen and
  spglib. Parses CIF, POSCAR, or JSON crystal structures and verifies spacegroup
  symmetry, minimum interatomic distances (steric clash check), cell
  volume-per-atom physical bounds, and bond-valence / oxidation-state charge
  neutrality. Use before DFT relaxation, MLIP scoring, or R&D synthesis triage.
metadata:
  publisher: dekunsun
  plugin: materials-intelligence
  version: "0.4.1"
---

# CIF & Crystal Structure Sanity Validator

## Prerequisites

1. **`uv`**: Ensure `uv` is installed and available (`uv --version`). Dependencies (`pymatgen==2026.10.24`, `spglib`) are declared inline via PEP 723 `# /// script` metadata and resolved automatically.

## Core Rules

- **Always use `scripts/validate_structure.py`**: Never inspect `.cif` or `POSCAR` coordinates visually in prose to guess bond distances, spacegroup numbers, or charge balance. Generative crystal models and LLM text templates frequently emit compositionally plausible formulas with severe periodic steric clashes (`< 1.0 Å`) or aliovalent charge imbalances.
- **Output to File (Required)**: Always pass `--output <path.json>` and read the resulting structured JSON file.

## Utility Script

```bash
uv run skills/cif-structure-validator/scripts/validate_structure.py \
  --input <structure.cif|POSCAR|structure.json> \
  --output <validation_result.json> \
  [--symprec 0.01] \
  [--symprec-loose 0.1] \
  [--clash-scale 0.70] \
  [--min-distance 1.00] \
  [--min-vol-per-atom 3.5] \
  [--max-vol-per-atom 80.0]
```

## Deterministic Physical Checks & Failure Flags

| Check | Physical Rule | Failure Flag |
| :--- | :--- | :--- |
| **Structure Parsing** | Valid periodic lattice (`det > 0`) and occupied sites via `pymatgen.core.Structure` | `PARSE_ERROR` |
| **Steric Clash (PBC)** | Every interatomic pair (including periodic self-images) must satisfy `d_ij >= 1.00 Å` **and** `d_ij >= 0.70 * (r_cov,i + r_cov,j)`. For pairs with hydrogen only the ratio applies (an O–H bond is about 0.96 Å). The pairs that break the rule are listed in `geometry_check.clashing_pairs`. | `STERIC_CLASH` |
| **Volume-per-Atom Bounds** | Condensed crystal volume per atom within `[3.5, 80.0] Å³/atom` | `VOLUME_COLLAPSED` or `VOLUME_EXPLODED` |
| **Charge Neutrality** | Bond-valence assignment (`BVAnalyzer`) or integer-formula common oxidation-state balance (`oxi_state_guesses`) for ionic/polar compounds. If both fail but the formula balances with an uncommon state of a d- or f-block metal (for example Ir⁶⁺ in `Sr2MgIrO6`), the verdict stays `PASS` and `warnings` contains `UNCOMMON_OXIDATION_STATE`. | `CHARGE_IMBALANCE` |

## Output JSON Contract

```json
{
  "skill": "cif-structure-validator",
  "version": "0.4.1",
  "verdict": "PASS",
  "rd_gate_action": "PROCEED_TO_HULL",
  "diagnostic_flags": [],
  "warnings": [],
  "structure_summary": {
    "reduced_formula": "LiFePO4",
    "chemical_system": "Fe-Li-O-P",
    "num_sites": 28,
    "volume_per_atom_ang3": 15.61
  },
  "symmetry": {
    "spacegroup_symbol": "Pnma",
    "spacegroup_number": 62,
    "crystal_system": "orthorhombic",
    "symprec": 0.01,
    "loose": {"spacegroup_symbol": "Pnma", "spacegroup_number": 62, "crystal_system": "orthorhombic", "symprec": 0.1}
  },
  "geometry_check": {
    "min_distance_angstrom": 1.541,
    "min_pair": ["O", "P"],
    "min_radius_ratio": 0.871,
    "clashing_pairs_count": 0,
    "clashing_pairs": []
  },
  "charge_check": {
    "charge_plausible": true,
    "method_used": "bond_valence_analyzer"
  }
}
```

## Workflow

1. Run `validate_structure.py` on every candidate crystal structure prior to hull stability or XRD checks.
2. If `verdict == "FAIL"`, immediately classify the candidate as `REJECT_UNPHYSICAL` (`STOP_LINE`) and cite `diagnostic_flags` and, for a clash, the entries of `geometry_check.clashing_pairs` (the shortest pair in `min_pair` is not always one of them).
3. If `verdict == "PASS"`, pass the validated composition and energy to `phase-stability-hull` and the structure to `xrd-pattern-check`.

## Limits Seen on Real Generated Structures

Measured on 880 crystal-structure-prediction candidates (`results/skills_csp_trial_*`):

- **A `PASS` means physically plausible, not correct.** Almost every wrong candidate also passes. Use this skill as a cheap filter before relaxation, not as evidence that a structure is right.
- **Read `symmetry.loose` for unrelaxed or generated structures.** At the strict tolerance (`symprec 0.01`) most of them are reported as `P1`, because the atoms sit slightly off their ideal positions.
