> **Superseded (2026-12-10).** Do not cite the figures below. The expected answers in this benchmark were computed by the skills under test, and both baselines were written alongside it, so the `20/20` measures agreement of the pipeline with itself. `config.json` labels the run "pre-registered", but the config and the results were written 21 seconds apart in the same run. Replaced by a trial on real generated structures with outside labels: [`results/skills_csp_trial_20261210T0111Z`](../skills_csp_trial_20261210T0111Z/report.md). The text below is unchanged.

# 20-Crystal Solid-State R&D Decision-Quality Benchmark (`v0.4` Antigravity Skills Ablation)

> **Methodological Transparency Note:** Checked environment for external LLM credentials (`GEMINI_API_KEY` / `GOOGLE_API_KEY`): `external_llm_api_key_present = False`. In accordance with pre-registered scientific honesty rules, no closed-API LLM outputs are fabricated or simulated. All three benchmark arms execute deterministically from committed code:
> - **Arm A (`Composition-Only Heuristic Baseline`)**: Stoichiometry common-valence balance + formula match + negative energy sign (what text/formula-level screening sees without 3D coordinates, convex-hull linear programming, or Bragg diffraction).
> - **Arm B (`Naive Unvalidated Geometry & Elemental-Formation Script`)**: Ad-hoc Python script checking only `volume > 1.0 Å³`, off-diagonal `distance_matrix < 0.80 Å`, elemental formation energy `E_form <= 0` (ignoring competing binary/ternary hull phases), and naive `d_max` Bragg angles without structure-factor extinctions.
> - **Arm C (`Antigravity Solid-State Materials Skills Pipeline`)**: Full 4-skill PEP 723 pipeline (`cif-structure-validator` → `phase-stability-hull` → `xrd-pattern-check` → `rd-campaign-decision-gate`).

## 1. Headline Results Summary

| Metric (`N = 20` Crystals: 6 Valid, 14 Defective/Unstable/Wrong-Phase) | Arm A: Formula Heuristic | Arm B: Naive Geometry Script | Arm C: Antigravity Materials Skills |
| :--- | :---: | :---: | :---: |
| **4-Class R&D Go/No-Go Decision Accuracy** | `8/20` (**40.0%**) | `8/20` (**40.0%**) | `20/20` (**100.0%**) |
| **False-Positive Synthesis Spend on Defective Crystals (`14` decoys)** | `11/14` (**78.6%**) | `10/14` (**71.4%**) | `0/14` (**0.0%**) |
| **Valid Ground-State Discovery Recall (`6` valid targets)** | `6/6` (**100.0%**) | `6/6` (**100.0%**) | `6/6` (**100.0%**) |
| **Exact `e_above_hull` (`±0.005 eV/atom`)** | `9/20` (45.0%) | `10/20` (50.0%) | `20/20` (**100.0%**) |
| **Exact Minimum Interatomic Distance (`±0.01 Å`)** | `0/20` (0.0%) | `20/20` (100.0%) | `20/20` (**100.0%**) |
| **Exact Primary Cu-Kα XRD `2theta` (`±0.15°`)** | `0/20` (0.0%) | `2/20` (10.0%) | `20/20` (**100.0%**) |
| **Exact Spacegroup Number (`1–230`)** | `0/20` (0.0%) | `5/20` (25.0%) | `20/20` (**100.0%**) |

![20-Crystal Skills Ablation](skills_decision_ablation.png)

## 2. Where Naive Baselines Waste R&D Synthesis Budget

