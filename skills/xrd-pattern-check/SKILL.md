---
name: xrd-pattern-check
description: >
  Deterministic Cu-Kalpha (1.5406 A) powder X-ray diffraction (XRD) forward
  simulator and polymorph verification tool using pymatgen XRDCalculator.
  Extracts exact Bragg 2theta reflection angles, d-spacings, Miller indices
  (hkl), and relative intensities, and verifies candidate polymorphs against
  target diffraction peaks or reference structures via peak-tolerance recall and
  broadened profile cosine similarity.
metadata:
  publisher: dekunsun
  plugin: materials-intelligence
  version: "0.4.0"
---

# Powder XRD Forward Simulation & Polymorph Verification

## Prerequisites

1. **`uv`**: Ensure `uv` is available (`uv --version`). Inline PEP 723 metadata resolves `pymatgen==2026.10.24` automatically.

## Core Rules

- **Never recall Bragg `2theta` angles from LLM memory**: Polymorphs with identical chemical formulas (such as rutile vs. anatase `TiO2`, or cubic `Ia-3d` high-conductivity vs. tetragonal `I4_1/acd` low-conductivity `Li7La3Zr2O12`) differ cleanly in their Cu-Kα diffraction reflections, whereas language models routinely hallucinate or conflate polymorph peak positions by `0.5°–4.0°`.
- **Always use `scripts/simulate_xrd.py` with `--output <path.json>`**.

## Utility Script

### 1. Forward Simulation (Extract Exact Cu-Kα Reflections)

```bash
uv run skills/xrd-pattern-check/scripts/simulate_xrd.py \
  --input <candidate.cif|POSCAR|structure.json> \
  --wavelength 1.5406 \
  --top-k 10 \
  --output <xrd_result.json>
```

### 2. Polymorph Verification Against Target Peaks or Reference Structure

```bash
uv run skills/xrd-pattern-check/scripts/simulate_xrd.py \
  --input <candidate.cif> \
  --target-peaks <target_peaks.json> \
  --tolerance-deg 0.15 \
  --output <xrd_match.json>
```

You can also pass `--target-structure <reference_polymorph.cif>` to compare two crystal structures directly in diffraction space.

## Polymorph Match Criteria (`--tolerance-deg 0.15`)

When a target diffraction fingerprint is supplied, `simulate_xrd.py` computes:
1. **`primary_peak_delta_deg`**: Absolute `2theta` error on the `100%`-intensity primary reflection (`<= 0.15°` required).
2. **`peak_match_recall`**: Share of major target reflections (`I >= 15%`) matched within `±0.15°` by a simulated reflection (`I >= 5%`; `>= 0.75` required).
3. **`profile_cosine_similarity`**: Continuous Gaussian-broadened (`σ = 0.12°`) powder pattern cosine similarity across `[5°, 90°]` (`>= 0.75` required).

If all three criteria hold, `verdict` is `MATCH` (`rd_gate_action: "CONFIRM_POLYMORPH"`); otherwise `POLYMORPH_MISMATCH` (`STOP_LINE`).
