#!/usr/bin/env python3
"""Deterministic crystal structure sanity validator for solid-state materials R&D.

Checks periodic steric clashes, cell volume-per-atom physical bounds, spacegroup
symmetry via spglib/SpacegroupAnalyzer, and oxidation-state / bond-valence charge
neutrality via pymatgen. Writes structured JSON output to --output.
"""

# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pymatgen==2026.10.24",
# ]
# ///

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np
import pymatgen
from pymatgen.analysis.bond_valence import BVAnalyzer
from pymatgen.analysis.molecule_structure_comparator import CovalentRadius
from pymatgen.core import Composition, Element, Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
import spglib

STRICT_ANIONS = frozenset({"O", "S", "Se", "Te", "F", "Cl", "Br", "I"})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _element_symbol(site) -> str:
    try:
        return site.specie.symbol
    except AttributeError:
        return sorted(site.species.elements, key=lambda el: el.Z)[0].symbol


def _covalent_radius(sym: str) -> float:
    if sym in CovalentRadius.radius and CovalentRadius.radius[sym] is not None:
        return float(CovalentRadius.radius[sym])
    el = Element(sym)
    if el.atomic_radius is not None:
        return float(el.atomic_radius)
    return 1.0


def _load_structure(path: Path) -> Structure:
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and "structure" in payload and isinstance(payload["structure"], dict):
            return Structure.from_dict(payload["structure"])
        return Structure.from_dict(payload)
    return Structure.from_file(str(path))


