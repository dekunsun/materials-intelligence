#!/usr/bin/env python3
"""Trial of the four v0.4 skills on real crystal-structure-prediction (CSP) output.

What it does
------------
Takes the 880 candidate structures of a committed CSP run (2 arms x 11 targets x 20 candidates,
before and after relaxation; default: results/csp_g0_score_20261122T174350Z) and

  1. runs `cif-structure-validator` and `xrd-pattern-check` on every candidate through the
     documented command line (one subprocess per call, exactly as SKILL.md shows);
  2. labels every candidate with the rule this project already used to score that run
     (StructureMatcher against the T180 reference structure, imported from src/csp/g0/score.py),
     so the labels do NOT come from the skills under test;
  3. for the top-ranked relaxed candidate of each target, runs the whole chain
     validator -> phase-stability-hull -> xrd-pattern-check -> rd-campaign-decision-gate,
     with the energy per atom recorded in that run's relax_report.json.

It replaces the 20-crystal ablation (results/superseded_antigravity_v04_eval_circular_labels),
whose expected answers were computed by the skills themselves.

Status: exploratory. The questions and the summary tables were chosen after a first look at the
data; nothing here was pre-registered.

Needs: the reference CIFs under data/raw/csp_ablation/T180_refs (public; fetched by
src/csp/fetch_csp_ablation.py, not committed).

Usage (repository root):
    .venv/bin/python evals/run_skills_csp_trial.py
    .venv/bin/python evals/run_skills_csp_trial.py --run-dir results/csp_r_eval_20261124T0335Z   # another CSP run
    .venv/bin/python evals/run_skills_csp_trial.py --runner uv      # call the skills with `uv run`
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from pymatgen.core import Structure

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "validator": "skills/cif-structure-validator/scripts/validate_structure.py",
    "hull": "skills/phase-stability-hull/scripts/evaluate_hull.py",
    "xrd": "skills/xrd-pattern-check/scripts/simulate_xrd.py",
    "gate": "skills/rd-campaign-decision-gate/scripts/evaluate_gate.py",
}
ARMS: tuple[str, ...] = ()  # the arms of the run, found in main(): sub-folders that hold raw/ and relaxed/
STAGES = ("raw", "relaxed")

# The project's own scoring rule: one matcher object and one space-group helper, reused as they are.
_spec = importlib.util.spec_from_file_location("g0_score", ROOT / "src/csp/g0/score.py")
g0_score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g0_score)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def call_skill(runner: list[str], skill: str, args: list[str]) -> int:
    """Run one skill script from the repository root, the way SKILL.md documents it."""
    return subprocess.run(runner + [SKILLS[skill]] + args, cwd=ROOT, capture_output=True, text=True).returncode


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def per_candidate(job, runner, ref_dir: Path, tmp: Path) -> dict:
    arm, stage, mid, cif = job
    rel = str(cif.relative_to(ROOT))
    ref = ref_dir / f"{mid}.cif"
    tag = f"{arm}_{stage}_{mid}_{cif.stem}"
    vj, xj = tmp / f"{tag}.val.json", tmp / f"{tag}.xrd.json"
    row = dict(arm=arm, stage=stage, material_id=mid, candidate=cif.stem)
    row["val_exit"] = call_skill(runner, "validator", ["--input", rel, "--output", str(vj)])
    row["xrd_exit"] = call_skill(runner, "xrd", ["--input", rel, "--target-structure", str(ref),
                                                 "--tolerance-deg", "0.15", "--output", str(xj)])
    v, x = read_json(vj), read_json(xj)
    geo, tv = v.get("geometry_check", {}), x.get("target_verification", {})
    worst_clash = (geo.get("clashing_pairs") or [{}])[0]  # v0.4.1 on: the pairs that break the rule
    row.update(
        val_verdict=v.get("verdict", "NO_JSON"),
        val_flags="|".join(v.get("diagnostic_flags", [])),
        formula=v.get("structure_summary", {}).get("reduced_formula"),
        min_dist=geo.get("min_distance_angstrom"),
        min_pair="-".join(geo.get("min_pair") or []),
        min_pair_ratio=geo.get("min_radius_ratio"),
        skill_spacegroup=v.get("symmetry", {}).get("spacegroup_number"),
        skill_spacegroup_loose=v.get("symmetry", {}).get("loose", {}).get("spacegroup_number"),
        val_warnings="|".join(v.get("warnings", [])),
        listed_clash_pair="-".join(worst_clash.get("pair") or []),
        listed_clash_ratio=worst_clash.get("radius_ratio"),
        listed_clash_dist=worst_clash.get("distance_angstrom"),
        xrd_verdict=x.get("verdict", "NO_JSON"),
        xrd_primary_delta=tv.get("primary_peak_delta_deg"),
        xrd_recall=tv.get("peak_match_recall"),
        xrd_cosine=tv.get("profile_cosine_similarity"),
    )
    # Label from the project's scoring rule (src/csp/g0/score.py), independent of the skills.
    gt = Structure.from_file(ref).get_primitive_structure(tolerance=0.01)
    s = Structure.from_file(cif)
    ref_sg = g0_score.sg(gt)
    row.update(
        ref_formula=gt.composition.reduced_formula,
        ref_spacegroup=ref_sg,
        matches_reference=bool(g0_score.M.fit(gt, s)),
        same_spacegroup=g0_score.sg(s) == ref_sg,
        volume_ratio=round((s.volume / len(s)) / (gt.volume / len(gt)), 4),
    )
    return row


def chain_for_target(arm: str, mid: str, run_dir: Path, ref_dir: Path, runner, tmp: Path) -> dict:
    """Full four-skill chain on the top-ranked relaxed candidate of one target."""
    d = run_dir / arm / "relaxed" / mid
    report = read_json(d / "relax_report.json")
    top = min(report["candidates"], key=lambda c: c["rank"])
    cif = next(d.glob(f"rank{top['rank']:02d}_*.cif"))
    rel, ref = str(cif.relative_to(ROOT)), ref_dir / f"{mid}.cif"
    formula = Structure.from_file(cif).composition.reduced_formula
    tag = f"chain_{arm}_{mid}"
    vj, hj, xj, gj = (tmp / f"{tag}.{k}.json" for k in ("val", "hull", "xrd", "gate"))
    call_skill(runner, "validator", ["--input", rel, "--output", str(vj)])
    hull_exit = call_skill(runner, "hull", ["--composition", formula, "--energy-per-atom",
                                            str(top["energy_per_atom_eV"]), "--output", str(hj)])
    call_skill(runner, "xrd", ["--input", rel, "--target-structure", str(ref), "--tolerance-deg", "0.15",
                               "--output", str(xj)])
    gate_exit = call_skill(runner, "gate", ["--mode", "candidate_triage", "--validator-json", str(vj),
                                            "--hull-json", str(hj), "--xrd-json", str(xj), "--output", str(gj)])
    v, h, x, g = (read_json(p) for p in (vj, hj, xj, gj))
    gt = Structure.from_file(ref).get_primitive_structure(tolerance=0.01)
    return dict(
        arm=arm, material_id=mid, candidate=cif.stem, formula=formula,
        energy_per_atom_eV=round(top["energy_per_atom_eV"], 4),
        matches_reference=bool(g0_score.M.fit(gt, Structure.from_file(cif))),
        val_verdict=v.get("verdict"), hull_exit=hull_exit, hull_verdict=h.get("verdict"),
        hull_action=h.get("rd_gate_action"), hull_error=h.get("error"),
        xrd_verdict=x.get("verdict"), gate_exit=gate_exit, gate_decision=g.get("decision"),
        gate_label=g.get("triage_label"), gate_rationale=g.get("rationale"),
    )


def summarise(d: pd.DataFrame, chain: pd.DataFrame) -> dict:
    out: dict = {"n_candidates": int(len(d))}
    matched = d[d.matches_reference]
    out["n_matching_reference"] = int(len(matched))
    out["skill_exit_nonzero"] = {"validator": int((d.val_exit != 0).sum()), "xrd": int((d.xrd_exit != 0).sum())}

    # 1. validator
    val = {}
    for st in STAGES:
        x = d[d.stage == st]
        val[st] = {
            "n": int(len(x)), "fail": int((x.val_verdict == "FAIL").sum()),
            "fail_among_matching": int(((x.val_verdict == "FAIL") & x.matches_reference).sum()),
            "n_matching": int(x.matches_reference.sum()),
            "flags": x[x.val_flags != ""].val_flags.value_counts().to_dict(),
        }
    out["validator"] = val
    charge = d[d.val_flags.str.contains("CHARGE_IMBALANCE")]
    # every candidate of a target has the composition of that target's reference, a known compound
    out["charge_flags"] = {
        "n": int(len(charge)),
        "n_on_reference_composition": int((charge.formula == charge.ref_formula).sum()),
        "same_target_candidates_passing": {
            mid: int(((d.material_id == mid) & (d.val_verdict == "PASS")).sum()) for mid in charge.material_id.unique()
        },
        "same_target_candidates_total": {mid: int((d.material_id == mid).sum()) for mid in charge.material_id.unique()},
    }
    clash = d[d.val_flags.str.contains("STERIC_CLASH")]
    # the rule is: distance < 1.00 A or distance / (sum of covalent radii) < 0.70
    out["clash_flags"] = {
        "n": int(len(clash)),
        "n_where_reported_pair_is_not_a_clash": int(((clash.min_dist >= 1.0) & (clash.min_pair_ratio >= 0.70)).sum()),
        "n_with_a_listed_pair_that_breaks_the_rule": int(((clash.listed_clash_ratio < 0.70)
                                                          | (clash.listed_clash_dist < 1.0)).sum()),
    }
    out["warnings"] = d[d.val_warnings != ""].val_warnings.value_counts().to_dict()
    out["skill_spacegroup_default_symprec"] = {
        st: {
            "n_reported_P1": int((d[d.stage == st].skill_spacegroup == 1).sum()),
            "n": int((d.stage == st).sum()),
            "n_matching_with_reference_spacegroup": int((matched[matched.stage == st].skill_spacegroup
                                                         == matched[matched.stage == st].ref_spacegroup).sum()),
            "n_matching": int((matched.stage == st).sum()),
            "n_matching_with_reference_spacegroup_at_loose_tolerance": int(
                (matched[matched.stage == st].skill_spacegroup_loose == matched[matched.stage == st].ref_spacegroup).sum()),
        } for st in STAGES
    }

    # 2. XRD check against the project's match label
    xrd = {}
    for st in STAGES:
        x = d[d.stage == st]
        m, nm = x[x.matches_reference], x[~x.matches_reference]
        miss = m[m.xrd_verdict != "MATCH"]
        xrd[st] = {
            "matching_called_MATCH": int((m.xrd_verdict == "MATCH").sum()), "n_matching": int(len(m)),
            "not_matching_called_MATCH": int((nm.xrd_verdict == "MATCH").sum()), "n_not_matching": int(len(nm)),
            # peaks agree (recall and profile pass) and only the strongest-peak test fails
            "matching_rejected_on_primary_peak_only": int(((miss.xrd_recall >= 0.75) & (miss.xrd_cosine >= 0.75)
                                                           & (miss.xrd_primary_delta > 0.15)).sum()),
            "matching_rejected_by_target": miss.groupby("material_id").size().to_dict(),
            "volume_ratio_of_matching_median_min_max": [float(m.volume_ratio.median()), float(m.volume_ratio.min()),
                                                        float(m.volume_ratio.max())],
        }
        per_target = x.groupby(["arm", "material_id"]).apply(
            lambda t: pd.Series({"project_fit": bool(t.matches_reference.any()),
                                 "xrd_any_match": bool((t.xrd_verdict == "MATCH").any())}))
        xrd[st]["targets_with_a_hit"] = {
            arm: {"project_rule": int(per_target.loc[arm].project_fit.sum()),
                  "xrd_skill": int(per_target.loc[arm].xrd_any_match.sum()),
                  "disagree": sorted(per_target.loc[arm].index[per_target.loc[arm].project_fit
                                                               != per_target.loc[arm].xrd_any_match])}
            for arm in ARMS
        }
    out["xrd"] = xrd
    # 3. full chain on the top-ranked relaxed candidate of each target
    out["chain"] = {
        "n_targets": int(len(chain)),
        "top_candidate_matches_reference": int(chain.matches_reference.sum()),
        "hull_verdicts": chain.hull_verdict.value_counts(dropna=False).to_dict(),
        "hull_actions": chain.hull_action.value_counts(dropna=False).to_dict(),
        "gate_decisions": chain.gate_decision.value_counts(dropna=False).to_dict(),
        "gate_labels": chain.gate_label.value_counts(dropna=False).to_dict(),
        "gate_decision_by_match": {
            ("matches_reference" if k else "does_not_match"): v.value_counts().to_dict()
            for k, v in chain.groupby("matches_reference").gate_decision
        },
        "stop_line_on_matching_valid_candidate": int(((chain.gate_decision == "STOP_LINE") & chain.matches_reference
                                                      & (chain.val_verdict == "PASS")).sum()),
    }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run-dir", default="results/csp_g0_score_20261122T174350Z")
    ap.add_argument("--ref-dir", default="data/raw/csp_ablation/T180_refs")
    ap.add_argument("--out", default=None, help="default: results/skills_csp_trial_<UTC timestamp>")
    ap.add_argument("--runner", choices=("python", "uv"), default="python",
                    help="python: this interpreter runs the skill scripts; uv: `uv run` resolves their inline deps")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--status", default="exploratory (questions and summary tables chosen after a first look at the "
                    "data; not pre-registered)", help="one line recorded in config.json: how this run should be read")
    a = ap.parse_args()

    run_dir, ref_dir = ROOT / a.run_dir, ROOT / a.ref_dir
    global ARMS
    ARMS = tuple(sorted(d.name for d in run_dir.iterdir() if (d / "raw").is_dir() and (d / "relaxed").is_dir()))
    if not ref_dir.is_dir():
        sys.exit(f"missing {a.ref_dir}: fetch the T180 references first (src/csp/fetch_csp_ablation.py)")
    started = datetime.now(timezone.utc)
    out = ROOT / (a.out or f"results/skills_csp_trial_{started:%Y%m%dT%H%MZ}")
    out.mkdir(parents=True, exist_ok=False)
    runner = ["uv", "run"] if a.runner == "uv" else [sys.executable]

    jobs = [(arm, st, d.name, c) for arm in ARMS for st in STAGES
            for d in sorted((run_dir / arm / st).iterdir()) if d.is_dir() for c in sorted(d.glob("*.cif"))]
    targets = [(arm, d.name) for arm in ARMS for d in sorted((run_dir / arm / "relaxed").iterdir()) if d.is_dir()]
    print(f"{len(jobs)} candidates, {len(targets)} targets", flush=True)

    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(a.workers) as ex:
        tmp = Path(tmp)  # the skills' JSON outputs are read here and not kept
        rows = list(ex.map(lambda j: per_candidate(j, runner, ref_dir, tmp), jobs))
        chain_rows = list(ex.map(lambda t: chain_for_target(*t, run_dir, ref_dir, runner, tmp), targets))
    seconds = round(time.time() - t0, 1)

    d, chain = pd.DataFrame(rows), pd.DataFrame(chain_rows)
    d["val_flags"] = d.val_flags.fillna("")
    d["val_warnings"] = d.val_warnings.fillna("")
    d.to_csv(out / "per_candidate.csv", index=False)
    chain.to_csv(out / "chain_top_candidate.csv", index=False)
    summary = summarise(d, chain)
    summary = {"skill_version": json.loads((ROOT / "plugin.json").read_text())["version"], **summary}
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "skills", "src/csp/g0/score.py"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    from importlib.metadata import version
    config = {
        "what": "Trial of the four v0.4 skills on real CSP output, labelled by the project's own match rule",
        "status": a.status,
        "arms": list(ARMS),
        "input_run": a.run_dir,
        "reference_structures": a.ref_dir + " (public T180 references, not committed)",
        "label_rule": "src/csp/g0/score.py: StructureMatcher(ltol 0.2, stol 0.3, angle_tol 5, primitive cell, scaled, "
                      "no supercell) against the reference primitive cell; space group by spglib at symprec 0.1",
        "skill_settings": "all defaults; xrd-pattern-check with --target-structure <reference> --tolerance-deg 0.15",
        "skill_version": json.loads((ROOT / "plugin.json").read_text())["version"],
        "chain": "top-ranked relaxed candidate per target; energy per atom from that run's relax_report.json (ORB-v3)",
        "runner": a.runner,
        "workers": a.workers,
        "git_commit": git,
        "skills_or_label_rule_modified_since_commit": bool(dirty),
        "script_sha256": {k: sha256(ROOT / v) for k, v in SKILLS.items()} | {
            "label_rule": sha256(ROOT / "src/csp/g0/score.py"), "this_script": sha256(Path(__file__).resolve())},
        "hull_reference_sha256": sha256(ROOT / "skills/phase-stability-hull/references/reference_phases_dft.json"),
        "packages": {"python": sys.version.split()[0], "pymatgen": version("pymatgen"), "spglib": version("spglib"),
                     "pandas": pd.__version__},
        "started_utc": started.isoformat(timespec="seconds"),
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "wall_seconds_skill_calls": seconds,
    }
    (out / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out  # --out may point outside the repository
    print(f"wrote {shown} in {seconds} s")


if __name__ == "__main__":
    main()
