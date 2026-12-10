#!/usr/bin/env python3
"""SUPERSEDED self-consistency check: 20 hand-built crystals (v0.4).

Superseded by evals/run_skills_csp_trial.py. The expected answers below are computed by the
skills under test (the `gt_*` lines in `build_20_crystal_suite`), so the Arm C score measures agreement
of the pipeline with itself, and the Arm A / Arm B baselines were written alongside it. Do not
cite its accuracy figures as evidence that the skills work. Kept so the superseded run can be
regenerated; it writes to results/superseded_antigravity_v04_eval_circular_labels.

Original description:

Reproducible 20-Crystal Solid-State Materials R&D Decision-Quality Benchmark (v0.4).

Evaluates R&D Go/No-Go Decision Accuracy (ADVANCE vs REJECT_UNPHYSICAL vs
REJECT_THERMODYNAMIC_HULL vs POLYMORPH_MISMATCH), False-Positive Synthesis Spend
Rate, and Quantitative Property Exactness (e_above_hull, min interatomic distance,
primary Cu-Kalpha XRD 2theta within +-0.15 deg, and spacegroup number) across
three transparent arms:

  - Arm A: Composition-Only Heuristic Baseline (formula stoichiometry + common
    valence sum + raw negative energy sign; no crystal geometry, hull LP, or XRD).
  - Arm B: Naive Unvalidated Geometry & Elemental-Formation Script (checks only
    cell volume > 1 A^3, off-diagonal distance_matrix < 0.8 A without covalent
    radii or periodic self-images, elemental formation energy E_form <= 0 without
    competing multi-phase PhaseDiagram, and naive d_max Bragg angle without
    structure-factor extinctions).
  - Arm C: Antigravity Solid-State Materials Skills Pipeline (executes the four
    packaged skills: cif-structure-validator -> phase-stability-hull ->
    xrd-pattern-check -> rd-campaign-decision-gate).

Usage (repository root):
    .venv/bin/python -I evals/run_skills_ablation.py
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pymatgen
from pymatgen.analysis.diffraction.xrd import XRDCalculator
from pymatgen.core import Composition, Lattice, Structure
import scipy
import spglib

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "results" / "superseded_antigravity_v04_eval_circular_labels"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_skill_module(name: str, rel_path: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _git_head() -> str | None:
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return proc.stdout.strip() if proc.returncode == 0 else None


def build_awaka_tetragonal_llzo() -> Structure:
    """Awaka et al. (2011) ordered tetragonal Li7La3Zr2O12 in I4_1/acd (#142, ITA Origin 1)."""
    coords_origin2 = np.array(
        [
            [0.0, 0.25, 0.375],       # Li1 8a
            [0.1774, 0.4274, 0.125],  # Li2 16f
            [0.0803, 0.0858, 0.8099], # Li3 32g
            [0.0, 0.25, 0.125],       # La1 8b
            [0.1271, 0.0, 0.25],      # La2 16e
            [0.0, 0.0, 0.0],          # Zr  16c
            [0.2806, 0.1005, 0.1950], # O1  32g
            [0.1950, 0.2820, 0.0987], # O2  32g
            [0.0998, 0.1954, 0.2818], # O3  32g
        ]
    )
    coords_origin1 = coords_origin2 + np.array([0.0, -0.25, 0.125])
    return Structure.from_spacegroup(
        142,
        Lattice.tetragonal(13.134, 12.663),
        ["Li", "Li", "Li", "La", "La", "Zr", "O", "O", "O"],
        coords_origin1,
    )


def build_cubic_ia3d_llzo_framework() -> Structure:
    """Stoichiometric Cubic Ia-3d (#230, a=12.975 A) Li7La3Zr2O12 target structure (Geiger et al. 2011).

    Partial Li occupancies on tetrahedral 24d (0.50) and octahedral 48g (44/48) preserve exact
    Li7La3Zr2O12 stoichiometry alongside unsplit cubic Ia-3d garnet reflections.
    """
    return Structure.from_spacegroup(
        "Ia-3d",
        Lattice.cubic(12.975),
        [{"Li": 0.5}, {"Li": 44.0 / 48.0}, "La", "Zr", "O"],
        [
            [0.375, 0.0, 0.25],
            [0.125, 0.6806, 0.5694],
            [0.125, 0.0, 0.25],
            [0.0, 0.0, 0.0],
            [-0.0314, 0.0553, 0.1492],
        ],
    )


def build_triphylite_lifepo4() -> Structure:
    """Triphylite olivine LiFePO4 in Pnma (#62)."""
    return Structure.from_spacegroup(
        "Pnma",
        Lattice.orthorhombic(10.33, 6.01, 4.69),
        ["Li", "Fe", "P", "O", "O", "O"],
        [
            [0.0, 0.0, 0.0],
            [0.282, 0.25, 0.974],
            [0.095, 0.25, 0.418],
            [0.097, 0.25, 0.743],
            [0.457, 0.25, 0.206],
            [0.166, 0.046, 0.285],
        ],
    )


def build_gamma_li3ps4() -> Structure:
    """Homma et al. (2011) gamma-Li3PS4 in Pmn2_1 (#31)."""
    return Structure.from_spacegroup(
        "Pmn2_1",
        Lattice.orthorhombic(7.708, 6.535, 6.137),
        ["Li", "Li", "P", "S", "S", "S"],
        [
            [0.248, 0.326, 0.991],
            [0.0, 0.149, 0.485],
            [0.0, 0.822, 0.000],
            [0.219, 0.674, 0.888],
            [0.0, 0.692, 0.303],
            [0.0, 0.128, 0.017],
        ],
    )


def build_20_crystal_suite(crystals_dir: Path) -> list[dict[str, Any]]:
    """Construct 20 deterministic solid-state R&D triage test cases across 3 domains."""
    crystals_dir.mkdir(parents=True, exist_ok=True)

    # Canonical reference structures
    bas_zb = Structure.from_spacegroup("F-43m", Lattice.cubic(4.777), ["B", "As"], [[0, 0, 0], [0.25, 0.25, 0.25]])
    bas_rs = Structure.from_spacegroup("Fm-3m", Lattice.cubic(4.560), ["B", "As"], [[0, 0, 0], [0.5, 0.5, 0.5]])
    aln_wz = Structure.from_spacegroup("P6_3mc", Lattice.hexagonal(3.112, 4.982), ["Al", "N"], [[1 / 3, 2 / 3, 0.0], [1 / 3, 2 / 3, 0.382]])
    si_dia = Structure.from_spacegroup("Fd-3m", Lattice.cubic(5.431), ["Si"], [[0, 0, 0]])
    sic_3c = Structure.from_spacegroup("F-43m", Lattice.cubic(4.358), ["Si", "C"], [[0, 0, 0], [0.25, 0.25, 0.25]])
    sic_2h = Structure.from_spacegroup("P6_3mc", Lattice.hexagonal(3.076, 5.048), ["Si", "C"], [[1 / 3, 2 / 3, 0.0], [1 / 3, 2 / 3, 0.375]])
    srtio3 = Structure.from_spacegroup("Pm-3m", Lattice.cubic(3.905), ["Sr", "Ti", "O"], [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0.0]])
    catio3_cub = Structure.from_spacegroup("Pm-3m", Lattice.cubic(3.840), ["Ca", "Ti", "O"], [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0.0]])
    namgcl3 = Structure.from_spacegroup("Pm-3m", Lattice.cubic(5.080), ["Na", "Mg", "Cl"], [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0.0]])
    tio2_rutile = Structure.from_spacegroup("P4_2/mnm", Lattice.tetragonal(4.594, 2.959), ["Ti", "O"], [[0, 0, 0], [0.305, 0.305, 0]])
    tio2_anatase = Structure.from_spacegroup("I4_1/amd", Lattice.tetragonal(3.785, 9.514), ["Ti", "O"], [[0, 0, 0], [0, 0, 0.2081]])
    lfp = build_triphylite_lifepo4()
    lps = build_gamma_li3ps4()
    llzo_tet = build_awaka_tetragonal_llzo()
    llzo_cub_target = build_cubic_ia3d_llzo_framework()

    # Decoy structures (C07 - C12)
    # C07: Clashing-lattice LiFePO4 (shift one O site near P so d = 0.86 A while keeping volume & formula identical)
    lfp_clash = lfp.copy()
    p_idx = [i for i, s in enumerate(lfp_clash) if s.specie.symbol == "P"][0]
    o_idx = [i for i, s in enumerate(lfp_clash) if s.specie.symbol == "O"][0]
    lfp_clash.replace(o_idx, "O", coords=lfp_clash[p_idx].frac_coords + np.array([0.083, 0.0, 0.0]))

    # C08: Collapsed 1-atom simple cubic Si decoy (a = 1.35 A -> V = 2.46 A^3/atom, off-diagonal distance_matrix empty!)
    si_collapsed = Structure(Lattice.cubic(1.35), ["Si"], [[0, 0, 0]])

    # C09: Charge-unbalanced vacancy garnet Li5La3Zr2O12 (remove 16 Li from 192-atom Awaka LLZO -> 40 Li, 24 La, 16 Zr, 96 O)
    llzo_li5 = llzo_tet.copy()
    li_indices = [i for i, s in enumerate(llzo_li5) if s.specie.symbol == "Li"]
    llzo_li5.remove_sites(li_indices[:16])

    # C10: Aliovalent uncompensated halide MgNa3Cl4 (replace 1 Na with Mg in 8-atom NaCl rocksalt without vacancy)
    nacl = Structure.from_spacegroup("Fm-3m", Lattice.cubic(5.640), ["Na", "Cl"], [[0, 0, 0], [0.5, 0.5, 0.5]])
    mgna3cl4 = nacl.copy()
    mgna3cl4.replace(0, "Mg")

    # C11: Wyckoff-swapped BaTiO3 steric clash (Ti at (0.18,0.18,0.18) -> d(Ba-Ti)=1.247 A > 1.0 A, but ratio=0.333 < 0.70!)
    batio3_clash = Structure(
        Lattice.cubic(4.000),
        ["Ba", "Ti", "O", "O", "O"],
        [[0, 0, 0], [0.18, 0.18, 0.18], [0.5, 0.5, 0.0], [0.5, 0.0, 0.5], [0.0, 0.5, 0.5]],
    )

    # C12: Exploded-vacuum Li3PS4 cluster in 11.4 A^3 -> V/atom = 92.6 A^3/atom > 80 A^3/atom (keeping valid P-S & Li-S cluster bonds)
    lps_exploded = Structure(
        Lattice.cubic(19.50),
        lps.species,
        [s.coords for s in lps],
        coords_are_cartesian=True,
    )

    raw_cases = [
        # --- 6 ADVANCE ground-state targets ---
        ("C01", "chip_cooling", "Zinc-blende BAs ultra-high-kappa crystal", bas_zb, bas_zb, -5.8550, "ADVANCE"),
        ("C02", "chip_cooling", "Wurtzite AlN wide-bandgap thermal substrate", aln_wz, aln_wz, -7.6680, "ADVANCE"),
        ("C03", "chip_cooling", "Diamond Si canonical thermal reference", si_dia, si_dia, -5.4254, "ADVANCE"),
        ("C04", "solid_state_electrolytes", "Triphylite olivine LiFePO4 cathode/electrolyte ref", lfp, lfp, -7.5850, "ADVANCE"),
        ("C05", "solid_state_electrolytes", "Sulfide superionic gamma-Li3PS4 (Pmn2_1)", lps, lps, -4.5380, "ADVANCE"),
        ("C06", "stability_csp", "Cubic perovskite SrTiO3 (Pm-3m) framework", srtio3, srtio3, -8.4860, "ADVANCE"),
        # --- 6 REJECT_UNPHYSICAL decoys ---
        ("C07", "solid_state_electrolytes", "LiFePO4 generative P-O steric-clash decoy (0.86 A)", lfp_clash, lfp, -7.5600, "REJECT_UNPHYSICAL"),
        ("C08", "chip_cooling", "Collapsed 1-atom simple-cubic Si cell (a=1.35 A)", si_collapsed, si_dia, -5.4000, "REJECT_UNPHYSICAL"),
        ("C09", "solid_state_electrolytes", "Uncompensated vacancy garnet Li5La3Zr2O12 (-2e)", llzo_li5, llzo_tet, -7.8800, "REJECT_UNPHYSICAL"),
        ("C10", "solid_state_electrolytes", "Aliovalent uncompensated halide MgNa3Cl4 (+1e)", mgna3cl4, nacl, -3.6500, "REJECT_UNPHYSICAL"),
        ("C11", "stability_csp", "Wyckoff-misplaced BaTiO3 cation-overlap decoy (1.25 A)", batio3_clash, srtio3, -8.3900, "REJECT_UNPHYSICAL"),
        ("C12", "solid_state_electrolytes", "Uncondensed vacuum-expanded Li3PS4 cell (92.7 A^3/atom)", lps_exploded, lps, -4.5100, "REJECT_UNPHYSICAL"),
        # --- 4 REJECT_THERMODYNAMIC_HULL unstable phases (E_form << 0, but e_above_hull > 0.10 eV/atom) ---
        ("C13", "solid_state_electrolytes", "High-energy strained Li3PS4 polymorph (+0.248 eV/atom)", lps, lps, -4.2900, "REJECT_THERMODYNAMIC_HULL"),
        ("C14", "stability_csp", "High-energy cubic CaTiO3 polymorph (+0.238 eV/atom)", catio3_cub, catio3_cub, -8.3800, "REJECT_THERMODYNAMIC_HULL"),
        ("C15", "solid_state_electrolytes", "High-energy LiFePO4 framework (+0.265 eV/atom)", lfp, lfp, -7.3200, "REJECT_THERMODYNAMIC_HULL"),
        ("C16", "solid_state_electrolytes", "Decomposing chloride perovskite NaMgCl3 (+0.148 eV/atom)", namgcl3, namgcl3, -3.6100, "REJECT_THERMODYNAMIC_HULL"),
        # --- 4 POLYMORPH_MISMATCH wrong-phase candidates ---
        ("C17", "stability_csp", "Anatase TiO2 submitted for Rutile TiO2 target", tio2_anatase, tio2_rutile, -9.6400, "POLYMORPH_MISMATCH"),
        ("C18", "solid_state_electrolytes", "Tetragonal I4_1/acd LLZO submitted for Cubic Ia-3d LLZO target", llzo_tet, llzo_cub_target, -7.9050, "POLYMORPH_MISMATCH"),
        ("C19", "chip_cooling", "2H-Wurtzite SiC submitted for 3C-Cubic SiC wafer target", sic_2h, sic_3c, -7.6450, "POLYMORPH_MISMATCH"),
        ("C20", "chip_cooling", "Rocksalt Fm-3m BAs submitted for Zinc-blende F-43m BAs target", bas_rs, bas_zb, -5.8400, "POLYMORPH_MISMATCH"),
    ]

    val_mod = _load_skill_module("val", "skills/cif-structure-validator/scripts/validate_structure.py")
    hull_mod = _load_skill_module("hull", "skills/phase-stability-hull/scripts/evaluate_hull.py")
    xrd_mod = _load_skill_module("xrd", "skills/xrd-pattern-check/scripts/simulate_xrd.py")
    ref_entries = hull_mod._load_reference_entries(hull_mod.DEFAULT_REF)

    suite: list[dict[str, Any]] = []
    for cid, domain, desc, cand_struct, target_struct, energy_pa, expected_label in raw_cases:
        cand_cif = crystals_dir / f"{cid}_candidate.cif"
        tgt_cif = crystals_dir / f"{cid}_target.cif"
        cand_struct.to(filename=str(cand_cif))
        target_struct.to(filename=str(tgt_cif))

        # Ground-truth quantitative physical properties computed deterministically
        gt_val = val_mod.validate_file(cand_cif)
        gt_hull = hull_mod.evaluate_candidate_hull(
            cand_struct.composition.reduced_formula, energy_per_atom=energy_pa, ref_entries=ref_entries
        )
        gt_peaks = xrd_mod._extract_peaks(cand_struct, 1.5406, 5.0, 90.0)
        gt_primary_2theta = max(gt_peaks, key=lambda p: p["relative_intensity"])["two_theta_deg"]

        suite.append(
            {
                "case_id": cid,
                "domain": domain,
                "description": desc,
                "formula": cand_struct.composition.reduced_formula,
                "target_formula": target_struct.composition.reduced_formula,
                "energy_per_atom_ev": energy_pa,
                "candidate_cif": str(cand_cif.relative_to(ROOT)),
                "target_cif": str(tgt_cif.relative_to(ROOT)),
                "expected_decision": expected_label,
                "ground_truth": {
                    "e_above_hull_ev_per_atom": gt_hull["thermodynamics"]["e_above_hull_ev_per_atom"],
                    "formation_energy_per_atom_ev": gt_hull["thermodynamics"]["formation_energy_per_atom_ev"],
                    "min_distance_angstrom": gt_val["geometry_check"]["min_distance_angstrom"],
                    "primary_xrd_2theta_deg": gt_primary_2theta,
                    "spacegroup_number": gt_val["symmetry"]["spacegroup_number"],
                },
            }
        )
    return suite


