"""Automated contract, packaging, and physics boundary checks for v0.4 Antigravity Materials Skills.

Verifies:
  1. Tier-1 plugin packaging: plugin.json schema (matching google-deepmind/science-skills v1.4.0),
     SKILL.md YAML frontmatter, --output contract documentation, and PEP 723 inline metadata.
  2. Skill 1 (cif-structure-validator): valid crystal PASS, steric clash FAIL, collapsed volume FAIL,
     and aliovalent charge-imbalance FAIL.
  3. Skill 2 (phase-stability-hull): convex-hull ground state (stable -> ADVANCE), metastable polymorph
     (0.025-0.10 eV/atom -> HOLD_FOR_CALIBRATION), and unstable phase (>0.10 eV/atom -> REJECT).
  4. Skill 3 (xrd-pattern-check): exact Cu-Kalpha (1.5406 A) Bragg 2theta angle on Si (111), polymorph
     self-match (MATCH), and rutile-vs-anatase TiO2 disambiguation (POLYMORPH_MISMATCH).
  5. Skill 4 (rd-campaign-decision-gate): candidate_triage, csp_extrapolation, thermal_reality_check,
     and battery_campaign against committed v0.3 results.
  6. End-to-end live `uv run` subprocess execution across all four skill scripts.
  7. Regression checks for the defects found by the CSP trial (hydrogen bonds, named clash pairs,
     uncommon oxidation states, loose symmetry, split XRD reflections, missing hull value).

Usage (repository root):  .venv/bin/python -I tests/check_antigravity_skills.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from pymatgen.core import Lattice, Structure
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "cif-structure-validator": "validate_structure.py",
    "phase-stability-hull": "evaluate_hull.py",
    "xrd-pattern-check": "simulate_xrd.py",
    "rd-campaign-decision-gate": "evaluate_gate.py",
}

bad = 0


def check(cond: bool, msg: str) -> None:
    global bad
    ok = bool(cond)
    bad += not ok
    print(("OK  " if ok else "FAIL"), msg)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def find_uv() -> str:
    uv_bin = shutil.which("uv") or "/opt/pipx/bin/uv"
    return uv_bin


def main() -> int:
    # 1. Tier-1 Packaging & Schema Checks
    plugin_path = ROOT / "plugin.json"
    check(plugin_path.is_file(), "plugin.json exists at repository root")
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    req_keys = {"author", "description", "license", "name", "repository", "version"}
    check(req_keys <= set(plugin.keys()), "plugin.json contains science-skills v1.4.0 required keys")
    check(
        plugin.get("name") == "materials-intelligence" and plugin.get("version") == "0.4.2" and plugin.get("license") == "MIT",
        "plugin.json name=materials-intelligence, version=0.4.2, license=MIT",
    )

    for skill_name, script_file in SKILLS.items():
        sdir = ROOT / "skills" / skill_name
        md_path = sdir / "SKILL.md"
        py_path = sdir / "scripts" / script_file
        check(md_path.is_file() and py_path.is_file(), f"{skill_name}: SKILL.md and scripts/{script_file} exist")
        md_text = md_path.read_text(encoding="utf-8")
        parts = md_text.split("---", 2)
        fm = yaml.safe_load(parts[1]) if len(parts) >= 3 else {}
        check(fm.get("name") == skill_name and bool(fm.get("description")), f"{skill_name}: valid YAML frontmatter")
        check("--output" in md_text and "uv run" in md_text, f"{skill_name}: documents uv run and --output contract")
        py_text = py_path.read_text(encoding="utf-8")
        check("# /// script" in py_text and "requires-python" in py_text and "dependencies" in py_text, f"{skill_name}: PEP 723 inline script metadata present")

    val_mod = load_module("validate_structure", ROOT / "skills/cif-structure-validator/scripts/validate_structure.py")
    hull_mod = load_module("evaluate_hull", ROOT / "skills/phase-stability-hull/scripts/evaluate_hull.py")
    xrd_mod = load_module("simulate_xrd", ROOT / "skills/xrd-pattern-check/scripts/simulate_xrd.py")
    gate_mod = load_module("evaluate_gate", ROOT / "skills/rd-campaign-decision-gate/scripts/evaluate_gate.py")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # 2. Skill 1: cif-structure-validator checks
        rutile = Structure.from_spacegroup(
            "P4_2/mnm", Lattice.tetragonal(4.594, 2.959), ["Ti", "O"], [[0, 0, 0], [0.305, 0.305, 0]]
        )
        anatase = Structure.from_spacegroup(
            "I4_1/amd", Lattice.tetragonal(3.785, 9.514), ["Ti", "O"], [[0, 0, 0], [0, 0, 0.2081]]
        )
        si_diamond = Structure.from_spacegroup("Fd-3m", Lattice.cubic(5.431), ["Si"], [[0, 0, 0]])

        rutile_cif = tmp / "rutile.cif"
        anatase_cif = tmp / "anatase.cif"
        si_cif = tmp / "si.cif"
        rutile.to(filename=str(rutile_cif))
        anatase.to(filename=str(anatase_cif))
        si_diamond.to(filename=str(si_cif))

        r_val = val_mod.validate_file(rutile_cif)
        check(
            r_val["verdict"] == "PASS" and r_val["symmetry"]["spacegroup_number"] == 136 and not r_val["diagnostic_flags"],
            "cif-structure-validator: rutile TiO2 PASS, spg=136, clean flags",
        )

        # Steric clash decoy (two Si sites 0.62 A apart in normal volume cell)
        si_clash = Structure(Lattice.cubic(5.431), ["Si", "Si"], [[0, 0, 0], [0.066, 0.066, 0.066]])
        clash_cif = tmp / "si_clash.cif"
        si_clash.to(filename=str(clash_cif))
        c_val = val_mod.validate_file(clash_cif)
        check(
            c_val["verdict"] == "FAIL" and "STERIC_CLASH" in c_val["diagnostic_flags"],
            "cif-structure-validator: steric clash decoy rejected with STERIC_CLASH",
        )

        # Collapsed cell decoy (1-atom cubic cell with a=1.30 A -> vol=2.197 A^3/atom)
        si_collapsed = Structure(Lattice.cubic(1.30), ["Si"], [[0, 0, 0]])
        coll_cif = tmp / "si_collapsed.cif"
        si_collapsed.to(filename=str(coll_cif))
        col_val = val_mod.validate_file(coll_cif)
        check(
            col_val["verdict"] == "FAIL"
            and "VOLUME_COLLAPSED" in col_val["diagnostic_flags"]
            and "STERIC_CLASH" in col_val["diagnostic_flags"],
            "cif-structure-validator: 1-atom collapsed cell rejected via periodic self-image clash & volume",
        )

        # Charge-unbalanced ionic decoy (Mg substituted onto Na in NaCl without vacancy -> MgNa3Cl4)
        nacl = Structure.from_spacegroup("Fm-3m", Lattice.cubic(5.64), ["Na", "Cl"], [[0, 0, 0], [0.5, 0.5, 0.5]])
        bad_nacl = nacl.copy()
        bad_nacl.replace(0, "Mg")
        chg_cif = tmp / "mgna3cl4.cif"
        bad_nacl.to(filename=str(chg_cif))
        chg_val = val_mod.validate_file(chg_cif)
        check(
            chg_val["verdict"] == "FAIL" and "CHARGE_IMBALANCE" in chg_val["diagnostic_flags"],
            "cif-structure-validator: aliovalent uncompensated MgNa3Cl4 rejected with CHARGE_IMBALANCE",
        )

        # 3. Skill 2: phase-stability-hull checks
        refs = hull_mod._load_reference_entries(hull_mod.DEFAULT_REF)
        h_stable = hull_mod.evaluate_candidate_hull("LiFePO4", energy_per_atom=-7.5850, ref_entries=refs)
        check(
            h_stable["stability_tier"] == "stable"
            and abs(h_stable["thermodynamics"]["e_above_hull_ev_per_atom"]) < 1e-6
            and h_stable["rd_gate_action"] == "ADVANCE",
            "phase-stability-hull: ground-state LiFePO4 e_above_hull=0.0 -> stable / ADVANCE",
        )

        h_meta = hull_mod.evaluate_candidate_hull("TiO2", energy_per_atom=-9.6150, ref_entries=refs)
        check(
            h_meta["stability_tier"] == "metastable"
            and abs(h_meta["thermodynamics"]["e_above_hull_ev_per_atom"] - 0.0430) < 1e-4
            and h_meta["rd_gate_action"] == "HOLD_FOR_CALIBRATION",
            "phase-stability-hull: anatase TiO2 (+0.043 eV/atom) -> metastable / HOLD_FOR_CALIBRATION",
        )

        h_unst = hull_mod.evaluate_candidate_hull("LiFePO4", energy_per_atom=-7.3000, ref_entries=refs)
        check(
            h_unst["stability_tier"] == "unstable"
            and h_unst["thermodynamics"]["e_above_hull_ev_per_atom"] > 0.25
            and h_unst["rd_gate_action"] == "REJECT_THERMODYNAMIC_HULL",
            "phase-stability-hull: high-energy LiFePO4 (+0.285 eV/atom) -> unstable / REJECT_THERMODYNAMIC_HULL",
        )

        # 4. Skill 3: xrd-pattern-check checks
        si_out = tmp / "si_xrd.json"
        xrd_mod.main(["--input", str(si_cif), "--wavelength", "1.5406", "--output", str(si_out)])
        si_xrd = json.loads(si_out.read_text(encoding="utf-8"))
        check(
            si_xrd["verdict"] == "SIMULATED" and abs(si_xrd["primary_peak"]["two_theta_deg"] - 28.442) < 0.03,
            f"xrd-pattern-check: Si (111) Cu-Ka1 primary 2theta = {si_xrd['primary_peak']['two_theta_deg']} deg (exact Bragg 28.442)",
        )

        xrd_match_out = tmp / "rutile_match.json"
        xrd_mod.main(["--input", str(rutile_cif), "--target-structure", str(rutile_cif), "--output", str(xrd_match_out)])
        xm = json.loads(xrd_match_out.read_text(encoding="utf-8"))
        check(
            xm["verdict"] == "MATCH" and xm["target_verification"]["primary_peak_delta_deg"] == 0.0,
            "xrd-pattern-check: rutile vs rutile self-verification -> MATCH",
        )

        xrd_mis_out = tmp / "anatase_vs_rutile.json"
        xrd_mod.main(["--input", str(anatase_cif), "--target-structure", str(rutile_cif), "--output", str(xrd_mis_out)])
        xmis = json.loads(xrd_mis_out.read_text(encoding="utf-8"))
        check(
            xmis["verdict"] == "POLYMORPH_MISMATCH" and xmis["rd_gate_action"] == "POLYMORPH_MISMATCH",
            "xrd-pattern-check: anatase vs rutile TiO2 -> POLYMORPH_MISMATCH",
        )

        # 5. Skill 4: rd-campaign-decision-gate across all 4 modes
        g_adv = gate_mod._eval_candidate_triage(r_val, h_stable, xm, allow_metastable=False)
        g_clash = gate_mod._eval_candidate_triage(c_val, h_stable, xm, allow_metastable=False)
        g_poly = gate_mod._eval_candidate_triage(r_val, h_stable, xmis, allow_metastable=False)
        g_hull = gate_mod._eval_candidate_triage(r_val, h_unst, xm, allow_metastable=False)
        g_meta = gate_mod._eval_candidate_triage(r_val, h_meta, xm, allow_metastable=False)
        check(
            g_adv["decision"] == "ADVANCE"
            and g_clash["triage_label"] == "REJECT_UNPHYSICAL"
            and g_poly["triage_label"] == "POLYMORPH_MISMATCH"
            and g_hull["triage_label"] == "REJECT_THERMODYNAMIC_HULL"
            and g_meta["decision"] == "HOLD_FOR_CALIBRATION",
            "rd-campaign-decision-gate: candidate_triage covers all 5 Go/Hold/Stop outcomes cleanly",
        )

        csp_s2 = gate_mod._eval_csp_extrapolation(ROOT / "results/csp_far_stage2_20261125T1725Z")
        csp_ip = gate_mod._eval_csp_extrapolation(ROOT / "results/csp_init_pilot_20261127T1526Z")
        check(
            csp_s2["decision"] == "ADVANCE" and csp_ip["decision"] == "HOLD_FOR_CALIBRATION",
            "rd-campaign-decision-gate: csp_extrapolation matches v0.3 Stage 2 (holds) and Initial Pilot (partial)",
        )

        th_disc = gate_mod._eval_thermal_reality_check(ROOT / "results/thermal_20261121T174521Z", "material_discovery")
        th_scale = gate_mod._eval_thermal_reality_check(ROOT / "results/thermal_20261121T174521Z", "leaderboard_model_scaling")
        check(
            th_disc["decision"] == "HOLD_FOR_CALIBRATION" and th_scale["decision"] == "STOP_LINE",
            "rd-campaign-decision-gate: thermal_reality_check matches v0.3 D06/D07 (Watch) and D05 (Do not fund)",
        )

        bat_g03 = gate_mod._eval_battery_campaign(ROOT / "results/battery_grouped0.3_20261121T164150Z", "screen_rf", 0.001)
        bat_gp = gate_mod._eval_battery_campaign(ROOT / "results/battery_grouped0.3_20261121T164150Z", "bo_gp", 0.001)
        bat_g1 = gate_mod._eval_battery_campaign(ROOT / "results/battery_grouped1_20261121T164402Z", "screen_rf", 0.001)
        check(
            bat_g03["decision"] == "HOLD_FOR_CALIBRATION"
            and bat_gp["decision"] == "STOP_LINE"
            and bat_g1["decision"] == "ADVANCE",
            "rd-campaign-decision-gate: battery_campaign separates overlapping CI, non-overlapping CI, and failing GP",
        )

        # 6. End-to-end live `uv run` subprocess contract check across all 4 skills
        uv_bin = find_uv()
        uv_val = tmp / "uv_val.json"
        uv_hull = tmp / "uv_hull.json"
        uv_xrd = tmp / "uv_xrd.json"
        uv_gate = tmp / "uv_gate.json"
        cmds = [
            [uv_bin, "run", str(ROOT / "skills/cif-structure-validator/scripts/validate_structure.py"), "--input", str(rutile_cif), "--output", str(uv_val)],
            [uv_bin, "run", str(ROOT / "skills/phase-stability-hull/scripts/evaluate_hull.py"), "--composition", "TiO2", "--energy-per-atom", "-9.658", "--output", str(uv_hull)],
            [uv_bin, "run", str(ROOT / "skills/xrd-pattern-check/scripts/simulate_xrd.py"), "--input", str(rutile_cif), "--target-structure", str(rutile_cif), "--output", str(uv_xrd)],
            [uv_bin, "run", str(ROOT / "skills/rd-campaign-decision-gate/scripts/evaluate_gate.py"), "--mode", "candidate_triage", "--validator-json", str(uv_val), "--hull-json", str(uv_hull), "--xrd-json", str(uv_xrd), "--output", str(uv_gate)],
        ]
        all_rc_ok = True
        for cmd in cmds:
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                all_rc_ok = False
                print("STDERR:", proc.stderr)
        gate_payload = json.loads(uv_gate.read_text(encoding="utf-8")) if uv_gate.exists() else {}
        check(
            all_rc_ok and gate_payload.get("decision") == "ADVANCE" and "provenance" in gate_payload,
            "live `uv run` PEP 723 pipeline across all 4 skills succeeds end to end -> ADVANCE",
        )

        # 7. Regression checks for the defects found by the CSP trial (results/skills_csp_trial_20261210T0111Z)
        csp = ROOT / "results/csp_g0_score_20261122T174350Z"

        # 7a. O-H bonds are shorter than the 1.00 A floor and must not count as a clash; squeezed H-H still does
        brucite = Structure.from_spacegroup(
            "P-3m1", Lattice.hexagonal(3.142, 4.766), ["Mg", "O", "H"],
            [[0, 0, 0], [1 / 3, 2 / 3, 0.2203], [1 / 3, 2 / 3, 0.4215]],
        )
        brucite_cif = tmp / "brucite.cif"
        brucite.to(filename=str(brucite_cif))
        b_val = val_mod.validate_file(brucite_cif)
        hh_cif = tmp / "hh.cif"
        Structure(Lattice.cubic(4.0), ["H", "H"], [[0, 0, 0], [0.1, 0, 0]]).to(filename=str(hh_cif))
        hh_val = val_mod.validate_file(hh_cif)
        check(
            b_val["verdict"] == "PASS" and b_val["geometry_check"]["min_distance_angstrom"] < 1.0
            and "STERIC_CLASH" in hh_val["diagnostic_flags"],
            "cif-structure-validator: Mg(OH)2 with a 0.96 A O-H bond passes; H-H at 0.40 A still clashes",
        )

        # 7b. the clash report names the pair that breaks the rule, not just the shortest pair
        c_val = val_mod.validate_file(csp / "ABC2D6/raw/mp-16307/equicsp_0008.cif")
        worst = (c_val["geometry_check"]["clashing_pairs"] or [{}])[0]
        check(
            "STERIC_CLASH" in c_val["diagnostic_flags"] and worst.get("pair") == ["Ir", "Sr"]
            and worst.get("radius_ratio", 1.0) < 0.70 and c_val["geometry_check"]["min_pair"] == ["Ir", "O"],
            "cif-structure-validator: clash report lists the Ir-Sr pair (ratio < 0.70) while the shortest pair is Ir-O",
        )

        # 7c. a known compound that needs an uncommon oxidation state (Sr2MgIrO6, Ir6+) gets a warning, not a FAIL
        u_val = val_mod.validate_file(csp / "PEROV/raw/mp-16307/equicsp_0005.cif")
        check(
            u_val["verdict"] == "PASS" and u_val["warnings"] == ["UNCOMMON_OXIDATION_STATE"]
            and u_val["charge_check"]["top_oxi_state_guess"].get("Ir") == 6.0,
            "cif-structure-validator: distorted Sr2MgIrO6 passes with UNCOMMON_OXIDATION_STATE (Ir 6+)",
        )

        # 7d. an unrelaxed generated structure reports its space group at the loose tolerance
        s_val = val_mod.validate_file(csp / "ABC2D6/raw/mp-19274/equicsp_0001.cif")
        check(
            s_val["symmetry"]["spacegroup_number"] != 123 and s_val["symmetry"]["loose"]["spacegroup_number"] == 123
            and s_val["symmetry"]["loose"]["symprec"] == 0.1,
            "cif-structure-validator: unrelaxed BaPrMn2O6 is P4/mmm (123) at symprec 0.1, reported under symmetry.loose",
        )

        # 7e. split near-equal reflections must not flip the strongest-peak test (the LiPr2OsO6 case)
        tgt = [{"two_theta_deg": t, "relative_intensity": i} for t, i in
               [(18.89, 75.0), (30.51, 40.5), (31.756, 100.0), (31.961, 99.9), (32.449, 51.0), (45.14, 39.1)]]
        sim = [{"two_theta_deg": t, "relative_intensity": i} for t, i in
               [(18.905, 75.0), (30.510, 40.5), (31.809, 97.2), (31.812, 97.2), (32.007, 97.2), (32.015, 97.2),
                (32.502, 100.0), (45.174, 39.1)]]
        v_split, m_split = xrd_mod.verify_against_target(sim, tgt, 0.15, 5.0, 90.0)
        check(
            v_split == "MATCH" and m_split["primary_peak_delta_deg"] <= 0.15
            and m_split["strongest_entry_delta_deg_old_rule"] > 0.15,
            "xrd-pattern-check: split reflections of near-equal intensity -> MATCH (old strongest-entry rule would reject)",
        )

        # 7f. a missing hull value holds the candidate; it never rejects it
        hull_err = hull_mod.evaluate_candidate_hull("BaPrMn2O6", energy_per_atom=-7.38, ref_entries=refs)
        g_err = gate_mod._eval_candidate_triage(r_val, hull_err, xm, False)
        g_none = gate_mod._eval_candidate_triage(r_val, None, xm, False)
        g_unst = gate_mod._eval_candidate_triage(r_val, h_unst, xm, False)
        check(
            hull_err["verdict"] == "ERROR"
            and g_err["decision"] == "HOLD_FOR_CALIBRATION" and g_err["triage_label"] == "HULL_NOT_EVALUATED"
            and g_none["decision"] == "HOLD_FOR_CALIBRATION" and g_none["triage_label"] == "HULL_NOT_EVALUATED"
            and g_unst["decision"] == "STOP_LINE" and g_unst["triage_label"] == "REJECT_THERMODYNAMIC_HULL",
            "rd-campaign-decision-gate: hull ERROR or no hull result -> HOLD_FOR_CALIBRATION; a computed unstable hull still stops",
        )

    print("ALL_OK" if bad == 0 else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
