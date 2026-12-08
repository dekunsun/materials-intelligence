#!/usr/bin/env python3
"""Deterministic thermodynamic convex-hull phase stability evaluator.

Builds a pymatgen PhaseDiagram over competing phases in the candidate's chemical
system, computes exact e_above_hull (eV/atom), formation_energy_per_atom (eV/atom),
and equilibrium decomposition products, and assigns an explicit R&D triage tier:
  - stable     (<= 0.025 eV/atom)  -> ADVANCE
  - metastable (0.025-0.10 eV/atom) -> HOLD_FOR_CALIBRATION
  - unstable   (> 0.10 eV/atom)     -> REJECT_THERMODYNAMIC_HULL
"""

# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pymatgen==2026.10.24",
# ]
# ///

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import pymatgen
from pymatgen.analysis.phase_diagram import PDEntry, PhaseDiagram
from pymatgen.core import Composition

DEFAULT_REF = Path(__file__).resolve().parents[1] / "references" / "reference_phases_dft.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_entry(rec: dict[str, Any], idx: int) -> PDEntry:
    formula = rec.get("composition") or rec.get("formula")
    if not formula:
        raise ValueError(f"Reference entry #{idx} missing 'formula' or 'composition': {rec}")
    comp = Composition(str(formula))
    if "energy_per_atom" in rec and rec["energy_per_atom"] is not None:
        total_e = float(rec["energy_per_atom"]) * comp.num_atoms
    elif "total_energy" in rec and rec["total_energy"] is not None:
        total_e = float(rec["total_energy"])
    else:
        raise ValueError(f"Reference entry #{idx} ({formula}) needs 'energy_per_atom' or 'total_energy'.")
    name = str(rec.get("phase_name") or rec.get("entry_id") or comp.reduced_formula)
    return PDEntry(comp, total_e, name=name)


def _load_reference_entries(ref_path: Path) -> list[PDEntry]:
    if ref_path.suffix.lower() == ".csv":
        with ref_path.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        return [_parse_entry(r, i) for i, r in enumerate(rows)]
    payload = json.loads(ref_path.read_text(encoding="utf-8"))
    rows = payload["entries"] if isinstance(payload, dict) and "entries" in payload else payload
    return [_parse_entry(r, i) for i, r in enumerate(rows)]