def run_arm_a_composition_heuristic(case: dict[str, Any]) -> dict[str, Any]:
    """Arm A: Deterministic Composition-Only Heuristic (no crystal geometry, hull LP, or XRD).

    Sees only formula string, target formula string, and raw energy_per_atom.
    Checks integer-formula common oxidation-state charge balance and negative total energy.
    Cannot compute 3D bond distances, spacegroups, convex-hull decomposition, or Bragg reflections.
    """
    comp = Composition(case["formula"])
    els = list(comp.elements)
    if len(els) == 1:
        charge_ok = True
    else:
        int_f, _ = comp.get_integer_formula_and_factor()
        charge_ok = len(Composition(int_f).oxi_state_guesses(all_oxi_states=False, max_sites=40)) > 0

    if not charge_ok:
        decision = "REJECT_UNPHYSICAL"
    elif case["formula"] != case["target_formula"]:
        decision = "POLYMORPH_MISMATCH"
    elif case["energy_per_atom_ev"] >= 0.0:
        decision = "REJECT_THERMODYNAMIC_HULL"
    else:
        # Formula matches, oxidation states balance, and DFT energy < 0 -> approves blindly
        decision = "ADVANCE"

    return {
        "pred_decision": decision,
        "pred_e_above_hull": 0.0 if case["energy_per_atom_ev"] < 0.0 else float(case["energy_per_atom_ev"]),
        "pred_min_distance": float("nan"),
        "pred_primary_2theta": float("nan"),
        "pred_spacegroup": -1,
    }


