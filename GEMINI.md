# Working Rules for Google Antigravity (`materials-intelligence` v0.4)

This file defines workspace guardrails, deterministic scientific verification rules, skill invocation contracts, and R&D decision-gate semantics for **Google Antigravity** sessions in `materials-intelligence`. It coexists alongside [`CLAUDE.md`](CLAUDE.md) for backward compatibility across harnesses.

---

## 1. Git Identity & Provenance Rules

- Configure local author identity to the repository owner's GitHub no-reply account before committing (never use a private email):

  ```bash
  git config user.name dekunsun
  git config user.email 196768424+dekunsun@users.noreply.github.com
  ```

- **Harness Override of `CLAUDE.md` Line 16**: When committing from Google Antigravity, use clean English commit messages with **no model identifiers** and do **not** append `Co-Authored-By: Claude <noreply@anthropic.com>` (which applies only to Claude Code sessions).
- Never rewrite existing git history.
- **Immutability of `v0.3` Artifacts**: Never overwrite, delete, or mutate existing directories under `results/` (`battery_*`, `thermal_*`, `csp_*`, `superseded_*`) or modify files whose SHA-256 digests are pinned in committed `results/*/env.json` or `results/*/config.json` (including the seven `v0.3` verification scripts in `tests/check_*.py`). Write all new `v0.4` evaluations to dedicated directories (e.g., `results/skills_csp_trial_<UTC timestamp>/`).

---

## 2. Scientific Integrity & Pre-Registration Constraints

Every analysis, skill execution, and evaluation run must uphold the repository's five evidence rules:

1. **Pre-Registration vs. Post-Hoc Labeling**: Experimental design and decision thresholds must be recorded in `config.json` prior to inspecting candidate predictions. Any threshold adjustment, sensitivity slice, or secondary metric added after inspecting outputs must carry `"status": "post-hoc"`.
2. **Domain Baselines Beyond Random**: Always benchmark ML policies or generative crystal pipelines against zero-cost domain heuristics (e.g., `family_rule` sulfide-first prioritization in solid-state electrolytes; Slack's `tetrahedral_then_lightest` mass rule in thermal conductivity; `Wrenformer` / composition-only charge heuristics in crystal screening).
3. **Stated Reproduction Level**: Explicitly label every script and output with its exact reproduction tier — `re-score` (from published energies/tensors), `re-infer` (from released weights), `forward-simulation` (deterministic crystallographic/hull physics via `pymatgen`), or `retrain` (full model training). Never conflate computational DFT truth (`e_above_hull_dft`, `kappa_dft`) with experimental synthesis or measurement.
4. **Deterministic Provenance**: Record input SHA-256 hashes, script hashes, package versions (`pymatgen`, `pymatgen-core`, `spglib`, `numpy`, `scipy`, `pandas`), random seeds, and git commit SHA in output JSON artifacts.
5. **Primary-Source-Only Commercial Gates**: Buyer acceptance thresholds (`modules/*/COMMERCIAL_EVIDENCE_GATE.md`, `data/board/evidence.csv`) must cite primary buyer/standards disclosures (quotes `< 25` words). Unverified numbers remain marked unverified (`grey` on the portfolio board).

---

## 3. Solid-State Materials Skills (`plugin.json` + PEP 723 `uv run`)

This repository is packaged as an Antigravity-compatible Science Plugin (`plugin.json`, `version: "0.4.1"`) following the `google-deepmind/science-skills` (`v1.4.0`) specification.

> [!IMPORTANT]
> **Never estimate Bragg `2theta` angles, interatomic distances, spacegroup numbers, or convex-hull energies (`e_above_hull`) from model memory.** Always invoke the deterministic `uv run` skill scripts below and write structured JSON outputs via `--output <file>`.

| Skill Name | Script Entrypoint (`uv run`) | Deterministic Physics / Gate Contract |
| :--- | :--- | :--- |
| **`cif-structure-validator`** | `uv run skills/cif-structure-validator/scripts/validate_structure.py --input <cif/poscar/json> --output <out.json>` | Parses crystal structure (`pymatgen`), determines spacegroup symmetry (`SpacegroupAnalyzer`), checks steric clash (`d_min < max(1.0 Å, 0.70 * sum_covalent_radii)`), cell volume-per-atom bounds (`[3.5, 80.0] Å³/atom`), and oxidation-state / bond-valence charge neutrality (`BVAnalyzer` + `oxi_state_guesses`). Outputs `PASS` or `FAIL` with diagnostic flags. |
| **`phase-stability-hull`** | `uv run skills/phase-stability-hull/scripts/evaluate_hull.py --composition <formula> --energy-per-atom <eV> --reference <hull.json> --output <out.json>` | Builds chemical-system convex hull (`PhaseDiagram`), computes exact `e_above_hull` (eV/atom) and decomposition products, and assigns R&D synthesis triage tier: `stable (<= 0.025 eV/atom)`, `metastable (0.025 - 0.100 eV/atom)`, or `unstable (> 0.100 eV/atom)`. |
| **`xrd-pattern-check`** | `uv run skills/xrd-pattern-check/scripts/simulate_xrd.py --input <cif/poscar/json> [--target-peaks <json/csv>] --output <out.json>` | Simulates Cu-Kα (`λ = 1.5406 Å`) powder XRD (`XRDCalculator`), extracts top `(2theta, intensity, d_hkl, hkl)` reflections, and performs peak-tolerance (`±0.15°`) + intensity-weighted cosine similarity verification against target polymorph peaks to prevent polymorph misidentification (e.g., rutile vs. anatase `TiO2`, cubic vs. tetragonal `LLZO`). |
| **`rd-campaign-decision-gate`** | `uv run skills/rd-campaign-decision-gate/scripts/evaluate_gate.py --mode <candidate_triage\|csp_extrapolation\|thermal_reality_check\|battery_campaign> --input <run_dir_or_metrics.json> --output <out.json>` | Turns a run or a candidate into `ADVANCE`, `HOLD_FOR_CALIBRATION`, or `STOP_LINE` with provenance. For CSP runs it reads the outcome of the CSP module's pre-registered rules (retention ratio `r`, Somers' `D`). The thermal and battery rules, the single-candidate thresholds, and the mapping of outcomes onto the three actions were written for this skill and are not pre-registered (section 4). |