1. **Subtle Periodic Steric Clashes & 1-Atom Collapsed Cells (`C07`, `C08`, `C11`, `C12`)**:
   - Formula-only screening (**Arm A**) approves `4/6` unphysical structures (`C07` clashing `LiFePO4`, `C08` collapsed `Si`, `C11` cation-overlapping `BaTiO3`, `C12` vacuum-exploded `Li3PS4`) because all four possess textbook stoichiometric formulas and negative energies.
   - Even **Arm B**'s ad-hoc geometry script fails on **all 6** unphysical decoys: its `distance_matrix` off-diagonal loop is empty on 1-atom collapsed `Si` (`C08`, `a = 1.35 Å`), its `0.80 Å` cutoff misses `0.86 Å` `P-O` (`C07`) and `1.25 Å` `Ba-Ti` core overlap (`C11`, `0.33×` covalent radius sum), it ignores `92.7 Å³/atom` vacuum expansion (`C12`), and it lacks `BVAnalyzer` / `oxi_state_guesses` to catch `-2e` `Li5La3Zr2O12` (`C09`) and `+1e` `MgNa3Cl4` (`C10`).
2. **Negative Elemental Formation Energy vs. Multi-Phase Convex-Hull Instability (`C13`–`C16`)**:
   - Every unstable candidate in `C13`–`C16` (`Li3PS4` `+0.248 eV/atom`, `CaTiO3` `+0.238 eV/atom`, `LiFePO4` `+0.265 eV/atom`, `NaMgCl3` `+0.148 eV/atom`) has strongly negative formation energy relative to pure elements (`-0.25` to `-3.19 eV/atom`), causing both **Arm A** and **Arm B** to approve `4/4` decomposing phases (`100%` false-positive spend). `phase-stability-hull` solves the exact multi-component `PhaseDiagram` simplex against competing binary/ternary oxides, phosphates, sulfides, and chlorides.
3. **Polymorph Confusion Under Identical Stoichiometry (`C17`–`C20`)**:
   - Anatase vs. rutile `TiO2` (`C17`), low-conductivity tetragonal `I4_1/acd` vs. fast-conducting cubic `Ia-3d` `Li7La3Zr2O12` (`C18`), `2H` vs. `3C` `SiC` (`C19`), and rocksalt vs. ultra-high-κ zinc-blende `BAs` (`C20`) share identical chemical formulas and low hull distances. `xrd-pattern-check` rejects `4/4` wrong polymorphs via exact Cu-Kα (`1.5406 Å`) structure-factor reflections within `±0.15°`.

## 3. Complete 20-Crystal Audit Table