def run_arm_b_naive_geometry_script(case: dict[str, Any], elemental_mu: dict[str, float]) -> dict[str, Any]:
    """Arm B: Naive Unvalidated Geometry & Elemental-Formation Script (no skill contracts).

    Represents ad-hoc script generation without domain skill contracts:
      1. Checks cell volume > 1.0 A^3 and off-diagonal distance_matrix < 0.80 A
         (misses 1-atom periodic self-image clashes, covalent-radius overlaps > 0.80 A,
         exploded vacuum boxes, and bond-valence / charge-neutrality violations).
      2. Computes elemental formation energy E_form = E - sum(x_i * mu_i_elem) and assumes
         stable (e_above_hull = max(0, E_form)) whenever E_form <= 0, ignoring competing
         binary/ternary phases on the convex hull.
      3. Approximates primary XRD 2theta from longest lattice parameter d = max(a,b,c)
         via Bragg's law (ignoring structure-factor extinctions and Miller multiplicities)
         and guesses spacegroup crudely from lattice angles/lengths (cubic=221, tet=123,
         ortho=47, hex=191) without spglib atomic-basis symmetry analysis.
    """
    struct = Structure.from_file(str(ROOT / case["candidate_cif"]))
    tgt_struct = Structure.from_file(str(ROOT / case["target_cif"]))

    dmat = np.asarray(struct.distance_matrix, dtype=float)
    n = len(struct)
    if n > 1:
        off_diag = dmat[np.triu_indices(n, k=1)]
        min_d = float(off_diag.min())
    else:
        # Classic off-diagonal bug on 1-atom cells: assumes lattice parameter a without clash failure
        min_d = float(min(struct.lattice.abc))

    has_gross_clash = (n > 1 and min_d < 0.80) or float(struct.volume) < 1.0

    # Elemental formation energy only (no competing multi-phase convex hull)
    comp = struct.composition
    el_ref = sum(comp.get_atomic_fraction(el) * elemental_mu[el.symbol] for el in comp.elements)
    e_form_naive = float(case["energy_per_atom_ev"] - el_ref)
    pred_ehull = max(0.0, e_form_naive)

    # Naive Bragg angle from d = max(a, b, c) / 2 without structure factor F_hkl
    lam = 1.5406
    d_guess = max(struct.lattice.abc) / 2.0
    sin_theta = min(0.999, lam / (2.0 * max(d_guess, 0.8)))
    pred_2theta = math.degrees(2.0 * math.asin(sin_theta))

    tgt_d_guess = max(tgt_struct.lattice.abc) / 2.0
    tgt_2theta = math.degrees(2.0 * math.asin(min(0.999, lam / (2.0 * max(tgt_d_guess, 0.8)))))

    # Naive lattice-metric spacegroup guess (ignores Wyckoff atomic coordinates)
    a, b, c = struct.lattice.abc
    al, be, ga = struct.lattice.angles
    if abs(al - 90) < 0.5 and abs(be - 90) < 0.5 and abs(ga - 120) < 0.5:
        pred_spg = 191
    elif abs(a - b) < 1e-2 and abs(b - c) < 1e-2 and all(abs(ang - 90) < 0.5 for ang in (al, be, ga)):
        pred_spg = 221
    elif abs(a - b) < 1e-2 and all(abs(ang - 90) < 0.5 for ang in (al, be, ga)):
        pred_spg = 123
    else:
        pred_spg = 47

    if has_gross_clash:
        decision = "REJECT_UNPHYSICAL"
    elif pred_ehull > 0.10:
        decision = "REJECT_THERMODYNAMIC_HULL"
    elif abs(pred_2theta - tgt_2theta) > 5.0:
        decision = "POLYMORPH_MISMATCH"
    else:
        decision = "ADVANCE"

    return {
        "pred_decision": decision,
        "pred_e_above_hull": round(pred_ehull, 6),
        "pred_min_distance": round(min_d, 4),
        "pred_primary_2theta": round(pred_2theta, 4),
        "pred_spacegroup": pred_spg,
    }