def evaluate_candidate_hull(
    composition_str: str,
    energy_per_atom: float | None = None,
    total_energy: float | None = None,
    ref_entries: list[PDEntry] | None = None,
    stable_threshold: float = 0.025,
    metastable_threshold: float = 0.100,
    candidate_name: str = "candidate",
    provenance_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    comp = Composition(composition_str)
    if energy_per_atom is not None:
        cand_e_per_atom = float(energy_per_atom)
        cand_total_e = cand_e_per_atom * comp.num_atoms
    elif total_energy is not None:
        cand_total_e = float(total_energy)
        cand_e_per_atom = cand_total_e / comp.num_atoms
    else:
        raise ValueError("Either energy_per_atom or total_energy must be provided.")

    cand_elements = set(comp.elements)
    filtered_refs = [e for e in (ref_entries or []) if set(e.composition.elements) <= cand_elements]
    covered_elements = {el for e in filtered_refs for el in e.composition.elements}
    missing_elements = sorted(el.symbol for el in (cand_elements - covered_elements))
    if missing_elements:
        return {
            "skill": "phase-stability-hull",
            "version": "0.4.0",
            "verdict": "ERROR",
            "rd_gate_action": "HOLD_FOR_CALIBRATION",
            "error": f"Reference hull missing competing/elemental entries for elements: {missing_elements}",
            "provenance": provenance_meta or {},
        }

    cand_entry = PDEntry(comp, cand_total_e, name=candidate_name)

    # Signed hull distance relative to prior competing phases alone
    pd_refs_only = PhaseDiagram(filtered_refs)
    decomp_vs_refs, signed_e_vs_refs = pd_refs_only.get_decomp_and_e_above_hull(
        cand_entry, allow_negative=True
    )

    # Standard convex hull including candidate (e_above_hull >= 0)
    pd_with_cand = PhaseDiagram(filtered_refs + [cand_entry])
    e_above_hull = float(pd_with_cand.get_e_above_hull(cand_entry))
    e_form_per_atom = float(pd_with_cand.get_form_energy_per_atom(cand_entry))

    if e_above_hull <= stable_threshold + 1e-9:
        tier = "stable"
        gate_action = "ADVANCE"
    elif e_above_hull <= metastable_threshold + 1e-9:
        tier = "metastable"
        gate_action = "HOLD_FOR_CALIBRATION"
    else:
        tier = "unstable"
        gate_action = "REJECT_THERMODYNAMIC_HULL"

    decomp_list = [
        {
            "phase_name": getattr(entry, "name", entry.composition.reduced_formula),
            "reduced_formula": entry.composition.reduced_formula,
            "fraction": round(float(frac), 6),
            "energy_per_atom_ev": round(float(entry.energy_per_atom), 6),
        }
        for entry, frac in sorted(
            decomp_vs_refs.items(), key=lambda kv: kv[1], reverse=True
        )
    ]

    return {
        "skill": "phase-stability-hull",
        "version": "0.4.0",
        "verdict": tier.upper(),
        "stability_tier": tier,
        "rd_gate_action": gate_action,
        "candidate": {
            "input_formula": composition_str,
            "reduced_formula": comp.reduced_formula,
            "chemical_system": comp.chemical_system,
            "num_atoms_in_formula": float(comp.num_atoms),
            "energy_per_atom_ev": round(cand_e_per_atom, 6),
        },
        "thermodynamics": {
            "e_above_hull_ev_per_atom": round(max(0.0, e_above_hull), 6),
            "e_signed_vs_competing_hull_ev_per_atom": round(float(signed_e_vs_refs), 6),
            "formation_energy_per_atom_ev": round(e_form_per_atom, 6),
            "is_new_or_tied_hull_vertex": bool(signed_e_vs_refs <= 1e-6),
            "competing_entries_in_chemsys": len(filtered_refs),
            "stable_hull_phases_in_chemsys": sorted(
                {e.composition.reduced_formula for e in pd_refs_only.stable_entries}
            ),
            "decomposition_vs_competing_hull": decomp_list,
        },
        "thresholds_ev_per_atom": {
            "stable_max": stable_threshold,
            "metastable_max": metastable_threshold,
        },
        "provenance": provenance_meta or {},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute convex-hull phase stability (e_above_hull) and R&D triage tier.")
    parser.add_argument("--composition", help="Candidate chemical formula (e.g. Li7La3Zr2O12, TiO2).")
    parser.add_argument("--energy-per-atom", type=float, default=None, help="Candidate DFT/MLIP total energy in eV/atom.")
    parser.add_argument("--total-energy", type=float, default=None, help="Candidate total energy in eV for the specified formula unit.")
    parser.add_argument("--candidate-json", default=None, help="Optional JSON file containing candidate composition/energy and optional competing_phases.")
    parser.add_argument("--reference", default=str(DEFAULT_REF), help="Path to reference competing phases JSON or CSV (defaults to bundled DFT table).")
    parser.add_argument("--stable-threshold", type=float, default=0.025, help="Max e_above_hull (eV/atom) for 'stable' tier (default: 0.025).")
    parser.add_argument("--metastable-threshold", type=float, default=0.100, help="Max e_above_hull (eV/atom) for 'metastable' tier (default: 0.100).")
    parser.add_argument("--output", required=True, help="Required output JSON file path.")
    args = parser.parse_args(argv)

    ref_path = Path(args.reference)
    ref_entries = _load_reference_entries(ref_path)
    cand_name = "candidate"
    comp_str = args.composition
    e_pa = args.energy_per_atom
    e_tot = args.total_energy

    cand_json_sha = None
    if args.candidate_json:
        cpath = Path(args.candidate_json)
        cand_json_sha = _sha256(cpath)
        cpayload = json.loads(cpath.read_text(encoding="utf-8"))
        comp_str = comp_str or cpayload.get("composition") or cpayload.get("formula")
        if e_pa is None and cpayload.get("energy_per_atom") is not None:
            e_pa = float(cpayload["energy_per_atom"])
        if e_tot is None and cpayload.get("total_energy") is not None:
            e_tot = float(cpayload["total_energy"])
        cand_name = str(cpayload.get("candidate_id") or cpayload.get("phase_name") or "candidate")
        if "competing_phases" in cpayload and isinstance(cpayload["competing_phases"], list):
            ref_entries = ref_entries + [
                _parse_entry(r, i) for i, r in enumerate(cpayload["competing_phases"])
            ]

    if not comp_str:
        parser.error("Provide --composition <formula> or --candidate-json <path>.")

    script_path = Path(__file__).resolve()
    prov = {
        "reference_path": str(ref_path),
        "reference_sha256": _sha256(ref_path),
        "candidate_json_sha256": cand_json_sha,
        "script_sha256": _sha256(script_path),
        "reproduction_level": "forward-simulation",
        "packages": {"pymatgen": getattr(pymatgen, "__version__", "2026.10.24")},
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }

    result = evaluate_candidate_hull(
        composition_str=comp_str,
        energy_per_atom=e_pa,
        total_energy=e_tot,
        ref_entries=ref_entries,
        stable_threshold=args.stable_threshold,
        metastable_threshold=args.metastable_threshold,
        candidate_name=cand_name,
        provenance_meta=prov,
    )
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    eh = result.get("thermodynamics", {}).get("e_above_hull_ev_per_atom", "ERR")
    print(f"[phase-stability-hull] {result['verdict']} (e_above_hull={eh} eV/atom) -> {out_path}")
    return 0 if result["verdict"] != "ERROR" else 1


if __name__ == "__main__":
    sys.exit(main())
