#!/usr/bin/env python3
"""Deterministic Cu-Kalpha (1.5406 A) powder XRD simulator and polymorph verifier.

Uses pymatgen.analysis.diffraction.xrd.XRDCalculator to compute exact Bragg
2theta angles, d_hkl spacings, Miller indices, and relative intensities (0-100),
and optionally verifies polymorph identity against target peaks or a reference
crystal structure.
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

import numpy as np
import pymatgen
from pymatgen.analysis.diffraction.xrd import XRDCalculator
from pymatgen.core import Structure


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_structure(path: Path) -> Structure:
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and "structure" in payload and isinstance(payload["structure"], dict):
            return Structure.from_dict(payload["structure"])
        return Structure.from_dict(payload)
    return Structure.from_file(str(path))


def _parse_wavelength(val: str) -> float | str:
    try:
        return float(val)
    except ValueError:
        return val


def _extract_peaks(
    struct: Structure,
    wavelength: float | str,
    two_theta_min: float,
    two_theta_max: float,
) -> list[dict[str, Any]]:
    calc = XRDCalculator(wavelength=wavelength)
    pat = calc.get_pattern(struct, scaled=True, two_theta_range=(two_theta_min, two_theta_max))
    peaks: list[dict[str, Any]] = []
    for x_val, y_val, hkl_list, d_val in zip(pat.x, pat.y, pat.hkls, pat.d_hkls):
        formatted_hkls = [
            {
                "hkl": [int(v) for v in item["hkl"]],
                "multiplicity": int(item.get("multiplicity", 1)),
            }
            for item in hkl_list
        ]
        peaks.append(
            {
                "two_theta_deg": round(float(x_val), 4),
                "relative_intensity": round(float(y_val), 3),
                "d_hkl_angstrom": round(float(d_val), 5),
                "hkls": formatted_hkls,
            }
        )
    return peaks


def _load_target_peaks(path: Path) -> list[dict[str, float]]:
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        out = []
        for r in rows:
            tt = float(r.get("two_theta_deg") or r.get("two_theta") or r.get("2theta"))
            inten = float(r.get("relative_intensity") or r.get("intensity") or 100.0)
            out.append({"two_theta_deg": tt, "relative_intensity": inten})
        return out

    payload = json.loads(path.read_text(encoding="utf-8"))
    raw_list = payload["peaks"] if isinstance(payload, dict) and "peaks" in payload else payload
    out = []
    for item in raw_list:
        if isinstance(item, (int, float)):
            out.append({"two_theta_deg": float(item), "relative_intensity": 100.0})
        elif isinstance(item, dict):
            tt = float(item.get("two_theta_deg") or item.get("two_theta") or item.get("2theta"))
            inten = float(item.get("relative_intensity") or item.get("intensity") or 100.0)
            out.append({"two_theta_deg": tt, "relative_intensity": inten})
    return out


def _broadened_cosine(
    sim_peaks: list[dict[str, Any]],
    target_peaks: list[dict[str, float]],
    tt_min: float,
    tt_max: float,
    sigma_deg: float = 0.12,
) -> float:
    grid = np.arange(tt_min, tt_max + 0.02, 0.02, dtype=float)
    sim_prof = _profile(sim_peaks, grid, sigma_deg)
    tgt_prof = _profile(target_peaks, grid, sigma_deg)
    denom = float(np.linalg.norm(sim_prof) * np.linalg.norm(tgt_prof))
    if denom <= 1e-12:
        return 0.0
    return float(np.dot(sim_prof, tgt_prof) / denom)


STRONG_PEAK_FRACTION = 0.5  # a "strong" maximum has at least half the height of the strongest one


def _profile(peaks: list[dict[str, Any]], grid: np.ndarray, sigma_deg: float = 0.12) -> np.ndarray:
    """Powder profile on `grid`: every reflection of at least 1% becomes a Gaussian of width sigma."""
    prof = np.zeros_like(grid)
    for p in peaks:
        if p["relative_intensity"] >= 1.0:
            prof += p["relative_intensity"] * np.exp(-0.5 * ((grid - p["two_theta_deg"]) / sigma_deg) ** 2)
    return prof


def _strong_maxima(grid: np.ndarray, prof: np.ndarray) -> np.ndarray:
    """2theta positions of the local maxima that reach STRONG_PEAK_FRACTION of the highest point."""
    if prof.max() <= 0:
        return np.array([])
    left = np.r_[-np.inf, prof[:-1]]
    right = np.r_[prof[1:], -np.inf]
    is_max = (prof > left) & (prof >= right) & (prof >= STRONG_PEAK_FRACTION * prof.max())
    return grid[is_max]


def _strongest_peak_delta(sim_peaks, target_peaks, tt_min: float, tt_max: float) -> float:
    """Distance between the strongest peaks of the two broadened profiles, robust to near-ties.

    Each profile's highest point must have a strong maximum of the other profile nearby; the result is
    the larger of the two distances. Working on the broadened profile means that reflections a powder
    pattern cannot resolve (a slightly distorted cell splits one reflection into several list entries)
    count as one peak, and two peaks of near-equal height cannot swap the answer.
    """
    grid = np.arange(tt_min, tt_max + 0.02, 0.02, dtype=float)
    sim_prof, tgt_prof = _profile(sim_peaks, grid), _profile(target_peaks, grid)
    sim_max, tgt_max = _strong_maxima(grid, sim_prof), _strong_maxima(grid, tgt_prof)
    if sim_max.size == 0 or tgt_max.size == 0:
        return float("inf")
    sim_top, tgt_top = grid[int(np.argmax(sim_prof))], grid[int(np.argmax(tgt_prof))]
    return float(max(np.abs(sim_max - tgt_top).min(), np.abs(tgt_max - sim_top).min()))


def verify_against_target(
    sim_peaks: list[dict[str, Any]],
    target_peaks: list[dict[str, float]],
    tolerance_deg: float,
    tt_min: float,
    tt_max: float,
) -> tuple[str, dict[str, Any]]:
    if not sim_peaks or not target_peaks:
        return "POLYMORPH_MISMATCH", {"error": "Empty simulated or target peak list."}

    # Old rule, kept in the output for comparison: position difference of the two single strongest
    # list entries. It flips between near-equal reflections, so it is no longer used for the verdict.
    sim_primary = max(sim_peaks, key=lambda p: p["relative_intensity"])
    tgt_primary = max(target_peaks, key=lambda p: p["relative_intensity"])
    argmax_delta = abs(sim_primary["two_theta_deg"] - tgt_primary["two_theta_deg"])
    primary_delta = _strongest_peak_delta(sim_peaks, target_peaks, tt_min, tt_max)

    major_targets = [p for p in target_peaks if p["relative_intensity"] >= 15.0] or target_peaks
    active_sim = [p for p in sim_peaks if p["relative_intensity"] >= 5.0]

    matched_details = []
    matched_count = 0
    for tp in major_targets:
        if active_sim:
            best_sp = min(active_sim, key=lambda sp: abs(sp["two_theta_deg"] - tp["two_theta_deg"]))
            delta = abs(best_sp["two_theta_deg"] - tp["two_theta_deg"])
            hit = delta <= tolerance_deg
        else:
            best_sp = None
            delta = float("inf")
            hit = False
        if hit:
            matched_count += 1
        matched_details.append(
            {
                "target_two_theta_deg": round(tp["two_theta_deg"], 4),
                "target_intensity": round(tp["relative_intensity"], 2),
                "nearest_sim_two_theta_deg": best_sp["two_theta_deg"] if best_sp else None,
                "delta_deg": round(delta, 4) if np.isfinite(delta) else None,
                "matched": hit,
            }
        )

    recall = matched_count / len(major_targets)
    cosine = _broadened_cosine(sim_peaks, target_peaks, tt_min, tt_max)
    is_match = (
        primary_delta <= tolerance_deg
        and recall >= 0.75
        and cosine >= 0.75
    )
    verdict = "MATCH" if is_match else "POLYMORPH_MISMATCH"
    return verdict, {
        "tolerance_deg": tolerance_deg,
        "target_primary_two_theta_deg": round(tgt_primary["two_theta_deg"], 4),
        "simulated_primary_two_theta_deg": round(sim_primary["two_theta_deg"], 4),
        "primary_peak_delta_deg": round(primary_delta, 4) if np.isfinite(primary_delta) else None,
        "primary_peak_rule": (
            f"on the broadened profiles (sigma 0.12 deg): the highest point of each needs a maximum of at least "
            f"{int(100 * STRONG_PEAK_FRACTION)}% height in the other; larger of the two distances"
        ),
        "strongest_entry_delta_deg_old_rule": round(argmax_delta, 4),
        "major_target_peaks_count": len(major_targets),
        "matched_major_peaks_count": matched_count,
        "peak_match_recall": round(recall, 4),
        "profile_cosine_similarity": round(cosine, 4),
        "peak_comparisons": matched_details,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Simulate Cu-Kalpha powder XRD pattern and verify polymorph reflections.")
    parser.add_argument("--input", required=True, help="Input crystal structure (.cif, POSCAR, or .json).")
    parser.add_argument("--output", required=True, help="Required output JSON file path.")
    parser.add_argument("--wavelength", default="1.5406", help="X-ray wavelength in Angstrom or pymatgen code (default: 1.5406 Cu-Ka1).")
    parser.add_argument("--two-theta-min", type=float, default=5.0, help="Minimum 2theta angle in degrees (default: 5.0).")
    parser.add_argument("--two-theta-max", type=float, default=90.0, help="Maximum 2theta angle in degrees (default: 90.0).")
    parser.add_argument("--top-k", type=int, default=10, help="Number of highest-intensity reflections to summarize (default: 10).")
    parser.add_argument("--target-peaks", default=None, help="Optional JSON or CSV file of target diffraction peaks.")
    parser.add_argument("--target-structure", default=None, help="Optional reference polymorph structure (.cif/POSCAR/.json) to match against.")
    parser.add_argument("--tolerance-deg", type=float, default=0.15, help="2theta peak matching tolerance in degrees (default: 0.15).")
    args = parser.parse_args(argv)

    in_path = Path(args.input)
    wl = _parse_wavelength(args.wavelength)
    struct = _load_structure(in_path)
    peaks = _extract_peaks(struct, wl, args.two_theta_min, args.two_theta_max)
    top_peaks = sorted(peaks, key=lambda p: (-p["relative_intensity"], p["two_theta_deg"]))[: args.top_k]
    primary_peak = top_peaks[0] if top_peaks else None

    target_meta: dict[str, Any] | None = None
    verdict = "SIMULATED"
    gate_action = "PATTERNS_EXTRACTED"
    target_sha = None

    if args.target_peaks or args.target_structure:
        if args.target_peaks:
            tpath = Path(args.target_peaks)
            target_sha = _sha256(tpath)
            tpeaks = _load_target_peaks(tpath)
        else:
            tpath = Path(args.target_structure)
            target_sha = _sha256(tpath)
            tstruct = _load_structure(tpath)
            tpeaks = [
                {"two_theta_deg": p["two_theta_deg"], "relative_intensity": p["relative_intensity"]}
                for p in _extract_peaks(tstruct, wl, args.two_theta_min, args.two_theta_max)
            ]
        verdict, target_meta = verify_against_target(
            sim_peaks=peaks,
            target_peaks=tpeaks,
            tolerance_deg=args.tolerance_deg,
            tt_min=args.two_theta_min,
            tt_max=args.two_theta_max,
        )
        gate_action = "CONFIRM_POLYMORPH" if verdict == "MATCH" else "POLYMORPH_MISMATCH"

    script_path = Path(__file__).resolve()
    result = {
        "skill": "xrd-pattern-check",
        "version": "0.4.1",
        "verdict": verdict,
        "rd_gate_action": gate_action,
        "structure_summary": {
            "reduced_formula": struct.composition.reduced_formula,
            "num_sites": len(struct),
            "volume_ang3": round(float(struct.volume), 4),
        },
        "diffraction_settings": {
            "wavelength_angstrom": float(XRDCalculator(wavelength=wl).wavelength),
            "wavelength_arg": args.wavelength,
            "two_theta_range_deg": [args.two_theta_min, args.two_theta_max],
            "total_reflections_in_range": len(peaks),
        },
        "primary_peak": primary_peak,
        "top_peaks": top_peaks,
        "target_verification": target_meta,
        "provenance": {
            "input_path": str(in_path),
            "input_sha256": _sha256(in_path),
            "target_sha256": target_sha,
            "script_sha256": _sha256(script_path),
            "reproduction_level": "forward-simulation",
            "packages": {
                "pymatgen": getattr(pymatgen, "__version__", "2026.10.24"),
                "numpy": np.__version__,
            },
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        },
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    p2t = primary_peak["two_theta_deg"] if primary_peak else "none"
    print(f"[xrd-pattern-check] {verdict} (primary_2theta={p2t} deg, peaks={len(peaks)}) -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