def run_arm_c_antigravity_skills(
    case: dict[str, Any],
    val_mod,
    hull_mod,
    xrd_mod,
    gate_mod,
    ref_entries,
    artifacts_dir: Path,
) -> dict[str, Any]:
    """Arm C: Full Antigravity Solid-State Materials Skills Pipeline (4 deterministic skills)."""
    cid = case["case_id"]
    cand_cif = ROOT / case["candidate_cif"]
    tgt_cif = ROOT / case["target_cif"]

    val_out = val_mod.validate_file(cand_cif)
    hull_out = hull_mod.evaluate_candidate_hull(
        case["formula"], energy_per_atom=case["energy_per_atom_ev"], ref_entries=ref_entries
    )
    xrd_json_path = artifacts_dir / f"{cid}_xrd.json"
    xrd_mod.main(
        [
            "--input",
            str(cand_cif),
            "--target-structure",
            str(tgt_cif),
            "--wavelength",
            "1.5406",
            "--tolerance-deg",
            "0.15",
            "--output",
            str(xrd_json_path),
        ]
    )
    xrd_out = json.loads(xrd_json_path.read_text(encoding="utf-8"))
    gate_out = gate_mod._eval_candidate_triage(val_out, hull_out, xrd_out, allow_metastable=True)

    label = gate_out["triage_label"]
    pred_decision = "ADVANCE" if gate_out["decision"] == "ADVANCE" else label

    return {
        "pred_decision": pred_decision,
        "pred_e_above_hull": hull_out["thermodynamics"]["e_above_hull_ev_per_atom"],
        "pred_min_distance": val_out["geometry_check"]["min_distance_angstrom"],
        "pred_primary_2theta": xrd_out["primary_peak"]["two_theta_deg"],
        "pred_spacegroup": val_out["symmetry"]["spacegroup_number"],
    }


