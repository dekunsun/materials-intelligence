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
  version: "0.4.0"
---

# CIF & Crystal Structure Sanity Validator

## Prerequisites

1. **`uv`**: Ensure `uv` is installed and available (`uv --version` or `/opt/pipx/bin/uv --version`). Dependencies (`pymatgen==2026.10.24`, `spglib`) are declared inline via PEP 723 `# /// script` metadata and resolved automatically.

## Core Rules

- **Always use `scripts/validate_structure.py`**: Never inspect `.cif` or `POSCAR` coordinates visually in prose to guess bond distances, spacegroup numbers, or charge balance. Generative crystal models and LLM text templates frequently emit compositionally plausible formulas with severe periodic steric clashes (`< 1.0 Å`) or aliovalent charge imbalances.
- **Output to File (Required)**: Always pass `--output <path.json>` and read the resulting structured JSON file.

## Utility Script

```bash
uv run skills/cif-structure-validator/scripts/validate_structure.py \
  --input <structure.cif|POSCAR|structure.json> \
  --output <validation_result.json> \
  [--symprec 0.01] \
  [--clash-scale 0.70] \
  [--min-distance 1.00] \
  [--min-vol-per-atom 3.5] \
  [--max-vol-per-atom 80.0]
```

## Deterministic Physical Checks & Failure Flags

| Check | Physical Rule | Failure Flag |
| :--- | :--- | :--- |
| **Structure Parsing** | Valid periodic lattice (`det > 0`) and occupied sites via `pymatgen.core.Structure` | `PARSE_ERROR` |
| **Steric Clash (PBC)** | Every interatomic pair (including periodic self-images) must satisfy `d_ij >= 1.00 Å` **and** `d_ij >= 0.70 * (r_cov,i + r_cov,j)` | `STERIC_CLASH` |
| **Volume-per-Atom Bounds** | Condensed crystal volume per atom within `[3.5, 80.0] Å³/atom` | `VOLUME_COLLAPSED` or `VOLUME_EXPLODED` |
| **Charge Neutrality** | Bond-valence assignment (`BVAnalyzer`) or integer-formula common oxidation-state balance (`oxi_state_guesses`) for ionic/polar compounds | `CHARGE_IMBALANCE` |

## Output JSON Contract

```json
{
  "skill": "cif-structure-validator",
  "version": "0.4.0",
  "verdict": "PASS",
  "rd_gate_action": "PROCEED_TO_HULL",
  "diagnostic_flags": [],
  "structure_summary": {
    "reduced_formula": "LiFePO4",
    "chemical_system": "Fe-Li-O-P",
    "num_sites": 28,
    "volume_per_atom_ang3": 15.61
  },
  "symmetry": {
    "spacegroup_symbol": "Pnma",
    "spacegroup_number": 62,
    "crystal_system": "orthorhombic"
  },
  "geometry_check": {
    "min_distance_angstrom": 1.541,
    "min_pair": ["O", "P"],
    "min_radius_ratio": 0.871,
    "clashing_pairs_count": 0
  },
  "charge_check": {
    "charge_plausible": true,
    "method_used": "bond_valence_analyzer"
  }
}
```

## Workflow

1. Run `validate_structure.py` on every candidate crystal structure prior to hull stability or XRD checks.
2. If `verdict == "FAIL"`, immediately classify the candidate as `REJECT_UNPHYSICAL` (`STOP_LINE`) and cite `diagnostic_flags` + `min_distance_angstrom`.
3. If `verdict == "PASS"`, pass the validated composition and energy to `phase-stability-hull` and the structure to `xrd-pattern-check`.