*Note on Workspace Skill Discovery*: Partner plugin bundles place skills at `<repo>/skills/<skill-name>/SKILL.md` alongside `plugin.json` (for `npx skills add`), whereas local workspace auto-discovery scans `.agents/skills/`. Use the exact `uv run skills/...` paths above (or `.agents/skills/` symlinks if enabled locally).

---

## 4. Deterministic R&D Decision-Gate Rules (`fund / pivot / stop`)

The gate reports one of three actions. The board labels in brackets are an approximate correspondence, not a tested mapping: no test checks the gate against `data/board/decisions.csv`, and two board entries (`D09` "Done: prototype dependence held", `D11` "Hypothesis") fit none of the three.

**Where the rules come from.** Only the CSP campaign thresholds are pre-registered: they are the rules of the CSP module's decision scripts (`src/csp/far_decide.py`, `far_stage2_decide.py`, `init_pilot_decide.py`, `r_decision.py`), fixed before those runs. Everything else below was written for the skills on 2026-12-08, after the module results were known: the single-candidate thresholds, the thermal and battery rules, and the mapping of module outcomes onto `ADVANCE` / `HOLD_FOR_CALIBRATION` / `STOP_LINE`. Treat those as a proposed reading of the results, not as rules the results were tested against.

1. **`ADVANCE` (`fund` — Board: `Approve` / `Approve (limited scope)`)**
   - *Candidate Triage*: `cif-structure-validator == PASS` **AND** `e_above_hull <= 0.025 eV/atom` (or `<= 0.100 eV/atom` with explicit metastable target flag) **AND** (when target phase specified) `xrd-pattern-check == MATCH` (`primary_peak_delta_deg <= 0.15` and `peak_match_recall >= 0.75`).
   - *Campaign Gate*: CSP (pre-registered): the module's outcome is `holds`, that is the 95% lower bounds clear `r >= 0.80` with `D > 0.20` (stage 2) or margin `> 0.10` (stage 1). Battery (written for this skill): the policy's 95% interval lies entirely below `family_rule`'s and at most 10% of its runs are censored.