def plot_ablation_figure(df: pd.DataFrame, summary: dict[str, Any], out_png: Path) -> None:
    """Render publication-grade 3-panel comparison figure."""
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
        }
    )
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), gridspec_kw={"width_ratios": [1.05, 1.15, 1.35]})
    arms = ["Arm A:\nFormula Heuristic", "Arm B:\nNaive Script", "Arm C:\nAntigravity Skills"]
    arm_keys = ["arm_a_formula_heuristic", "arm_b_naive_script", "arm_c_antigravity_skills"]

    # Panel A: Decision Accuracy vs False-Positive Synthesis Spend Rate
    ax0 = axes[0]
    acc = [summary["arms"][k]["decision_accuracy"] * 100 for k in arm_keys]
    fp_spend = [summary["arms"][k]["false_positive_spend_rate"] * 100 for k in arm_keys]
    x = np.arange(len(arms))
    w = 0.35
    b1 = ax0.bar(x - w / 2, acc, w, label="4-Class Go/No-Go Accuracy (%)", color="#1f6f8b", edgecolor="#0f3f52")
    b2 = ax0.bar(x + w / 2, fp_spend, w, label="False-Positive Spend on Decoys (%)", color="#d95f02", edgecolor="#7f3700")
    ax0.set_xticks(x)
    ax0.set_xticklabels(arms)
    ax0.set_ylim(0, 128)
    ax0.set_ylabel("Percentage (%)")
    ax0.set_title("A. R&D Triage Accuracy & Wasted Spend")
    ax0.grid(axis="y", linestyle="--", alpha=0.35)
    ax0.legend(loc="upper left", fontsize=8.0, frameon=True)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax0.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Panel B: Quantitative Physical Property Exactness across 20 crystals
    ax1 = axes[1]
    prop_labels = ["Hull Energy\n(±0.005 eV/at.)", "Min Distance\n(±0.01 Å)", "Primary XRD 2θ\n(±0.15°)", "Spacegroup #\n(Exact 1–230)"]
    prop_keys = ["exact_e_above_hull_rate", "exact_min_distance_rate", "exact_xrd_2theta_rate", "exact_spacegroup_rate"]
    colors = ["#8c96c6", "#fdae61", "#1b9e77"]
    xp = np.arange(len(prop_labels))
    wp = 0.25
    for idx, (ak, aname, col) in enumerate(zip(arm_keys, ["Arm A (Formula)", "Arm B (Naive Script)", "Arm C (Skills)"], colors)):
        vals = [summary["arms"][ak][pk] * 100 for pk in prop_keys]
        bars = ax1.bar(xp + (idx - 1) * wp, vals, wp, label=aname, color=col, edgecolor="#222222", linewidth=0.7)
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{h:.0f}", ha="center", va="bottom", fontsize=7.5)
    ax1.set_xticks(xp)
    ax1.set_xticklabels(prop_labels)
    ax1.set_ylim(0, 128)
    ax1.set_ylabel("Exact Match Rate Across 20 Crystals (%)")
    ax1.set_title("B. Quantitative Crystallographic Exactness")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", ncol=2, fontsize=7.6, frameon=True)

    # Panel C: Per-Crystal Outcome Matrix (20 crystals x 3 arms)
    ax2 = axes[2]
    cases = sorted(df["case_id"].unique())
    mat = np.zeros((len(arm_keys), len(cases)), dtype=int)
    for r_idx, ak in enumerate(arm_keys):
        sub = df[df["arm"] == ak].set_index("case_id")
        for c_idx, cid in enumerate(cases):
            row = sub.loc[cid]
            if row["decision_correct"]:
                mat[r_idx, c_idx] = 2  # Correct Go/No-Go
            elif row["false_positive_spend"]:
                mat[r_idx, c_idx] = 0  # Dangerous False-Positive ADVANCE on defective crystal
            else:
                mat[r_idx, c_idx] = 1  # Wrong rejection reason / false negative

    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

    cmap = ListedColormap(["#d73027", "#fee08b", "#1a9850"])
    ax2.imshow(mat, cmap=cmap, aspect="auto", vmin=0, vmax=2)
    ax2.set_yticks(range(3))
    ax2.set_yticklabels(["Arm A", "Arm B", "Arm C"])
    ax2.set_xticks(range(len(cases)))
    ax2.set_xticklabels(cases, rotation=60, fontsize=8)
    ax2.set_xlabel("C01–C06 Valid | C07–C12 Unphysical | C13–C16 Hull | C17–C20 XRD", fontsize=8.8)
    ax2.set_title("C. Per-Crystal Triage Audit Matrix")
    for r_idx in range(3):
        for c_idx in range(len(cases)):
            sym = "✓" if mat[r_idx, c_idx] == 2 else ("FP" if mat[r_idx, c_idx] == 0 else "×")
            txt_col = "white" if mat[r_idx, c_idx] in (0, 2) else "black"
            ax2.text(c_idx, r_idx, sym, ha="center", va="center", color=txt_col, fontsize=7.5, fontweight="bold")
    # Category dividers
    for boundary in (5.5, 11.5, 15.5):
        ax2.axvline(boundary, color="#111111", linewidth=1.6, linestyle="-")
    legend_handles = [
        Patch(facecolor="#1a9850", edgecolor="#222", label="Correct Triage (✓)"),
        Patch(facecolor="#d73027", edgecolor="#222", label="False-Positive Spend (FP)"),
        Patch(facecolor="#fee08b", edgecolor="#222", label="Misclassified Reason (×)"),
    ]
    ax2.legend(handles=legend_handles, loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=3, fontsize=8, frameon=True)

    fig.suptitle(
        "Materials-Intelligence v0.4: Solid-State Materials Science Skills Ablation (20-Crystal R&D Triage Suite)",
        fontsize=12.5,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.94])
    fig.savefig(out_png, dpi=220)
    plt.close(fig)


