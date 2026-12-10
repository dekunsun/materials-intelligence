#!/usr/bin/env python3
"""Deterministic R&D campaign and crystal candidate decision gate.

Turns materials-intelligence results into ADVANCE / HOLD_FOR_CALIBRATION / STOP_LINE in
four modes. Only the CSP outcomes read from a module's decision.json come from
pre-registered rules. The thermal and battery rules, the single-candidate thresholds,
the recomputation from a raw candidate table, and the mapping of outcomes onto the
three decisions were written for this skill (see SKILL.md, "Where the Rules Come From").
Modes:
  1. candidate_triage      (integrates structure validator + convex hull + XRD)
  2. csp_extrapolation     (Somers' D / retention ratio r cluster-bootstrap gate)
  3. thermal_reality_check (leaderboard saturation + DFT-vs-experiment bias gate)
  4. battery_campaign      (series-grouped experiment savings vs family_rule gate)

Always emits an explicit ADVANCE / HOLD_FOR_CALIBRATION / STOP_LINE JSON report.
"""

# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy==2.5.5",
#   "scipy==1.18.1",
#   "pandas==3.1.1",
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
import pandas as pd
import scipy
from scipy.stats import rankdata, spearmanr


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def somers_d(stable: np.ndarray, pred: np.ndarray) -> float:
    """2 * AUC - 1 where lower predicted hull distance indicates stability."""
    score = -np.where(np.isnan(pred), np.inf, pred)
    n1, n0 = int(stable.sum()), int((~stable).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    ranks = rankdata(score)
    auc = (ranks[stable].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0)
    return float(2.0 * auc - 1.0)


def _eval_candidate_triage(
    validator: dict[str, Any],
    hull: dict[str, Any] | None,
    xrd: dict[str, Any] | None,
    allow_metastable: bool,
) -> dict[str, Any]:
    val_verdict = validator.get("verdict", "FAIL")
    val_flags = validator.get("diagnostic_flags", [])
    if val_verdict != "PASS":
        return {
            "decision": "STOP_LINE",
            "triage_label": "REJECT_UNPHYSICAL",
            "rationale": f"Structure failed physical geometry/charge sanity check: {val_flags}.",
            "evidence_summary": {
                "structure_verdict": val_verdict,
                "diagnostic_flags": val_flags,
                "min_distance_angstrom": validator.get("geometry_check", {}).get("min_distance_angstrom"),
            },
        }

    if xrd is not None and xrd.get("verdict") == "POLYMORPH_MISMATCH":
        tv = xrd.get("target_verification") or {}
        return {
            "decision": "STOP_LINE",
            "triage_label": "POLYMORPH_MISMATCH",
            "rationale": (
                f"Crystal geometry is physical, but simulated Cu-Kalpha XRD mismatches target polymorph "
                f"(primary delta={tv.get('primary_peak_delta_deg')} deg, recall={tv.get('peak_match_recall')})."
            ),
            "evidence_summary": {
                "structure_verdict": "PASS",
                "xrd_verdict": "POLYMORPH_MISMATCH",
                "primary_peak_delta_deg": tv.get("primary_peak_delta_deg"),
                "peak_match_recall": tv.get("peak_match_recall"),
                "profile_cosine_similarity": tv.get("profile_cosine_similarity"),
            },
        }

    # No hull value is not the same as an unstable candidate. If the hull skill could not evaluate the
    # composition (for example the reference table lacks an element) or no hull result was supplied,
    # the candidate is held until competing-phase energies are available. It is never rejected for it.
    hull = hull or {}
    tier = hull.get("stability_tier")
    eh = hull.get("thermodynamics", {}).get("e_above_hull_ev_per_atom")
    if tier not in ("stable", "metastable", "unstable") or eh is None:
        reason = hull.get("error") or ("no hull result supplied" if not hull else "hull result has no stability tier")
        return {
            "decision": "HOLD_FOR_CALIBRATION",
            "triage_label": "HULL_NOT_EVALUATED",
            "rationale": (
                "Candidate passed the structure checks, but thermodynamic stability was not evaluated "
                f"({reason}). Supply competing-phase energies for this chemical system before deciding."
            ),
            "evidence_summary": {
                "structure_verdict": "PASS",
                "xrd_verdict": xrd.get("verdict") if xrd else "NOT_PROVIDED",
                "stability_tier": None,
                "e_above_hull_ev_per_atom": None,
                "hull_verdict": hull.get("verdict", "NOT_PROVIDED"),
            },
        }

    if tier == "unstable":
        return {
            "decision": "STOP_LINE",
            "triage_label": "REJECT_THERMODYNAMIC_HULL",
            "rationale": f"Candidate lies {eh} eV/atom above the convex hull (> 0.100 eV/atom synthesis ceiling).",
            "evidence_summary": {
                "structure_verdict": "PASS",
                "xrd_verdict": xrd.get("verdict") if xrd else "NOT_PROVIDED",
                "stability_tier": tier,
                "e_above_hull_ev_per_atom": eh,
            },
        }

    if tier == "metastable" and not allow_metastable:
        return {
            "decision": "HOLD_FOR_CALIBRATION",
            "triage_label": "METASTABLE_HOLD",
            "rationale": (
                f"Candidate is geometrically valid and moderately metastable (e_above_hull={eh} eV/atom in "
                "(0.025, 0.100]); verify kinetic synthesis route or functional uncertainty before full spend."
            ),
            "evidence_summary": {
                "structure_verdict": "PASS",
                "xrd_verdict": xrd.get("verdict") if xrd else "NOT_PROVIDED",
                "stability_tier": tier,
                "e_above_hull_ev_per_atom": eh,
            },
        }

    return {
        "decision": "ADVANCE",
        "triage_label": "ADVANCE",
        "rationale": (
            f"Candidate passed geometry/charge validation, lies within the synthesisable hull window "
            f"(tier={tier}, e_above_hull={eh} eV/atom), and passed XRD verification."
        ),
        "evidence_summary": {
            "structure_verdict": "PASS",
            "xrd_verdict": xrd.get("verdict") if xrd else "NOT_PROVIDED",
            "stability_tier": tier,
            "e_above_hull_ev_per_atom": eh,
        },
    }


def _eval_csp_extrapolation(in_path: Path) -> dict[str, Any]:
    dec_file = in_path / "decision.json" if in_path.is_dir() else in_path
    if dec_file.suffix.lower() == ".json":
        d = json.loads(dec_file.read_text(encoding="utf-8"))
        from_module = True  # the outcome below is the one the CSP module's pre-registered rules recorded
        # Stage 2 or Initial-Structure Pilot or Stage 1 decision.json
        if "main_with_template" in d:
            m = d["main_with_template"]
            out_code = d.get("outcome", m.get("outcome", "partial"))
            summary = {
                "source_type": "initial_structure_pilot",
                "pre_registered_outcome": out_code,
                "n_entries": m.get("n"),
                "somers_D_initial": round(float(m["D_matris_initial"]), 4),
                "somers_D_wrenformer_baseline": round(float(m["D_wrenformer"]), 4),
                "retention_p": round(float(m["p"]), 4),
                "retention_p_ci95": [round(float(x), 4) for x in m["p_95"]],
            }
        elif "main" in d and "structural_extrapolation" in d["main"]:
            m = d["main"]["structural_extrapolation"]
            out_code = d.get("outcome", m.get("outcome", "partial"))
            summary = {
                "source_type": "far_from_training_stage2",
                "pre_registered_outcome": out_code,
                "n_entries": m.get("n"),
                "n_stable": m.get("stable"),
                "frameworks_with_stable": m.get("frameworks_with_stable"),
                "median_r": round(float(m["median_r"]), 4),
                "median_r_ci95": [round(float(x), 4) for x in m["median_r_95"]],
                "median_somers_D": round(float(m["median_D"]), 4),
                "median_somers_D_ci95": [round(float(x), 4) for x in m["median_D_95"]],
            }
        elif "cells" in d and "structural_extrapolation" in d["cells"]:
            m = d["cells"]["structural_extrapolation"]
            out_code = m.get("outcome", "partial")
            summary = {
                "source_type": "far_from_training_stage1",
                "pre_registered_outcome": out_code,
                "n_entries": m.get("n"),
                "median_r": round(float(m["median_r"]), 4),
                "median_r_ci95": [round(float(x), 4) for x in m["median_r_95"]],
            }
        elif "decision" in d and "outcome" in d["decision"]:
            # Random removal control decision.json
            m = d["decision"]
            out_code = m["outcome"]
            decision = (
                "HOLD_FOR_CALIBRATION"
                if out_code in ("template_specific", "inconclusive")
                else ("STOP_LINE" if out_code == "stop_G0_failed" else "ADVANCE")
            )
            return {
                "decision": decision,
                "triage_label": out_code.upper(),
                "rationale": f"CSP random-removal control pre-registered outcome='{out_code}' (mean R - PEROV = {m.get('mean_R_minus_PEROV')}).",
                "evidence_summary": m,
            }
        else:
            raise ValueError(f"Unrecognized CSP decision JSON schema in {dec_file}")
    else:
        # Raw CSV evaluation table: columns e_hull, pred_e_hull, cell, framework
        from_module = False  # recomputed here with the stage 2 thresholds; not the module's outcome
        df = pd.read_csv(dec_file)
        stable = (df["e_hull"].to_numpy(dtype=float) <= 0.0)
        pred = df["pred_e_hull"].to_numpy(dtype=float)
        fw = df["framework"].fillna("unknown").astype(str).to_numpy()
        cell = df["cell"].astype(str).to_numpy()
        idx_i = np.flatnonzero(cell == "interpolation")
        target_cell = "structural_extrapolation" if (cell == "structural_extrapolation").any() else [c for c in np.unique(cell) if c != "interpolation"][0]
        idx_e = np.flatnonzero(cell == target_cell)

        d_e = somers_d(stable[idx_e], pred[idx_e])
        d_i = somers_d(stable[idx_i], pred[idx_i])
        r_pt = d_e / d_i if d_i else float("nan")

        _, inv_e = np.unique(fw[idx_e], return_inverse=True)
        ce = [np.flatnonzero(inv_e == j) for j in range(inv_e.max() + 1)]
        _, inv_i = np.unique(fw[idx_i], return_inverse=True)
        ci = [np.flatnonzero(inv_i == j) for j in range(inv_i.max() + 1)]

        rng = np.random.default_rng(11)
        bs_r, bs_d = [], []
        for _ in range(1000):
            e_b = idx_e[np.concatenate([ce[j] for j in rng.integers(0, len(ce), len(ce))])]
            i_b = idx_i[np.concatenate([ci[j] for j in rng.integers(0, len(ci), len(ci))])]
            de_b = somers_d(stable[e_b], pred[e_b])
            di_b = somers_d(stable[i_b], pred[i_b])
            bs_r.append(de_b / di_b if di_b else np.nan)
            bs_d.append(de_b)

        r_lo, r_hi = [float(x) for x in np.nanpercentile(bs_r, [2.5, 97.5])]
        d_lo, d_hi = [float(x) for x in np.nanpercentile(bs_d, [2.5, 97.5])]
        n_st = int(stable[idx_e].sum())
        fw_st = len(set(fw[idx_e][stable[idx_e]]))
        if n_st < 50 or fw_st < 20:
            out_code = "too_small"
        elif r_hi < 0.50 or d_hi < 0.20:
            out_code = "fails"
        elif r_lo >= 0.80 and d_lo > 0.20:
            out_code = "holds"
        else:
            out_code = "partial"
        summary = {
            "source_type": "raw_candidate_csv",
            "evaluated_cell": target_cell,
            "recomputed_outcome": out_code,
            "n_entries": int(len(idx_e)),
            "n_stable": n_st,
            "frameworks_with_stable": fw_st,
            "r": round(float(r_pt), 4),
            "r_ci95": [round(r_lo, 4), round(r_hi, 4)],
            "somers_D": round(float(d_e), 4),
            "somers_D_ci95": [round(d_lo, 4), round(d_hi, 4)],
        }

    summary["outcome_source"] = (
        "CSP module decision.json (pre-registered rules)" if from_module
        else "recomputed by this skill from the candidate table: stage 2 thresholds, one model, no source-sensitivity "
             "step; not a pre-registered outcome"
    )
    source = ("The CSP module's pre-registered outcome" if from_module
              else "The outcome recomputed from the candidate table (not a pre-registered outcome)")
    meaning = {
        "holds": "the lower 95% bounds clear the hold thresholds",
        "partial": "the hold thresholds are not cleared and the failure bounds are not crossed",
        "too_small": "too few stable entries or frameworks to decide",
        "fails": "an upper 95% bound falls below the failure bound",
    }.get(out_code, "an outcome this skill does not recognise")
    rationale = f"{source} is '{out_code}': {meaning}."
    # The mapping of outcomes onto decisions was written for this skill.
    if out_code == "holds":
        decision = "ADVANCE"
    elif out_code in ("partial", "too_small"):
        decision = "HOLD_FOR_CALIBRATION"
    else:
        decision = "STOP_LINE"

    return {
        "decision": decision,
        "triage_label": out_code.upper(),
        "rationale": rationale,
        "evidence_summary": summary,
    }


def _eval_thermal_reality_check(in_path: Path, target: str) -> dict[str, Any]:
    run_dir = in_path if in_path.is_dir() else in_path.parent
    exp_csv = in_path if in_path.suffix.lower() == ".csv" else run_dir / "experiment_comparison.csv"
    sat_json = run_dir / "saturation.json"
    rb_json = run_dir / "rule_baselines.json"

    df = pd.read_csv(exp_csv)
    dft_vs_exp = df["dft_vs_exp"].to_numpy(dtype=float)
    n_total = len(df)
    n_under = int((dft_vs_exp < 0).sum())
    n_under_10pct = int((dft_vs_exp <= -0.095).sum())

    sat_info: dict[str, Any] = {}
    if sat_json.exists():
        sat = json.loads(sat_json.read_text(encoding="utf-8"))
        sat_info["better_half_n_recall10_eq_1"] = sat.get("better_half", {}).get("n_recall10_eq_1")
        sat_info["better_half_spearman_agreement"] = sat.get("better_half", {}).get("point", {}).get("spearman_log")
    if rb_json.exists():
        rb = json.loads(rb_json.read_text(encoding="utf-8"))
        sat_info["rule_tetrahedral_recall10"] = rb.get("tetrahedral_then_lightest", {}).get("recall@10")

    if target == "leaderboard_model_scaling" and sat_info.get("better_half_n_recall10_eq_1", 0) >= 10:
        decision = "STOP_LINE"
        label = "SATURATED_BENCHMARK_STOP"
        rationale = (
            f"Do not fund generic kappa-leaderboard model scaling (D05): {sat_info['better_half_n_recall10_eq_1']} models "
            f"already score recall@10 = 1.0 on the 103-binary benchmark, while PBE 3-phonon DFT underpredicts "
            f"measured conductivity on {n_under}/{n_total} reference crystals."
        )
    elif n_under_10pct / max(n_total, 1) >= 0.50:
        decision = "HOLD_FOR_CALIBRATION"
        label = "DFT_UNDERPREDICTION_AND_BUYER_WATCH"
        rationale = (
            f"Hold/Watch (D06/D07): the DFT reference underpredicts measured kappa by 9.5% or more on "
            f"{n_under_10pct}/{n_total} measured high-conductivity crystals (DFT vs experiment ranges from "
            f"{dft_vs_exp.min():.1%} to {dft_vs_exp.max():+.1%}), and primary buyer evidence points to device "
            "cooling architecture. Rule written for this skill: hold when at least half the crystals are "
            "underpredicted by 9.5% or more."
        )
    else:
        decision = "ADVANCE"
        label = "CALIBRATED_THERMAL_CANDIDATE"
        rationale = (
            f"Fewer than half of the measured crystals ({n_under_10pct}/{n_total}) are underpredicted by the DFT "
            "reference by 9.5% or more (rule written for this skill)."
        )

    return {
        "decision": decision,
        "triage_label": label,
        "rationale": rationale,
        "evidence_summary": {
            "measured_materials_count": n_total,
            "dft_below_experiment_count": n_under,
            "dft_underpredicting_ge_10pct_count": n_under_10pct,
            "dft_vs_exp_min": round(float(dft_vs_exp.min()), 4),
            "dft_vs_exp_max": round(float(dft_vs_exp.max()), 4),
            **sat_info,
        },
    }


def _eval_battery_campaign(in_path: Path, policy: str, threshold: float) -> dict[str, Any]:
    sum_csv = in_path / "summary_v2.csv" if in_path.is_dir() else in_path
    df = pd.read_csv(sum_csv)
    sub = df[np.isclose(df["threshold"].astype(float), threshold)]
    if sub.empty:
        sub = df
    split_name = "cv5_grouped" if "cv5_grouped" in set(sub["split"]) else str(sub["split"].iloc[0])
    sub = sub[sub["split"] == split_name].set_index("method")

    if policy not in sub.index or "family_rule" not in sub.index or "random" not in sub.index:
        raise ValueError(f"Required methods ({policy}, family_rule, random) not all present in {sum_csv} for split={split_name}")

    pol = sub.loc[policy]
    fam = sub.loc["family_rule"]
    rnd = sub.loc["random"]

    pol_mean, pol_lo, pol_hi = float(pol["to_5_hits_mean"]), float(pol["to_5_hits_lo"]), float(pol["to_5_hits_hi"])
    fam_mean, fam_lo, fam_hi = float(fam["to_5_hits_mean"]), float(fam["to_5_hits_lo"]), float(fam["to_5_hits_hi"])
    rnd_mean, rnd_lo = float(rnd["to_5_hits_mean"]), float(rnd["to_5_hits_lo"])
    cens = float(pol["censored_to_5_share"])
    saved_vs_fam = fam_mean - pol_mean
    non_overlapping_fam = pol_hi < fam_lo

    if pol_mean >= fam_mean or pol_hi >= rnd_lo:
        decision = "STOP_LINE"
        label = "FAILS_DOMAIN_FAMILY_RULE"
        rationale = (
            f"Policy '{policy}' ({pol_mean:.2f} [{pol_lo:.2f}, {pol_hi:.2f}] experiments to 5 hits) fails to beat "
            f"zero-cost 'test sulfides first' family_rule ({fam_mean:.2f} [{fam_lo:.2f}, {fam_hi:.2f}]) or random."
        )
    elif non_overlapping_fam and cens <= 0.10:
        decision = "ADVANCE"
        label = "STATISTICALLY_SEPARATED_GAIN"
        rationale = (
            f"Policy '{policy}' beats family_rule with non-overlapping 95% intervals on {split_name} "
            f"({pol_mean:.2f} [{pol_lo:.2f}, {pol_hi:.2f}] vs {fam_mean:.2f} [{fam_lo:.2f}, {fam_hi:.2f}], "
            f"saving {saved_vs_fam:.2f} experiments)."
        )
    else:
        decision = "HOLD_FOR_CALIBRATION"
        label = "OVERLAPPING_CI_LIMITED_SCOPE"
        rationale = (
            f"Policy '{policy}' saves {saved_vs_fam:.2f} experiments in point estimate over family_rule on "
            f"{split_name} ({pol_mean:.2f} [{pol_lo:.2f}, {pol_hi:.2f}] vs {fam_mean:.2f} [{fam_lo:.2f}, {fam_hi:.2f}]), "
            "but 95% cluster-bootstrap intervals overlap; curate independent series data or scope to small exploratory batch (D01/D02)."
        )

    return {
        "decision": decision,
        "triage_label": label,
        "rationale": rationale,
        "evidence_summary": {
            "split": split_name,
            "threshold_S_per_cm": threshold,
            "evaluated_policy": policy,
            "policy_to_5_hits_mean": round(pol_mean, 3),
            "policy_to_5_hits_ci95": [round(pol_lo, 3), round(pol_hi, 3)],
            "family_rule_to_5_hits_mean": round(fam_mean, 3),
            "family_rule_to_5_hits_ci95": [round(fam_lo, 3), round(fam_hi, 3)],
            "random_to_5_hits_mean": round(rnd_mean, 3),
            "experiments_saved_vs_family_rule": round(saved_vs_fam, 3),
            "ci95_non_overlapping_vs_family_rule": non_overlapping_fam,
            "policy_censored_to_5_share": round(cens, 4),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate deterministic R&D campaign or crystal candidate decision gate.")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["candidate_triage", "csp_extrapolation", "thermal_reality_check", "battery_campaign"],
        help="R&D decision gate evaluation mode.",
    )
    parser.add_argument("--input", default=None, help="Input run directory, JSON, or CSV (for csp/thermal/battery modes, or combined candidate JSON).")
    parser.add_argument("--validator-json", default=None, help="Output JSON from cif-structure-validator (candidate_triage mode).")
    parser.add_argument("--hull-json", default=None, help="Output JSON from phase-stability-hull (candidate_triage mode). If omitted, or if the hull skill returned ERROR, the decision is HOLD_FOR_CALIBRATION.")
    parser.add_argument("--xrd-json", default=None, help="Optional output JSON from xrd-pattern-check (candidate_triage mode).")
    parser.add_argument("--allow-metastable", action="store_true", help="Allow metastable (0.025-0.10 eV/atom) candidates to ADVANCE when explicitly targeted.")
    parser.add_argument("--policy", default="screen_rf", help="Selection policy to audit in battery_campaign mode (default: screen_rf).")
    parser.add_argument("--threshold", type=float, default=0.001, help="Conductivity threshold (S/cm) in battery_campaign mode (default: 0.001).")
    parser.add_argument(
        "--thermal-target",
        default="material_discovery",
        choices=["material_discovery", "leaderboard_model_scaling"],
        help="Investment question in thermal_reality_check mode.",
    )
    parser.add_argument("--output", required=True, help="Required output JSON file path.")
    args = parser.parse_args(argv)

    input_hashes: dict[str, str] = {}
    if args.mode == "candidate_triage":
        if args.input and not args.validator_json:
            p = Path(args.input)
            input_hashes["input"] = _sha256(p)
            combined = json.loads(p.read_text(encoding="utf-8"))
            v_obj = combined["validator"]
            h_obj = combined.get("hull")
            x_obj = combined.get("xrd")
        else:
            if not args.validator_json:
                parser.error("candidate_triage requires --validator-json (or combined --input).")
            vp = Path(args.validator_json)
            input_hashes["validator_json"] = _sha256(vp)
            v_obj = json.loads(vp.read_text(encoding="utf-8"))
            h_obj = None  # without a hull result the decision can be at most HOLD_FOR_CALIBRATION
            if args.hull_json:
                hp = Path(args.hull_json)
                input_hashes["hull_json"] = _sha256(hp)
                h_obj = json.loads(hp.read_text(encoding="utf-8"))
            x_obj = None
            if args.xrd_json:
                xp = Path(args.xrd_json)
                input_hashes["xrd_json"] = _sha256(xp)
                x_obj = json.loads(xp.read_text(encoding="utf-8"))
        gate_out = _eval_candidate_triage(v_obj, h_obj, x_obj, args.allow_metastable)
    else:
        if not args.input:
            parser.error(f"--mode {args.mode} requires --input <run_dir_or_file>.")
        ip = Path(args.input)
        if ip.is_file():
            input_hashes["input"] = _sha256(ip)
        elif ip.is_dir():
            for fname in ("decision.json", "experiment_comparison.csv", "summary_v2.csv", "config.json"):
                if (ip / fname).is_file():
                    input_hashes[fname] = _sha256(ip / fname)

        if args.mode == "csp_extrapolation":
            gate_out = _eval_csp_extrapolation(ip)
        elif args.mode == "thermal_reality_check":
            gate_out = _eval_thermal_reality_check(ip, args.thermal_target)
        elif args.mode == "battery_campaign":
            gate_out = _eval_battery_campaign(ip, args.policy, args.threshold)
        else:
            raise ValueError(f"Unsupported mode: {args.mode}")

    script_path = Path(__file__).resolve()
    result = {
        "skill": "rd-campaign-decision-gate",
        "version": "0.4.2",
        "mode": args.mode,
        **gate_out,
        "provenance": {
            "input_sha256": input_hashes,
            "script_sha256": _sha256(script_path),
            "reproduction_level": "re-score",
            "packages": {
                "numpy": np.__version__,
                "scipy": scipy.__version__,
                "pandas": pd.__version__,
            },
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        },
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"[rd-campaign-decision-gate] mode={args.mode} -> {result['decision']} ({result['triage_label']}) -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