def _check_geometry(
    struct: Structure,
    clash_scale: float,
    min_distance_floor: float,
    min_vol_per_atom: float,
    max_vol_per_atom: float,
) -> tuple[list[str], dict[str, Any]]:
    flags: list[str] = []
    num_sites = len(struct)
    vol = float(struct.volume)
    vol_per_atom = vol / max(num_sites, 1)

    if vol_per_atom < min_vol_per_atom:
        flags.append("VOLUME_COLLAPSED")
    elif vol_per_atom > max_vol_per_atom:
        flags.append("VOLUME_EXPLODED")

    min_dist = float("inf")
    min_pair: list[str] = []
    min_ratio = float("inf")
    clashing_pairs = 0

    # 1. Distinct site minimum-image distances (catches coincident sites at d=0.0 too)
    dmat = np.asarray(struct.distance_matrix, dtype=float)
    syms = [_element_symbol(s) for s in struct]
    radii = [_covalent_radius(sym) for sym in syms]

    for i in range(num_sites):
        for j in range(i + 1, num_sites):
            d = float(dmat[i, j])
            r_sum = radii[i] + radii[j]
            ratio = d / r_sum if r_sum > 0 else 0.0
            if d < min_dist:
                min_dist = d
                min_pair = sorted([syms[i], syms[j]])
                min_ratio = ratio
            if d < min_distance_floor or ratio < clash_scale:
                clashing_pairs += 1

    # 2. Periodic image neighbor sweep (also catches 1-atom collapsed unit cells)
    r_search = max(4.5, min_distance_floor * 2.5, float(min(struct.lattice.abc)) * 1.05)
    r_search = min(r_search, 8.0)
    all_nns = struct.get_all_neighbors(r=r_search)
    self_image_clashes = 0
    for i, nns in enumerate(all_nns):
        for nn in nns:
            d = float(nn.nn_distance)
            if nn.index == i and d > 1e-7:
                r_sum = 2.0 * radii[i]
                ratio = d / r_sum if r_sum > 0 else 0.0
                if d < min_dist:
                    min_dist = d
                    min_pair = [syms[i], syms[i]]
                    min_ratio = ratio
                if d < min_distance_floor or ratio < clash_scale:
                    self_image_clashes += 1

    total_clashes = clashing_pairs + (self_image_clashes // 2 if self_image_clashes > 1 else self_image_clashes)
    if total_clashes > 0 or min_dist < min_distance_floor or min_ratio < clash_scale:
        flags.append("STERIC_CLASH")

    if not np.isfinite(min_dist):
        min_dist = float(min(struct.lattice.abc))
        min_pair = [syms[0], syms[0]] if syms else []
        min_ratio = min_dist / (2.0 * radii[0]) if radii else 0.0

    details = {
        "min_distance_angstrom": round(min_dist, 4),
        "min_pair": min_pair,
        "min_radius_ratio": round(min_ratio, 4),
        "clashing_pairs_count": int(total_clashes),
        "clash_threshold_ratio": clash_scale,
        "min_distance_floor_angstrom": min_distance_floor,
        "volume_bounds_ang3_per_atom": [min_vol_per_atom, max_vol_per_atom],
    }
    return flags, details


def _check_charge(struct: Structure) -> tuple[list[str], dict[str, Any]]:
    flags: list[str] = []
    if not struct.is_ordered:
        return flags, {
            "charge_plausible": True,
            "method_used": "disordered_occupancy_skipped",
            "bv_assigned": False,
            "bv_valences": None,
            "top_oxi_state_guess": None,
        }

    els = list(struct.composition.elements)
    el_syms = {el.symbol for el in els}
    if len(els) == 1:
        return flags, {
            "charge_plausible": True,
            "method_used": "elemental_zero_valence",
            "bv_assigned": False,
            "bv_valences": [0] * len(struct),
            "top_oxi_state_guess": {els[0].symbol: 0.0},
        }

    bv_assigned = False
    bv_valences: list[int] | None = None
    try:
        bva = BVAnalyzer()
        vals = [int(v) for v in bva.get_valences(struct)]
        if abs(sum(vals)) == 0:
            bv_assigned = True
            bv_valences = vals
    except Exception:
        bv_assigned = False

    oxi_guesses: tuple[dict[str, float], ...] = ()
    try:
        int_formula, _ = struct.composition.get_integer_formula_and_factor()
        int_comp = Composition(int_formula)
        oxi_guesses = int_comp.oxi_state_guesses(all_oxi_states=False, max_sites=40)
    except Exception:
        oxi_guesses = ()

    top_guess = {k: float(v) for k, v in oxi_guesses[0].items()} if oxi_guesses else None
    has_strict_anion = bool(el_syms & STRICT_ANIONS)
    all_metallic_or_semimetal = all(el.is_metal or el.is_metalloid for el in els) and not has_strict_anion

    if bv_assigned:
        plausible = True
        method = "bond_valence_analyzer"
    elif top_guess is not None:
        plausible = True
        method = "oxi_state_guesses"
    elif all_metallic_or_semimetal:
        plausible = True
        method = "intermetallic_or_covalent_zero_valence"
    else:
        plausible = False
        method = "failed_bv_and_common_oxi_states"
        flags.append("CHARGE_IMBALANCE")

    return flags, {
        "charge_plausible": plausible,
        "method_used": method,
        "bv_assigned": bv_assigned,
        "bv_valences": bv_valences,
        "top_oxi_state_guess": top_guess,
    }


def validate_file(
    input_path: Path,
    symprec: float = 0.01,
    clash_scale: float = 0.70,
    min_distance: float = 1.00,
    min_vol_per_atom: float = 3.5,
    max_vol_per_atom: float = 80.0,
    skip_charge: bool = False,
) -> dict[str, Any]:
    script_path = Path(__file__).resolve()
    prov = {
        "input_path": str(input_path),
        "input_sha256": _sha256(input_path) if input_path.exists() else None,
        "script_sha256": _sha256(script_path),
        "reproduction_level": "forward-simulation",
        "packages": {
            "pymatgen": getattr(pymatgen, "__version__", "2026.10.24"),
            "spglib": getattr(spglib, "__version__", "unknown"),
            "numpy": np.__version__,
        },
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

    try:
        struct = _load_structure(input_path)
        if len(struct) == 0 or struct.volume <= 1e-6:
            raise ValueError("Empty structure or non-positive unit-cell volume.")
    except Exception as exc:
        return {
            "skill": "cif-structure-validator",
            "version": "0.4.0",
            "verdict": "FAIL",
            "rd_gate_action": "REJECT_UNPHYSICAL",
            "diagnostic_flags": ["PARSE_ERROR"],
            "error": str(exc),
            "provenance": prov,
        }

    geom_flags, geom_info = _check_geometry(
        struct=struct,
        clash_scale=clash_scale,
        min_distance_floor=min_distance,
        min_vol_per_atom=min_vol_per_atom,
        max_vol_per_atom=max_vol_per_atom,
    )
    if skip_charge:
        charge_flags, charge_info = [], {
            "charge_plausible": True,
            "method_used": "skipped_by_flag",
            "bv_assigned": False,
            "bv_valences": None,
            "top_oxi_state_guess": None,
        }
    else:
        charge_flags, charge_info = _check_charge(struct)

    try:
        sga = SpacegroupAnalyzer(struct, symprec=symprec)
        sym_info = {
            "spacegroup_symbol": str(sga.get_space_group_symbol()),
            "spacegroup_number": int(sga.get_space_group_number()),
            "crystal_system": str(sga.get_crystal_system()),
            "lattice_type": str(sga.get_lattice_type()),
            "symprec": symprec,
        }
    except Exception as exc:
        sym_info = {
            "spacegroup_symbol": "P1",
            "spacegroup_number": 1,
            "crystal_system": "triclinic",
            "lattice_type": "triclinic",
            "symprec": symprec,
            "symmetry_fallback_note": str(exc),
        }

    flags = geom_flags + charge_flags
    verdict = "PASS" if not flags else "FAIL"
    lat = struct.lattice
    return {
        "skill": "cif-structure-validator",
        "version": "0.4.0",
        "verdict": verdict,
        "rd_gate_action": "PROCEED_TO_HULL" if verdict == "PASS" else "REJECT_UNPHYSICAL",
        "diagnostic_flags": flags,
        "structure_summary": {
            "formula": struct.composition.formula,
            "reduced_formula": struct.composition.reduced_formula,
            "chemical_system": struct.composition.chemical_system,
            "num_sites": len(struct),
            "is_ordered": bool(struct.is_ordered),
            "volume_ang3": round(float(struct.volume), 4),
            "volume_per_atom_ang3": round(float(struct.volume) / len(struct), 4),
            "density_g_cm3": round(float(struct.density), 4),
            "lattice": {
                "a": round(float(lat.a), 4),
                "b": round(float(lat.b), 4),
                "c": round(float(lat.c), 4),
                "alpha": round(float(lat.alpha), 3),
                "beta": round(float(lat.beta), 3),
                "gamma": round(float(lat.gamma), 3),
            },
        },
        "symmetry": sym_info,
        "geometry_check": geom_info,
        "charge_check": charge_info,
        "provenance": prov,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate solid-state crystal structure geometry, symmetry, and charge balance.")
    parser.add_argument("--input", required=True, help="Path to input crystal structure (.cif, POSCAR, or .json).")
    parser.add_argument("--output", required=True, help="Required output JSON file path.")
    parser.add_argument("--symprec", type=float, default=0.01, help="Symmetry finder tolerance in Angstrom (default: 0.01).")
    parser.add_argument("--clash-scale", type=float, default=0.70, help="Fraction of covalent radius sum below which steric clash is flagged (default: 0.70).")
    parser.add_argument("--min-distance", type=float, default=1.00, help="Hard minimum interatomic distance floor in Angstrom (default: 1.00).")
    parser.add_argument("--min-vol-per-atom", type=float, default=3.5, help="Minimum plausible volume per atom in Angstrom^3/atom (default: 3.5).")
    parser.add_argument("--max-vol-per-atom", type=float, default=80.0, help="Maximum plausible volume per atom in Angstrom^3/atom (default: 80.0).")
    parser.add_argument("--skip-charge", action="store_true", help="Skip oxidation-state / bond-valence charge balance check.")
    args = parser.parse_args(argv)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result = validate_file(
        input_path=Path(args.input),
        symprec=args.symprec,
        clash_scale=args.clash_scale,
        min_distance=args.min_distance,
        min_vol_per_atom=args.min_vol_per_atom,
        max_vol_per_atom=args.max_vol_per_atom,
        skip_charge=args.skip_charge,
    )
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"[cif-structure-validator] {result['verdict']} ({','.join(result['diagnostic_flags']) or 'clean'}) -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