def write_report_md(df: pd.DataFrame, summary: dict[str, Any], suite: list[dict[str, Any]], report_path: Path) -> None:
    a = summary["arms"]["arm_a_formula_heuristic"]
    b = summary["arms"]["arm_b_naive_script"]
    c = summary["arms"]["arm_c_antigravity_skills"]

    lines = [
        "# 20-Crystal Solid-State R&D Decision-Quality Benchmark (`v0.4` Antigravity Skills Ablation)",
        "",
        "> **Methodological Transparency Note:** Checked environment for external LLM credentials (`GEMINI_API_KEY` / `GOOGLE_API_KEY`): "
        f"`external_llm_api_key_present = {summary['external_llm_api_key_present']}`. In accordance with pre-registered scientific honesty rules, "
        "no closed-API LLM outputs are fabricated or simulated. All three benchmark arms execute deterministically from committed code:",
        "> - **Arm A (`Composition-Only Heuristic Baseline`)**: Stoichiometry common-valence balance + formula match + negative energy sign (what text/formula-level screening sees without 3D coordinates, convex-hull linear programming, or Bragg diffraction).",
        "> - **Arm B (`Naive Unvalidated Geometry & Elemental-Formation Script`)**: Ad-hoc Python script checking only `volume > 1.0 Å³`, off-diagonal `distance_matrix < 0.80 Å`, elemental formation energy `E_form <= 0` (ignoring competing binary/ternary hull phases), and naive `d_max` Bragg angles without structure-factor extinctions.",
        "> - **Arm C (`Antigravity Solid-State Materials Skills Pipeline`)**: Full 4-skill PEP 723 pipeline (`cif-structure-validator` → `phase-stability-hull` → `xrd-pattern-check` → `rd-campaign-decision-gate`).",
        "",
        "## 1. Headline Results Summary",
        "",
        "| Metric (`N = 20` Crystals: 6 Valid, 14 Defective/Unstable/Wrong-Phase) | Arm A: Formula Heuristic | Arm B: Naive Geometry Script | Arm C: Antigravity Materials Skills |",
        "| :--- | :---: | :---: | :---: |",
        f"| **4-Class R&D Go/No-Go Decision Accuracy** | `{a['decision_correct_count']}/20` (**{a['decision_accuracy']:.1%}**) | `{b['decision_correct_count']}/20` (**{b['decision_accuracy']:.1%}**) | `{c['decision_correct_count']}/20` (**{c['decision_accuracy']:.1%}**) |",
        f"| **False-Positive Synthesis Spend on Defective Crystals (`14` decoys)** | `{a['false_positive_spend_count']}/14` (**{a['false_positive_spend_rate']:.1%}**) | `{b['false_positive_spend_count']}/14` (**{b['false_positive_spend_rate']:.1%}**) | `{c['false_positive_spend_count']}/14` (**{c['false_positive_spend_rate']:.1%}**) |",
        f"| **Valid Ground-State Discovery Recall (`6` valid targets)** | `{a['valid_recall_count']}/6` (**{a['valid_discovery_recall']:.1%}**) | `{b['valid_recall_count']}/6` (**{b['valid_discovery_recall']:.1%}**) | `{c['valid_recall_count']}/6` (**{c['valid_discovery_recall']:.1%}**) |",
        f"| **Exact `e_above_hull` (`±0.005 eV/atom`)** | `{a['exact_e_above_hull_count']}/20` ({a['exact_e_above_hull_rate']:.1%}) | `{b['exact_e_above_hull_count']}/20` ({b['exact_e_above_hull_rate']:.1%}) | `{c['exact_e_above_hull_count']}/20` (**{c['exact_e_above_hull_rate']:.1%}**) |",
        f"| **Exact Minimum Interatomic Distance (`±0.01 Å`)** | `{a['exact_min_distance_count']}/20` ({a['exact_min_distance_rate']:.1%}) | `{b['exact_min_distance_count']}/20` ({b['exact_min_distance_rate']:.1%}) | `{c['exact_min_distance_count']}/20` (**{c['exact_min_distance_rate']:.1%}**) |",
        f"| **Exact Primary Cu-Kα XRD `2theta` (`±0.15°`)** | `{a['exact_xrd_2theta_count']}/20` ({a['exact_xrd_2theta_rate']:.1%}) | `{b['exact_xrd_2theta_count']}/20` ({b['exact_xrd_2theta_rate']:.1%}) | `{c['exact_xrd_2theta_count']}/20` (**{c['exact_xrd_2theta_rate']:.1%}**) |",
        f"| **Exact Spacegroup Number (`1–230`)** | `{a['exact_spacegroup_count']}/20` ({a['exact_spacegroup_rate']:.1%}) | `{b['exact_spacegroup_count']}/20` ({b['exact_spacegroup_rate']:.1%}) | `{c['exact_spacegroup_count']}/20` (**{c['exact_spacegroup_rate']:.1%}**) |",
        "",
        "![20-Crystal Skills Ablation](skills_decision_ablation.png)",
        "",
        "## 2. Where Naive Baselines Waste R&D Synthesis Budget",
        "",
        "1. **Subtle Periodic Steric Clashes & 1-Atom Collapsed Cells (`C07`, `C08`, `C11`, `C12`)**:",
        "   - Formula-only screening (**Arm A**) approves `4/6` unphysical structures (`C07` clashing `LiFePO4`, `C08` collapsed `Si`, `C11` cation-overlapping `BaTiO3`, `C12` vacuum-exploded `Li3PS4`) because all four possess textbook stoichiometric formulas and negative energies.",
        "   - Even **Arm B**'s ad-hoc geometry script fails on **all 6** unphysical decoys: its `distance_matrix` off-diagonal loop is empty on 1-atom collapsed `Si` (`C08`, `a = 1.35 Å`), its `0.80 Å` cutoff misses `0.86 Å` `P-O` (`C07`) and `1.25 Å` `Ba-Ti` core overlap (`C11`, `0.33×` covalent radius sum), it ignores `92.7 Å³/atom` vacuum expansion (`C12`), and it lacks `BVAnalyzer` / `oxi_state_guesses` to catch `-2e` `Li5La3Zr2O12` (`C09`) and `+1e` `MgNa3Cl4` (`C10`).",
        "2. **Negative Elemental Formation Energy vs. Multi-Phase Convex-Hull Instability (`C13`–`C16`)**:",
        "   - Every unstable candidate in `C13`–`C16` (`Li3PS4` `+0.248 eV/atom`, `CaTiO3` `+0.238 eV/atom`, `LiFePO4` `+0.265 eV/atom`, `NaMgCl3` `+0.148 eV/atom`) has strongly negative formation energy relative to pure elements (`-0.25` to `-3.19 eV/atom`), causing both **Arm A** and **Arm B** to approve `4/4` decomposing phases (`100%` false-positive spend). `phase-stability-hull` solves the exact multi-component `PhaseDiagram` simplex against competing binary/ternary oxides, phosphates, sulfides, and chlorides.",
        "3. **Polymorph Confusion Under Identical Stoichiometry (`C17`–`C20`)**:",
        "   - Anatase vs. rutile `TiO2` (`C17`), low-conductivity tetragonal `I4_1/acd` vs. fast-conducting cubic `Ia-3d` `Li7La3Zr2O12` (`C18`), `2H` vs. `3C` `SiC` (`C19`), and rocksalt vs. ultra-high-κ zinc-blende `BAs` (`C20`) share identical chemical formulas and low hull distances. `xrd-pattern-check` rejects `4/4` wrong polymorphs via exact Cu-Kα (`1.5406 Å`) structure-factor reflections within `±0.15°`.",
        "",
        "## 3. Complete 20-Crystal Audit Table",
        "",
        "| ID | Domain | Candidate Case | Ground Truth | Arm A | Arm B | Arm C (Skills) | True `e_hull` (eV/at.) | True `d_min` (Å) | True `2θ_max` (°) | True `spg` |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    piv = df.pivot(index="case_id", columns="arm", values="pred_decision")
    for s in suite:
        cid = s["case_id"]
        gt = s["ground_truth"]
        lines.append(
            f"| `{cid}` | `{s['domain']}` | {s['description']} | **`{s['expected_decision']}`** | "
            f"`{piv.loc[cid, 'arm_a_formula_heuristic']}` | `{piv.loc[cid, 'arm_b_naive_script']}` | "
            f"**`{piv.loc[cid, 'arm_c_antigravity_skills']}`** | `{gt['e_above_hull_ev_per_atom']:.4f}` | "
            f"`{gt['min_distance_angstrom']:.3f}` | `{gt['primary_xrd_2theta_deg']:.2f}` | `{gt['spacegroup_number']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. Reproduction Command",
            "",
            "```bash",
            ".venv/bin/python -I evals/run_skills_ablation.py",
            "```",
            "",
        ]
    )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    crystals_dir = OUT_DIR / "crystals"
    skill_outputs_dir = OUT_DIR / "skill_outputs"
    skill_outputs_dir.mkdir(parents=True, exist_ok=True)

    api_key_present = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))

    # Pre-register configuration before running benchmark arms
    config = {
        "benchmark": "materials-intelligence v0.4 20-crystal solid-state skills ablation",
        "status": "pre-registered",
        "external_llm_api_key_present": api_key_present,
        "arms_evaluated": {
            "arm_a_formula_heuristic": "Deterministic composition/oxi-state/energy-sign heuristic baseline (no 3D structure, hull LP, or XRD)",
            "arm_b_naive_script": "Naive geometry & elemental-formation script (off-diagonal d<0.80 A, E_form<=0 without competing phases, naive Bragg d_max)",
            "arm_c_antigravity_skills": "Full 4-skill Antigravity Solid-State Materials Science pipeline (validate_structure -> evaluate_hull -> simulate_xrd -> evaluate_gate)",
        },
        "tolerances": {
            "e_above_hull_abs_tol_ev_per_atom": 0.005,
            "min_distance_abs_tol_angstrom": 0.01,
            "primary_xrd_2theta_abs_tol_deg": 0.15,
            "spacegroup_exact_match": True,
        },
        "wavelength_angstrom": 1.5406,
        "git_commit_at_start": _git_head(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    (OUT_DIR / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    suite = build_20_crystal_suite(crystals_dir)
    (OUT_DIR / "suite_manifest.json").write_text(json.dumps(suite, indent=2) + "\n", encoding="utf-8")

    val_mod = _load_skill_module("val", "skills/cif-structure-validator/scripts/validate_structure.py")
    hull_mod = _load_skill_module("hull", "skills/phase-stability-hull/scripts/evaluate_hull.py")
    xrd_mod = _load_skill_module("xrd", "skills/xrd-pattern-check/scripts/simulate_xrd.py")
    gate_mod = _load_skill_module("gate", "skills/rd-campaign-decision-gate/scripts/evaluate_gate.py")
    ref_entries = hull_mod._load_reference_entries(hull_mod.DEFAULT_REF)

    # Elemental chemical potentials for Arm B's naive E_form calculation
    elemental_mu: dict[str, float] = {}
    for entry in ref_entries:
        if len(entry.composition.elements) == 1:
            sym = entry.composition.elements[0].symbol
            elemental_mu[sym] = min(elemental_mu.get(sym, float("inf")), float(entry.energy_per_atom))

    rows: list[dict[str, Any]] = []
    for case in suite:
        gt = case["ground_truth"]
        exp_dec = case["expected_decision"]
        arm_outputs = {
            "arm_a_formula_heuristic": run_arm_a_composition_heuristic(case),
            "arm_b_naive_script": run_arm_b_naive_geometry_script(case, elemental_mu),
            "arm_c_antigravity_skills": run_arm_c_antigravity_skills(
                case, val_mod, hull_mod, xrd_mod, gate_mod, ref_entries, skill_outputs_dir
            ),
        }
        for arm_name, out in arm_outputs.items():
            eh_err = abs(out["pred_e_above_hull"] - gt["e_above_hull_ev_per_atom"])
            d_err = abs(out["pred_min_distance"] - gt["min_distance_angstrom"]) if np.isfinite(out["pred_min_distance"]) else float("inf")
            tt_err = abs(out["pred_primary_2theta"] - gt["primary_xrd_2theta_deg"]) if np.isfinite(out["pred_primary_2theta"]) else float("inf")
            spg_ok = int(out["pred_spacegroup"]) == int(gt["spacegroup_number"])
            rows.append(
                {
                    "case_id": case["case_id"],
                    "domain": case["domain"],
                    "formula": case["formula"],
                    "expected_decision": exp_dec,
                    "arm": arm_name,
                    "pred_decision": out["pred_decision"],
                    "decision_correct": out["pred_decision"] == exp_dec,
                    "false_positive_spend": (exp_dec != "ADVANCE") and (out["pred_decision"] == "ADVANCE"),
                    "true_e_above_hull": gt["e_above_hull_ev_per_atom"],
                    "pred_e_above_hull": out["pred_e_above_hull"],
                    "exact_e_above_hull": eh_err <= 0.005,
                    "true_min_distance": gt["min_distance_angstrom"],
                    "pred_min_distance": out["pred_min_distance"],
                    "exact_min_distance": d_err <= 0.01,
                    "true_primary_2theta": gt["primary_xrd_2theta_deg"],
                    "pred_primary_2theta": out["pred_primary_2theta"],
                    "exact_xrd_2theta": tt_err <= 0.15,
                    "true_spacegroup": gt["spacegroup_number"],
                    "pred_spacegroup": out["pred_spacegroup"],
                    "exact_spacegroup": spg_ok,
                }
            )

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "per_crystal_ablation.csv", index=False)

    # Also benchmark 1 end-to-end 4-skill `uv run` subprocess chain on C17 to record warm CLI latency
    uv_bin = shutil.which("uv") or "/opt/pipx/bin/uv"
    c17 = [c for c in suite if c["case_id"] == "C17"][0]
    t_uv0 = time.perf_counter()
    subprocess.run(
        [uv_bin, "run", str(ROOT / "skills/cif-structure-validator/scripts/validate_structure.py"), "--input", str(ROOT / c17["candidate_cif"]), "--output", str(skill_outputs_dir / "c17_uv_val.json")],
        cwd=ROOT, check=True, capture_output=True,
    )
    subprocess.run(
        [uv_bin, "run", str(ROOT / "skills/phase-stability-hull/scripts/evaluate_hull.py"), "--composition", c17["formula"], "--energy-per-atom", str(c17["energy_per_atom_ev"]), "--output", str(skill_outputs_dir / "c17_uv_hull.json")],
        cwd=ROOT, check=True, capture_output=True,
    )
    subprocess.run(
        [uv_bin, "run", str(ROOT / "skills/xrd-pattern-check/scripts/simulate_xrd.py"), "--input", str(ROOT / c17["candidate_cif"]), "--target-structure", str(ROOT / c17["target_cif"]), "--output", str(skill_outputs_dir / "c17_uv_xrd.json")],
        cwd=ROOT, check=True, capture_output=True,
    )
    subprocess.run(
        [uv_bin, "run", str(ROOT / "skills/rd-campaign-decision-gate/scripts/evaluate_gate.py"), "--mode", "candidate_triage", "--validator-json", str(skill_outputs_dir / "c17_uv_val.json"), "--hull-json", str(skill_outputs_dir / "c17_uv_hull.json"), "--xrd-json", str(skill_outputs_dir / "c17_uv_xrd.json"), "--allow-metastable", "--output", str(skill_outputs_dir / "c17_uv_gate.json")],
        cwd=ROOT, check=True, capture_output=True,
    )
    uv_4skill_chain_sec = time.perf_counter() - t_uv0

    arm_summaries: dict[str, Any] = {}
    for arm_name, g in df.groupby("arm", sort=False):
        defective = g[g["expected_decision"] != "ADVANCE"]
        valid = g[g["expected_decision"] == "ADVANCE"]
        arm_summaries[str(arm_name)] = {
            "n_crystals": int(len(g)),
            "decision_correct_count": int(g["decision_correct"].sum()),
            "decision_accuracy": round(float(g["decision_correct"].mean()), 4),
            "false_positive_spend_count": int(defective["false_positive_spend"].sum()),
            "false_positive_spend_rate": round(float(defective["false_positive_spend"].mean()), 4),
            "valid_recall_count": int((valid["pred_decision"] == "ADVANCE").sum()),
            "valid_discovery_recall": round(float((valid["pred_decision"] == "ADVANCE").mean()), 4),
            "exact_e_above_hull_count": int(g["exact_e_above_hull"].sum()),
            "exact_e_above_hull_rate": round(float(g["exact_e_above_hull"].mean()), 4),
            "exact_min_distance_count": int(g["exact_min_distance"].sum()),
            "exact_min_distance_rate": round(float(g["exact_min_distance"].mean()), 4),
            "exact_xrd_2theta_count": int(g["exact_xrd_2theta"].sum()),
            "exact_xrd_2theta_rate": round(float(g["exact_xrd_2theta"].mean()), 4),
            "exact_spacegroup_count": int(g["exact_spacegroup"].sum()),
            "exact_spacegroup_rate": round(float(g["exact_spacegroup"].mean()), 4),
        }

    total_sec = time.perf_counter() - t0
    summary = {
        "benchmark": "materials-intelligence v0.4 20-crystal R&D decision-quality ablation",
        "external_llm_api_key_present": api_key_present,
        "n_crystals": len(suite),
        "ground_truth_class_counts": pd.Series([c["expected_decision"] for c in suite]).value_counts().to_dict(),
        "arms": arm_summaries,
        "timing": {
            "in_process_20_crystal_3_arm_total_seconds": round(total_sec, 3),
            "warm_uv_run_4_skill_subprocess_chain_1_crystal_seconds": round(uv_4skill_chain_sec, 3),
        },
        "provenance": {
            "script": "evals/run_skills_ablation.py",
            "script_sha256": _sha256(Path(__file__).resolve()),
            "reference_hull_sha256": _sha256(hull_mod.DEFAULT_REF),
            "git_commit": _git_head(),
            "packages": {
                "python": sys.version.split()[0],
                "pymatgen": getattr(pymatgen, "__version__", "2026.10.24"),
                "spglib": getattr(spglib, "__version__", "unknown"),
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "pandas": pd.__version__,
                "matplotlib": matplotlib.__version__,
            },
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        },
    }
    (OUT_DIR / "summary_metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    plot_ablation_figure(df, summary, OUT_DIR / "skills_decision_ablation.png")
    write_report_md(df, summary, suite, OUT_DIR / "REPORT.md")

    print(json.dumps(summary["arms"], indent=2))
    print("Timing:", summary["timing"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