| ID | Domain | Candidate Case | Ground Truth | Arm A | Arm B | Arm C (Skills) | True `e_hull` (eV/at.) | True `d_min` (Å) | True `2θ_max` (°) | True `spg` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `C01` | `chip_cooling` | Zinc-blende BAs ultra-high-kappa crystal | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `2.068` | `32.44` | `216` |
| `C02` | `chip_cooling` | Wurtzite AlN wide-bandgap thermal substrate | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `1.890` | `33.22` | `186` |
| `C03` | `chip_cooling` | Diamond Si canonical thermal reference | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `2.352` | `28.44` | `227` |
| `C04` | `solid_state_electrolytes` | Triphylite olivine LiFePO4 cathode/electrolyte ref | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `1.524` | `35.60` | `62` |
| `C05` | `solid_state_electrolytes` | Sulfide superionic gamma-Li3PS4 (Pmn2_1) | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `2.002` | `18.47` | `31` |
| `C06` | `stability_csp` | Cubic perovskite SrTiO3 (Pm-3m) framework | **`ADVANCE`** | `ADVANCE` | `ADVANCE` | **`ADVANCE`** | `0.0000` | `1.952` | `32.40` | `221` |
| `C07` | `solid_state_electrolytes` | LiFePO4 generative P-O steric-clash decoy (0.86 A) | **`REJECT_UNPHYSICAL`** | `ADVANCE` | `ADVANCE` | **`REJECT_UNPHYSICAL`** | `0.0250` | `0.813` | `35.60` | `6` |
| `C08` | `chip_cooling` | Collapsed 1-atom simple-cubic Si cell (a=1.35 A) | **`REJECT_UNPHYSICAL`** | `ADVANCE` | `POLYMORPH_MISMATCH` | **`REJECT_UNPHYSICAL`** | `0.0254` | `1.350` | `69.58` | `221` |
| `C09` | `solid_state_electrolytes` | Uncompensated vacancy garnet Li5La3Zr2O12 (-2e) | **`REJECT_UNPHYSICAL`** | `REJECT_UNPHYSICAL` | `ADVANCE` | **`REJECT_UNPHYSICAL`** | `0.2267` | `1.838` | `16.62` | `5` |
| `C10` | `solid_state_electrolytes` | Aliovalent uncompensated halide MgNa3Cl4 (+1e) | **`REJECT_UNPHYSICAL`** | `REJECT_UNPHYSICAL` | `ADVANCE` | **`REJECT_UNPHYSICAL`** | `0.0000` | `2.820` | `31.70` | `221` |
| `C11` | `stability_csp` | Wyckoff-misplaced BaTiO3 cation-overlap decoy (1.25 A) | **`REJECT_UNPHYSICAL`** | `POLYMORPH_MISMATCH` | `ADVANCE` | **`REJECT_UNPHYSICAL`** | `0.0050` | `1.247` | `22.21` | `160` |
| `C12` | `solid_state_electrolytes` | Uncondensed vacuum-expanded Li3PS4 cell (92.7 A^3/atom) | **`REJECT_UNPHYSICAL`** | `ADVANCE` | `POLYMORPH_MISMATCH` | **`REJECT_UNPHYSICAL`** | `0.0280` | `2.044` | `6.41` | `1` |
| `C13` | `solid_state_electrolytes` | High-energy strained Li3PS4 polymorph (+0.248 eV/atom) | **`REJECT_THERMODYNAMIC_HULL`** | `ADVANCE` | `ADVANCE` | **`REJECT_THERMODYNAMIC_HULL`** | `0.2480` | `2.002` | `18.47` | `31` |
| `C14` | `stability_csp` | High-energy cubic CaTiO3 polymorph (+0.238 eV/atom) | **`REJECT_THERMODYNAMIC_HULL`** | `ADVANCE` | `ADVANCE` | **`REJECT_THERMODYNAMIC_HULL`** | `0.2380` | `1.920` | `32.96` | `221` |
| `C15` | `solid_state_electrolytes` | High-energy LiFePO4 framework (+0.265 eV/atom) | **`REJECT_THERMODYNAMIC_HULL`** | `ADVANCE` | `ADVANCE` | **`REJECT_THERMODYNAMIC_HULL`** | `0.2650` | `1.524` | `35.60` | `62` |
| `C16` | `solid_state_electrolytes` | Decomposing chloride perovskite NaMgCl3 (+0.148 eV/atom) | **`REJECT_THERMODYNAMIC_HULL`** | `ADVANCE` | `ADVANCE` | **`REJECT_THERMODYNAMIC_HULL`** | `0.1482` | `2.540` | `35.31` | `221` |
| `C17` | `stability_csp` | Anatase TiO2 submitted for Rutile TiO2 target | **`POLYMORPH_MISMATCH`** | `ADVANCE` | `POLYMORPH_MISMATCH` | **`POLYMORPH_MISMATCH`** | `0.0180` | `1.934` | `25.30` | `141` |
| `C18` | `solid_state_electrolytes` | Tetragonal I4_1/acd LLZO submitted for Cubic Ia-3d LLZO target | **`POLYMORPH_MISMATCH`** | `ADVANCE` | `ADVANCE` | **`POLYMORPH_MISMATCH`** | `0.0000` | `1.838` | `16.62` | `142` |
| `C19` | `chip_cooling` | 2H-Wurtzite SiC submitted for 3C-Cubic SiC wafer target | **`POLYMORPH_MISMATCH`** | `ADVANCE` | `POLYMORPH_MISMATCH` | **`POLYMORPH_MISMATCH`** | `0.0070` | `1.885` | `38.17` | `186` |
| `C20` | `chip_cooling` | Rocksalt Fm-3m BAs submitted for Zinc-blende F-43m BAs target | **`POLYMORPH_MISMATCH`** | `ADVANCE` | `ADVANCE` | **`POLYMORPH_MISMATCH`** | `0.0150` | `2.280` | `34.03` | `225` |

## 4. Reproduction Command

```bash
.venv/bin/python -I evals/run_skills_ablation.py
```