2. **`HOLD_FOR_CALIBRATION` (`pivot` — Board: `Candidate investment` / `Watch` / `Defer`)**
   - *Candidate Triage*: Geometry passes (`PASS`) and `0.025 < e_above_hull <= 0.100 eV/atom` (`metastable` synthesis window requiring kinetic/precursor verification before bulk spend), or no hull value is available (`HULL_NOT_EVALUATED`).
   - *Campaign Gate*: CSP (pre-registered): the module's outcome is `partial` or `too_small` (point estimate promising, e.g., initial-structure pilot `p = 0.81`, but 95% CI lower bound `0.70 < 0.80`). Thermal (written for this skill): at least half of the reference crystals are underpredicted by DFT by `9.5%` or more (in the committed run, PBE 3-phonon DFT underpredicts measured $\kappa$ by `10–27%` on `6/7` binary crystals). Battery (written for this skill): intervals overlap with `family_rule`. Action: pivot budget to calibration, interface engineering, or small exploratory batch.
3. **`STOP_LINE` (`stop` — Board: `Do not fund` / Candidate Rejection)**
   - *Candidate Triage*:
     - `REJECT_UNPHYSICAL`: Steric clash, collapsed/exploded cell volume, or uncompensated oxidation-state / bond-valence charge imbalance.
     - `REJECT_THERMODYNAMIC_HULL`: `e_above_hull > 0.100 eV/atom` against competing phases in the chemical system.
     - `POLYMORPH_MISMATCH`: Structure passes geometry and composition checks, but simulated Cu-Kα XRD fails to match the target functional polymorph.
   - *Campaign Gate*: CSP (pre-registered): the module's outcome is `fails`, that is the upper 95% bound falls below `r < 0.50` or `D < 0.20`, or the random-removal control records a failed `G0` reproduction check. Battery (written for this skill): the policy's mean is no better than `family_rule`'s, or its upper bound reaches random's lower bound. Thermal (written for this skill): the question is leaderboard model scaling and at least 10 models already score recall@10 = 1.

---

## 5. Environment Tiers & Verification Suite (`tests/check_*.py`)

`materials-intelligence` spans three distinct Python dependency tiers:

- **Tier A — Self-Contained PEP 723 Skills (`uv run`)**: Zero manual venv setup required; `uv` resolves `pymatgen`, `numpy`, `scipy`, and `pandas` per script in isolated cached environments.
- **Tier B — Core Workspace `.venv` (`Python 3.12` + `requirements.txt`)**: Used for re-scoring analyses, portfolio board (`board/app.py`), `evals/run_skills_csp_trial.py` (the superseded `evals/run_skills_ablation.py` too), and the automated test suite:
  - **Standalone Contract & Boundary Tests (run on every commit, no external download needed)**:
    - `.venv/bin/python -I tests/check_csp_decision.py`
    - `.venv/bin/python -I tests/check_far_decide.py`
    - `.venv/bin/python -I tests/check_far_stage2.py`
    - `.venv/bin/python -I tests/check_init_pilot.py` (gracefully `SKIP`s optional raw-MP and MLIP-relaxation blocks when absent)
    - `.venv/bin/python -I tests/check_antigravity_skills.py` (validates `plugin.json` and all 4 `v0.4` skills end-to-end)
  - **Raw-Archive Cross-Checks (require `.gitignore`d ~0.9 GB `data/raw/` via `src/*/fetch_*.py`)**:
    - `tests/check_csp_official_port.py` (requires `data/raw/mbd_src/` and `data/raw/discovery/`; prints `SKIP` and exits 0 without them)
    - `tests/check_csp_r_data.py` (requires `data/raw/csp_ablation/` and `data/raw/equicsp_data/`; prints `SKIP` and exits 0 without them)
    - `tests/check_thermal_official_port.py data/raw/kappa/<commit> results/thermal_20261121T174521Z` (requires `data/raw/kappa/`)
- **Tier C — Legacy GPU Retraining (`src/csp/requirements-equicsp.txt`)**: Isolated `Python 3.8.20` + `torch==1.9.0` + `pymatgen==2023.8.10` environment used solely on GPU pods (`src/csp/pod/`) for EquiCSP retraining; never mix into the `Python 3.12` workspace `.venv`.
