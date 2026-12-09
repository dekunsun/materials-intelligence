# Migrating a Scientific R&D Codebase from Claude Code to Antigravity: Developer Experience & Ecosystem Field Report

**Repository Under Test:** [`dekunsun/materials-intelligence`](https://github.com/dekunsun/materials-intelligence) (`v0.3` commit `c3edf23` → `v0.4` branch `feat/v0.4-antigravity-skills`)  
**Baseline Harness:** Claude Code (`CLAUDE.md` + pre-registered deterministic Python verification scripts `tests/check_*.py`)  
**Target Harness:** Google Antigravity (Dedicated Linux Ubuntu 24.04 VM, `GEMINI.md` workspace rules, `google-deepmind/science-skills` `v1.4.0` `plugin.json` + PEP 723 `uv run` `SKILL.md` standard)  
**Runtime Stack Verified:** Python `3.12.16`, `uv 0.13.9`, `pymatgen 2026.10.24` (`pymatgen-core 2026.12.3`), `spglib 2.8.0`, `scipy 1.18.1`, `numpy 2.5.5`, `pandas 3.1.1`  
**Evaluation Date:** December 2026 | **Author:** Dekun Sun (`dekunsun`)

---

## 1. Executive Summary & Decision Context

> [!IMPORTANT]
> **Why Brownfield Scientific Migration Matters:** Toy greenfield prompts rarely stress an AI coding platform's ecosystem seams. Real scientific R&D repositories—such as `materials-intelligence`, which combines pre-registered statistical gates, SHA-256 artifact provenance, three incompatible Python/dependency eras (`Python 3.8 + torch 1.9` GPU retraining, `Python 3.12 + pymatgen 2026.10` analysis, and `Python 3.14` upstream `matbench-discovery`), and strict anti-hallucination physics rules—expose the exact migration, packaging, and runtime friction that external research labs and enterprise plugin partners encounter on Day 1.

* **Migration Verdict:** **Net capability upgrade achieved end-to-end on local branch `feat/v0.4-antigravity-skills`** (commits `5176e0d`, `7321ec3`, `baf9fc5`), preserving 100% of `v0.3` tests and results without modification while adding `GEMINI.md`, `plugin.json`, four PEP 723 solid-state materials skills (`34/34` contract assertions passing), and a 20-crystal R&D decision-quality ablation (`100.0%` triage accuracy, `0.0%` false-positive synthesis spend vs. `71.4%–78.6%` false-positive spend in unvalidated baselines). Ten concrete P0–P2 DX, client-UX, architectural-isolation, and ecosystem gaps (`INC-MI-01` through `INC-MI-10`) were isolated across layers `01`–`08`.
* **Where Antigravity + `science-skills` Packaging Outperformed Baseline (`Positive Delta`):**
  1. **Zero-Conflict Multi-Era Dependency Isolation (`uv run` + PEP 723):** Self-contained `# /// script` headers completely decouple modern `Python 3.12` + `pymatgen 2026.10.24` skills from legacy `Python 3.8` + `torch 1.9.0` (`src/csp/requirements-equicsp.txt`) without polluting global interpreter state.
  2. **Elimination of False-Positive R&D Synthesis Spend (`0/14` vs. `10–11/14`):** Wrapping `SpacegroupAnalyzer`, periodic steric-clash/bond-valence checks, `PhaseDiagram` linear programming, and Cu-Kα `XRDCalculator` into `--output` JSON skill contracts raised 4-class crystal triage accuracy from **`40.0%`** (Arm A formula heuristic & Arm B naive geometry script) to **`100.0%`** (Arm C Antigravity Skills) across 20 realistic candidate structures.
  3. **Real-Time Self-Correction of Crystallographic Origin-Choice & Hull Compatibility Bugs:** Deterministic skill contracts immediately caught both an MP2020 GGA vs. GGA+U `FeO`/`LiFePO4` reference hull mismatch (`+0.043 eV/atom` offset) and an International Tables for Crystallography (ITA) Origin Choice 1 vs. 2 Wyckoff coordinate bug in `I4_1/acd` (#142) and `I4_1/amd` (#141) that unvalidated scripts silently passed.
* **Top 4 Actionable Product & Partner Program Recommendations:**
  1. **`[P0 · 02 Migration / 08 Trust]`** Ship `antigravity init --from-claude` (and an IDE workspace banner when `CLAUDE.md` exists without `GEMINI.md`) that ports repository guardrails while **stripping harness-specific commit trailers** (`Co-Authored-By: Claude <noreply@anthropic.com>`).
  2. **`[P0 · 07 Plugin & Ecosystem / 08 Trust]`** Publish an official `antigravity skills lint` CLI implementing Tier-1 (frontmatter, `--output` schema, `plugin.json`), Tier-2 (domain physics golden fixtures), and cold-cache `uv` timeout profiling—plus unify `<repo>/skills/` (Marketplace plugin layout) with `<repo>/.agents/skills/` (local workspace discovery).
  3. **`[P1 · 07 Plugin & Ecosystem / 04 Agent Harness / 05 Infra]`** Bridge the cloud-VM vs. local-CLI gap (relative to Claude Code's shared local filesystem) via **in-session OAuth plugin credential hot-reload**, a 1-click **"Handoff / Fork Workspace Snapshot to New Chat"** action (eliminating manual `153 KB` patch download/upload across isolated VMs), and a **"Copy OAuth URL"** fallback on `<plugin-card>` to bypass macOS Safari WebKit long-thread hangs.
  4. **`[P1 · 05 Infrastructure / 07 Ecosystem]`** Deduplicate PEP 723 `uv` script environments by **dependency-hash** (or support shared plugin-level `--batch` invocation) so four `pymatgen` skills in one plugin do not build duplicate 39-package (`458 MiB`) environments or pay `1.92s` import overhead per crystal in high-throughput screening loops.

---

## 2. Executed Migration & Evaluation Workloads (`W1`–`W5`)

| ID | Executed Engineering & Scientific Workload | Deliverables & Commit Evidence | Primary Attribution Layers Stressed |
| :--- | :--- | :--- | :--- |
| **`W1`** | **Claude Code → Antigravity Baseline Audit & Rule Migration:** Provisioned `.venv` via `uv`, executed all 7 `v0.3` `tests/check_*.py` scripts, audited `CLAUDE.md` vs. `README.md` provenance rules, and authored backward-compatible [`GEMINI.md`](../GEMINI.md). | [`GEMINI.md`](../GEMINI.md) (`5176e0d`) | `01 Discovery`, `02 Migration`, `05 Infrastructure`, `08 Trust` |
| **`W2`** | **Partner Plugin Packaging (`google-deepmind/science-skills` v1.4.0 Spec):** Authored [`plugin.json`](../plugin.json) and 4 PEP 723 `uv run` skills (`cif-structure-validator`, `phase-stability-hull`, `xrd-pattern-check`, `rd-campaign-decision-gate`). | [`plugin.json`](../plugin.json), `skills/*` (`7321ec3`) | `05 Infrastructure`, `07 Plugin & Ecosystem` |
| **`W3`** | **Automated Physics & Statistical Contract Verification:** Built [`tests/check_antigravity_skills.py`](../tests/check_antigravity_skills.py) testing all 4 skills against steric clashes, 1-atom collapsed cells, aliovalent defects, multi-phase convex hulls, Bragg reflections, and committed `v0.3` CSP/thermal/battery runs (`34/34` checks). | [`tests/check_antigravity_skills.py`](../tests/check_antigravity_skills.py) (`7321ec3`) | `03 Model`, `04 Harness`, `08 Trust` |
| **`W4`** | **20-Crystal R&D Decision-Quality Ablation Benchmark:** Built [`evals/run_skills_ablation.py`](../evals/run_skills_ablation.py) comparing Arm A (Formula Heuristic), Arm B (Naive Geometry Script), and Arm C (Antigravity Materials Skills) across 20 crystals (`C01`–`C20`). | [`results/antigravity_v04_eval/`](../results/antigravity_v04_eval/REPORT.md) (`baf9fc5`) | `03 Model`, `05 Infrastructure`, `06 Entitlement`, `08 Trust` |
| **`W5`** | **Ecosystem Telemetry, Subagent UX & Cross-VM OAuth Handoff Synthesis:** Profiled cold vs. warm `uv run` latencies, contrasted Antigravity's per-conversation isolated VM model against Claude Code's shared-host CLI model, and synthesized 10 structured 10+1-field incident records. | [`docs/ANTIGRAVITY_FIELD_REPORT.md`](ANTIGRAVITY_FIELD_REPORT.md) | `01`–`08` (Full Stack) |

---

## 3. Attribution Taxonomy & `03` vs. `04` Isolation Protocol

### 3.1 Eight-Layer Attribution Framework

| Code | Attribution Layer | Definition | Internal Action Owner Hypothesis |
| :---: | :--- | :--- | :--- |
| **`01`** | **Discovery & Documentation** | Feature or convention exists, but path precedence, CLI flags, or migration docs are underspecified. | Antigravity DevRel, Docs & Onboarding |
| **`02`** | **Migration & Compatibility** | Brownfield `CLAUDE.md` rules, commit trailers, or legacy test runners fail to port cleanly. | Antigravity Core DX & Migration CLI Team |
| **`03`** | **Model Capability** | Domain parameterization or scientific reasoning error when full untampered context is present. | Gemini Post-Training & Science Reasoning |
| **`04`** | **Agent Harness** | Tool-output truncation, prompt injection/routing loss, subagent UX mental model, or session state handoff. | Antigravity Agent Harness & Client UI Team |
| **`05`** | **Infrastructure** | VM base image packages, `uv` PEP 723 cache/environment behavior, compiled C/Rust wheel overhead (`spglib`/`scipy`). | Runtime & Cloud Sandbox Infrastructure |
| **`06`** | **Entitlement & Quota** | API key availability, disconnected OAuth plugin gating, and headless batch quota visibility. | Product Ops, Entitlements & Billing UX |
| **`07`** | **Plugin & Ecosystem** | `plugin.json` / `SKILL.md` discovery paths, OAuth `<plugin-card>` onboarding, local-to-Marketplace loop. | Partner Programs & Skills Marketplace Team |
| **`08`** | **Trust & Governance** | Provenance hash preservation, commit attribution integrity, and prevention of silent scientific corruption. | Enterprise Governance & Scientific QA |

### 3.2 Two-Step Isolation Check (`03 Model Capability` vs. `04 Agent Harness`)

> [!TIP]
> Every reasoning or tool-execution failure encountered during `W1`–`W5` was subjected to a **2-step isolation protocol** before assigning `03` vs. `04`:
> 1. **Context & Payload Inspection (Harness Integrity Check):** Inspect the exact tool arguments, `SKILL.md` contents, and Python tracebacks returned to the context window. If a failure occurred because workspace rules (`CLAUDE.md`), local plugin paths (`skills/` vs. `.agents/skills/`), OAuth token injection across session boundaries, or subagent UI visibility were constrained by the platform loop, classify under **`02` / `04` / `07`**, *not* `03 Model`.
> 2. **Fixed-Payload Domain Check (Model Capability Check):** When full crystallographic context and untampered `pymatgen` API tracebacks are present in context—such as literature Wyckoff coordinates defaulting to ITA Origin Choice 2 while `Structure.from_spacegroup("I4_1/amd", ...)` expects ITA Origin Choice 1 (`INC-MI-06`)—classify as **`03 Model Capability`** and measure whether deterministic domain skills (`07`/`08`) eliminate the defect at runtime.

---

## 4. Symmetric Capability Wins (`Positive Delta` Table)

| Win ID | Workload | Baseline Experience (Unpackaged / Legacy Workflow) | Antigravity + `science-skills` (`v0.4`) Experience | Measured / Verified Gain |
| :---: | :---: | :--- | :--- | :--- |
| **`W-01`** | `W1 / W2` | Single monolithic venv struggles with 3 incompatible repo eras (`Python 3.8 + torch 1.9` EquiCSP vs. `Python 3.12 + pymatgen 2026.10` vs. `Python 3.14` upstream `matbench-discovery`). | PEP 723 `# /// script` skills run via `uv run` in isolated cached environments without touching system Python or GPU pod lockfiles. | **Zero dependency conflicts**; `.venv` creation `0.424s`, 65-pkg install `4.567s`. |
| **`W-02`** | `W4` | Formula heuristic (Arm A) and naive geometry/formation-energy script (Arm B) approve clashing, charge-unbalanced, and above-hull decomposing crystals. | 4-skill pipeline (`cif-structure-validator` → `phase-stability-hull` → `xrd-pattern-check` → `rd-campaign-decision-gate`) enforces hard physical contracts. | Decision accuracy **`40.0%` → `100.0%`** (`20/20`); false-positive decoy spend **`78.6%` / `71.4%` → `0.0%`** (`0/14`). |
| **`W-03`** | `W3 / W4` | Naive Bragg estimate (`Arm B`) ignores structure-factor extinctions ($F_{hkl}=0$) and lattice-angle spacegroup guesses fail on Wyckoff symmetry. | `simulate_xrd.py` (`λ = 1.5406 Å`) and `validate_structure.py` (`spglib`) compute exact crystallographic observables into `--output` JSON. | Exact XRD `2θ` (`±0.15°`): **`10.0%` → `100.0%`**; exact spacegroup (`1–230`): **`25.0%` → `100.0%`**. |
| **`W-04`** | `W3` | Ad-hoc evaluation of `v0.3` results risks drifting from pre-registered statistical rules (`Somers' D`, cluster bootstrap CIs, `family_rule` baseline). | `rd-campaign-decision-gate` wraps `csp_extrapolation`, `thermal_reality_check`, and `battery_campaign` directly over committed `v0.3` `results/`. | **100% agreement** with all `v0.3` board decisions (`D01`–`D10`) in single deterministic CLI calls (`5.90s` first run, `<0.4s` warm). |
| **`W-05`** | `W2 / W3` | Subtle input defects (GGA vs. GGA+U `FeO` reference mixing; ITA Origin Choice 1 vs. 2 fractional coordinates) silently corrupt scientific conclusions. | Composable validator + hull contract tests (`tests/check_antigravity_skills.py`) immediately fail with actionable diagnostic flags (`STERIC_CLASH`, `e_above_hull`). | Caught **2 real scientific parameterization defects** (`INC-MI-05`, `INC-MI-06`) prior to benchmark freeze. |

### 4.2 Architectural Paradigm Contrast: Claude Code (Shared Local Host) vs. Antigravity Remote Agents (Isolated Cloud VMs)

| Architectural Dimension | Claude Code (`CLAUDE.md` Local Host CLI) | Google Antigravity Remote Agents (`GEMINI.md` Cloud VM) | Security / Reproducibility Advantage in Antigravity | Resulting Migration Friction Captured |
| :--- | :--- | :--- | :--- | :--- |
| **Filesystem & Multi-Session State** | Runs directly on the developer's local host disk; opening a second `claude` terminal tab in the same directory shares all uncommitted & unpushed commits immediately. | Each top-level `+ New Chat` provisions a fresh, strictly isolated Ubuntu 24.04 VM (`Nothing is shared with the user's other conversations`). | Zero laptop pollution; autonomous background packages (`apt-get`, `uv`) and multi-repo edits cannot corrupt host state. | **No native cross-session disk handoff (`INC-MI-10`)**: moving unpushed commits to a new top-level session requires manual `.patch` / `.sh` download & re-upload. |
| **Credential & OAuth Lifecycle** | Reads live local OS credentials (`~/.gitconfig`, `gh auth`, SSH agent, macOS Keychain); authenticating in another tab works on the very next command. | Injects zero-trust egress proxy token stand-ins (`/opt/antigravity/tokens`) so raw OAuth secrets never enter the VM shell. | Eliminates credential exfiltration risk from untrusted scientific dependencies or prompt injection. | **Snapshot-at-boot deadlock (`INC-MI-08`)**: connecting GitHub OAuth mid-session does not hot-reload into the active VM where code was written. |
| **Concurrency & Window Model** | Developers spawn explicit OS terminal windows/panes (or `git worktree` dirs) with full visual parity per agent. | `invoke_subagent` (`TypeName: "self"`) shares the parent VM invisibly inside the parent thread (`conversation://`), whereas `+ New Chat` opens a disconnected VM. | Enables zero-setup parallel background delegation without git merge conflicts on separate subdirectories. | **Mental-model split (`INC-MI-09`, `INC-MI-10`)**: subagents share the disk (and stale OAuth state) without a window, while new windows get new OAuth state without the disk. |
| **Programmatic Session Chaining** | Local shell scripts (`claude -p`) can invoke fresh sessions directly against arbitrary-sized local repos or patch bundles. | `create_trigger` (`resume_current_conversation: false`) spawns a fresh top-level conversation on an empty VM with an `8,000`-character prompt limit. | Bounded, auditable cloud scheduling independent of whether the user's laptop stays awake. | **Agent cannot self-handoff (`INC-MI-10`)**: `153 KB` git patch bundles exceed the `8,000`-char trigger ceiling and cannot cross isolated VM disks. |

---

## 5. Empirical Benchmark Summary (`W4`: 20-Crystal Ablation & `uv` Latency Telemetry)

### 5.1 20-Crystal Solid-State R&D Triage Ablation (`evals/run_skills_ablation.py`, Commit `baf9fc5`)

| Evaluation Metric (`N = 20`: 6 Valid, 6 Unphysical, 4 Above-Hull, 4 Wrong-Polymorph) | Arm A: Composition Heuristic | Arm B: Naive Geometry Script | Arm C: Antigravity Materials Skills |
| :--- | :---: | :---: | :---: |
| **4-Class R&D Go/No-Go Decision Accuracy** | `8/20` (`40.0%`) | `8/20` (`40.0%`) | **`20/20` (`100.0%`)** |
| **False-Positive Synthesis Spend on Defective Crystals (`14` decoys)** | `11/14` (`78.6%`) | `10/14` (`71.4%`) | **`0/14` (`0.0%`)** |
| **Valid Ground-State Discovery Recall (`6` targets)** | `6/6` (`100.0%`) | `6/6` (`100.0%`) | **`6/6` (`100.0%`)** |
| **Exact `e_above_hull` (`±0.005 eV/atom`)** | `9/20` (`45.0%`) | `10/20` (`50.0%`) | **`20/20` (`100.0%`)** |
| **Exact Minimum Interatomic Distance (`±0.01 Å`)** | `0/20` (`0.0%`) | `20/20` (`100.0%`) | **`20/20` (`100.0%`)** |
| **Exact Primary Cu-Kα XRD `2theta` (`±0.15°`)** | `0/20` (`0.0%`) | `2/20` (`10.0%`) | **`20/20` (`100.0%`)** |
| **Exact Spacegroup Number (`1–230`)** | `0/20` (`0.0%`) | `5/20` (`25.0%`) | **`20/20` (`100.0%`)** |

### 5.2 Measured `uv` Execution Latency Profile Across Scientific Wheel Regimes

| Execution Regime (Ubuntu 24.04 VM, `uv 0.13.9`, `Python 3.12.16`) | Wall-Clock (`real`) | Packages / Disk Footprint | Empirical Bottleneck Observed |
| :--- | :---: | :---: | :--- |
| **Workspace `uv venv .venv` + `uv pip install -r requirements.txt`** | `0.424s` + `4.567s` | `65` pkgs (warm archive) | Fast parallel wheel extraction; unpinned `pymatgen-core` resolves `2026.12.3`. |
| **True Cold-Cache PEP 723 (`uv run --cache-dir /tmp/uv_cold_bench validate_structure.py`)** | **`9.695s`** | `39` pkgs / **`458 MiB`** | Heavy transitive wheels (`scipy 33.7M`, `numpy 15.0M`, `pandas 11.5M`, `matplotlib 9.4M`, `plotly 9.3M`). |
| **First PEP 723 `uv run` per Script (Warm Wheel Cache, New Script Hash)** | `3.964s` – `7.402s` | `39` pkgs × **3 duplicate envs** | `uv` builds a separate env per script (`validate_structure`, `evaluate_hull`, `simulate_xrd`). |
| **Warm PEP 723 `uv run` (Single `pymatgen` Skill Call)** | `1.916s` | `0` installs (`+0.149s` vs `.venv`) | Dominated by `1.767s` Python import initialization of `pymatgen` + `scipy` + `spglib`. |
| **4-Skill `uv run` Subprocess Chain (1 Crystal `C17`) vs. In-Process 20-Crystal Suite** | `8.097s` (1 crystal) vs. `20.228s` (20 crystals × 3 arms) | — | Subprocess-per-crystal scaling costs `~8.1s/crystal` (`~162s` for 20 crystals) vs. `<1s/crystal` in-process. |

---

## 6. Structured Friction Log (10+1-Field Evidence Records, `INC-MI-01` – `INC-MI-10`)

### Incident Summary Matrix

| Attribution Layer | P0 (Blocker / Scientific Risk) | P1 (High Friction) | P2 (Papercut) | Incident IDs |
| :--- | :---: | :---: | :---: | :--- |
| `01 Discovery & Documentation` | 0 | 0 | 0 | *(Secondary on `INC-MI-01`, `INC-MI-03`, `INC-MI-07`, `INC-MI-09`)* |
| `02 Migration & Compatibility` | 1 | 1 | 0 | `INC-MI-01`, `INC-MI-02` *(Secondary on `INC-MI-10`)* |
| `03 Model Capability` | 0 | 1 | 0 | `INC-MI-06` *(Secondary on `INC-MI-05`)* |
| `04 Agent Harness` | 0 | 1 | 1 | `INC-MI-09`, `INC-MI-10` *(Evaluated & ruled out in `INC-MI-06`; secondary on `INC-MI-07`, `INC-MI-08`)* |
| `05 Infrastructure` | 0 | 1 | 0 | `INC-MI-04` *(Secondary on `INC-MI-02`, `INC-MI-08`, `INC-MI-10`)* |
| `06 Entitlement & Quota` | 0 | 0 | 1 | `INC-MI-07` |
| `07 Plugin & Ecosystem` | 0 | 2 | 0 | `INC-MI-03`, `INC-MI-08` *(Secondary on `INC-MI-04`, `INC-MI-05`)* |
| `08 Trust & Governance` | 1 | 0 | 0 | `INC-MI-05` *(Secondary on `INC-MI-01`, `INC-MI-06`)* |

---

### `INC-MI-01`: `[P0]` Brownfield `CLAUDE.md` → `GEMINI.md` Config Drift & Harness-Specific Commit Attribution Hazard

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W1` — Migrate repository rules, pre-registration immutability constraints, and git commit conventions from `CLAUDE.md` (`v0.3`) to Google Antigravity (`v0.4`). |
| **Environment** | Linux Ubuntu 24.04 VM (`x86_64`), Google Antigravity workspace `/home/antigravity/materials-intelligence`, `git` on branch `feat/v0.4-antigravity-skills`. |
| **Expected** | Opening a repository with a root `CLAUDE.md` either prompts to import compatible workspace rules into `GEMINI.md` while filtering out Claude-only commit trailers, or warns when scientific provenance constraints in `README.md` lack machine-readable workspace guardrails. |
| **Actual** | Two brownfield hazards surfaced immediately: (1) Antigravity does not ingest `CLAUDE.md`, leaving workspace sessions unaware of `CLAUDE.md`'s no-reply email mandate (`196768424+dekunsun@users.noreply.github.com`); (2) `CLAUDE.md` line 16 explicitly mandates `Every commit message ends with Co-Authored-By: Claude <noreply@anthropic.com>`—so naively copying or symlinking `CLAUDE.md` to `GEMINI.md` would falsify git attribution for commits authored inside Google Antigravity. In addition, the repository's pre-registration & SHA-256 freeze rules (e.g., `results/csp_far_stage2_20261125T1725Z/config.json` pinning `"tests/check_far_stage2.py": "6b387395..."`) existed only in `README.md` prose (`lines 43–50`), not in `CLAUDE.md`. |
| **Evidence** | `CLAUDE.md:16` (`Co-Authored-By: Claude <noreply@anthropic.com>`); `results/csp_far_stage2_20261125T1725Z/config.json:31` (pinned SHA-256 of `tests/check_far_stage2.py`); mitigated in [`GEMINI.md`](../GEMINI.md) commit `5176e0d`. |
| **Reproduction** | 1. Inspect `CLAUDE.md` and `rg "tests/" results/` in `materials-intelligence` (`c3edf23`). 2. Observe absence of `GEMINI.md` and presence of hardcoded `Co-Authored-By: Claude` rule in `CLAUDE.md:16` alongside SHA-256 test-file hash locks in `results/csp_far_stage2_20261125T1725Z/config.json`. |
| **Impact** | **High governance & provenance risk (`P0`)**: Copying `CLAUDE.md` verbatim misattributes Antigravity commits to a competing harness, while omitting `GEMINI.md` risks modifying `v0.3` files whose SHA-256 digests are locked in published `results/*/config.json`. |
| **Workaround** | Authored a dedicated [`GEMINI.md`](../GEMINI.md) (`5176e0d`) coexisting alongside unmodified `CLAUDE.md`, explicitly overriding `CLAUDE.md` line 16 for Antigravity commits and codifying `results/*` + `tests/check_*.py` SHA-256 immutability. |
| **Attribution** | **`02 Migration & Compatibility`** (secondary: `08 Trust & Governance`, `01 Discovery & Documentation`) |
| **Owner Team Hypothesis** | **Antigravity Core DX & CLI Migration Team** — add a `CLAUDE.md` / `.cursorrules` semantic importer (`antigravity init --from-claude`) that sanitizes vendor-specific `Co-Authored-By` trailers while preserving author identity and directory immutability rules. |
| **Status** | `Reproduced — Mitigated Locally in Commit 5176e0d` |
| **Recommended Lever & Exit Metric** | Ship 1-click / CLI brownfield rule importer with vendor-trailer sanitization. *Exit metric:* `0` false cross-vendor `Co-Authored-By` trailers; `<60s` `CLAUDE.md` → `GEMINI.md` onboarding. |

---

### `INC-MI-02`: `[P1]` Three-Era Scientific Dependency Divergence, Transitive `pymatgen-core` Drift, and Unguarded `data/raw` Test Crashes

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W1` — Provision Python 3.12 environment and execute all 7 baseline verification scripts (`tests/check_*.py`). |
| **Environment** | Ubuntu 24.04 VM, `/opt/pyenv/shims/python3` (`3.12.16`), `/opt/pipx/bin/uv` (`0.13.9`), clean clone (`.gitignore` excludes `.venv/` and `data/raw/`). |
| **Expected** | Clear separation between core unit checks and external-data checks, deterministic sub-package pinning under `requirements.txt`, and standard POSIX timing utilities. |
| **Actual** | Four concrete baseline frictions occurred during `W1`: (1) Bare VM `python3` has zero preinstalled scientific packages (`numpy`, `pandas`, `scipy`, `pymatgen`, `yaml` all `ModuleNotFoundError`) and `/usr/bin/time` is absent (`exit code 127`, requiring bash builtin `time`); (2) Installing `requirements.txt` (`pymatgen==2026.10.24`) via `uv pip install` (`4.567s`) resolved unpinned transitive **`pymatgen-core==2026.12.3`** (a December 2026 release newer than the October `2026.10.24` meta-package pin in `results/thermal_20261121T174521Z/env.json`); (3) The repository spans three incompatible Python eras (`Python 3.12` `requirements.txt`, `Python 3.8.20 + torch==1.9.0 + pymatgen==2023.8.10` in `src/csp/requirements-equicsp.txt`, and `Python 3.14` upstream `matbench-discovery`); (4) Running `for f in tests/check_*.py` passed `4/7` standalone suites (`76/76` assertions `ALL_OK`), whereas `3/7` scripts (`check_csp_official_port.py`, `check_csp_r_data.py`, `check_thermal_official_port.py`) crashed with unhandled `FileNotFoundError` / `IndexError` when `.gitignore`d ~0.9 GB `data/raw/` was absent (unlike `check_init_pilot.py:82`, which gracefully prints `SKIP reference checks`). |
| **Evidence** | `uv pip install` log: `+ pymatgen==2026.10.24`, `+ pymatgen-core==2026.12.3`, `+ spglib==2.8.0`; `FileNotFoundError: '.../data/raw/mbd_src/matbench-discovery/matbench_discovery/metrics/discovery.py'` (`check_csp_official_port.py:19`); `FileNotFoundError: 'data/raw/equicsp_data/MANIFEST.json'` (`check_csp_r_data.py:20`); `IndexError: list index out of range` (`check_thermal_official_port.py:13`). |
| **Reproduction** | 1. `uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt` 2. Run `for f in tests/check_*.py; do .venv/bin/python -I "$f"; done` on a fresh clone without `data/raw/`. |
| **Impact** | `~10 mins` triage time; unpinned `pymatgen-core` across meta-package splits can introduce subtle element-radius or symmetry drift over time; unguarded `data/raw` crashes look like regressions to automated CI agents if undocumented. |
| **Workaround** | Preserved all 7 `v0.3` `tests/check_*.py` byte-for-byte untouched (protecting SHA-256 provenance), documented the exact 5 standalone checks vs. 3 `data/raw`-gated checks in [`GEMINI.md`](../GEMINI.md) Section 5, and isolated new `v0.4` skills via PEP 723 `uv run`. |
| **Attribution** | **`02 Migration & Compatibility`** (secondary: `05 Infrastructure`) |
| **Owner Team Hypothesis** | **Antigravity `env-setup` Skill & Runtime Infrastructure Team** — detect `uv.lock` absence / split meta-packages (`pymatgen` vs. `pymatgen-core`) during `env-setup` and classify repository tests into standalone vs. external-dataset tiers automatically. |
| **Status** | `Reproduced — Documented & Isolated in Commit 5176e0d` |
| **Recommended Lever & Exit Metric** | Enhance Antigravity's built-in `env-setup` skill to emit a `uv lock` recommendation when meta-packages float transitive `*-core` wheels and flag `.gitignore`d data dependencies in test discovery. |

---

### `INC-MI-03`: `[P1]` Path Asymmetry Between Partner Plugin Repository Layout (`skills/`) and Local Workspace Discovery (`.agents/skills/`)

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W2` — Package `materials-intelligence` (`v0.4.0`) matching `google-deepmind/science-skills` (`v1.4.0`) while testing local workspace skill discovery in Antigravity. |
| **Environment** | Antigravity VM, reference repo `/home/antigravity/science-skills` (`plugin.json` v1.4.0), target repo `/home/antigravity/materials-intelligence`, `list_skills` & `lookup_skills` harness tools. |
| **Expected** | When authoring a plugin repository containing a valid root `plugin.json` + `skills/<name>/SKILL.md`, Antigravity's workspace skill registry should either discover `<repo>/skills/*/SKILL.md` in local dev mode or provide a single `antigravity plugin link` command. |
| **Actual** | `google-deepmind/science-skills` places `plugin.json` at repository root and skills at `<repo>/skills/<skill>/SKILL.md` (for `npx skills add <owner>/<repo>`). However, inspecting Antigravity's `list_skills` tool output and built-in `migrate-workflows` specification confirmed that local workspace auto-discovery scans `<workspace_root>/.agents/skills/<name>/SKILL.md` and `~/.gemini/config/skills/<name>/SKILL.md`—meaning neither `/home/antigravity/science-skills/skills/*` nor `/home/antigravity/materials-intelligence/skills/*` appear in `list_skills` during local plugin authoring unless installed globally or routed via `GEMINI.md`. |
| **Evidence** | `list_skills` output returned only `env-setup`, `generative_ui`, `migrate-workflows`, `web-app-development`; `migrate-workflows` Step 1 documents `<workspace>/.agents/skills/<name>/SKILL.md`; `/home/antigravity/science-skills` directory listing (`plugin.json` + `skills/`). |
| **Reproduction** | 1. Open workspace containing `plugin.json` + `skills/cif-structure-validator/SKILL.md`. 2. Call `list_skills`. 3. Observe that root `skills/*` are not registered in the active workspace skill list. |
| **Impact** | Confuses first-time scientific plugin partners who follow `google-deepmind/science-skills` layout (`plugin.json` + `skills/`) and wonder why `/<skill-name>` slash commands do not auto-populate locally before publishing. |
| **Workaround** | Documented explicit `uv run skills/<skill>/scripts/<script>.py` invocation contracts in [`GEMINI.md`](../GEMINI.md) Section 3 and verified all `SKILL.md` frontmatter + scripts via [`tests/check_antigravity_skills.py`](../tests/check_antigravity_skills.py) (`7321ec3`). |
| **Attribution** | **`07 Plugin & Ecosystem`** (secondary: `01 Discovery & Documentation`) |
| **Owner Team Hypothesis** | **Partner Programs & Skills Marketplace Engineering** — recognize root `plugin.json` + `skills/*/SKILL.md` in open workspaces (or ship `antigravity skills link .`) so plugin authors get live local discovery without duplicating files into `.agents/skills/`. |
| **Status** | `Reproduced — Workaround Documented in GEMINI.md (5176e0d / 7321ec3)` |
| **Recommended Lever & Exit Metric** | Auto-mount workspace `plugin.json` `skills/` directories in local dev mode (with a `Dev Plugin` badge). *Exit metric:* Zero directory duplication between local dev and `npx skills add` publishing. |

---

### `INC-MI-04`: `[P1]` PEP 723 Per-Script Environment Multiplication (`3 × 39` Packages) & Subprocess Import Overhead in Batch Screening

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W2` & `W4` — Execute PEP 723 `uv run` skills (`pymatgen==2026.10.24`) across cold-cache, warm-wheel-cache, and 20-crystal batch screening regimes. |
| **Environment** | Ubuntu 24.04 VM, `/opt/pipx/bin/uv 0.13.9`, `~/.cache/uv/environments-v2`, `Python 3.12.16`. |
| **Expected** | Three scripts inside the same plugin declaring identical PEP 723 metadata (`requires-python = ">=3.11"`, `dependencies = ["pymatgen==2026.10.24"]`) share one cached environment, and batch evaluations run efficiently. |
| **Actual** | Empirical profiling uncovered three quantitative bottlenecks: (1) **True cold-cache cost**: `uv run --cache-dir /tmp/uv_cold_bench validate_structure.py` took **`9.695s`** (`user 6.072s, sys 5.789s`) and downloaded **`458 MiB` across 39 packages** (`scipy 33.7 MiB`, `numpy 15.0 MiB`, `pandas 11.5 MiB`, `matplotlib 9.4 MiB`, `plotly 9.3 MiB`, `pillow 6.8 MiB`, `sympy 6.0 MiB`) because `pymatgen` pulls visualization stacks even for headless CIF validation; (2) **Per-script env duplication**: Even with warm wheels, first-run `uv run` installed 39 packages **three separate times** for `validate_structure.py` (`3.964s`), `evaluate_hull.py` (`6.092s`), and `simulate_xrd.py` (`7.402s`); (3) **Batch subprocess import tax**: Warm `uv run` costs **`1.916s`** per call (`1.767s` Python `pymatgen`/`scipy`/`spglib` import + `0.149s` `uv` check). A 4-skill `uv run` chain on 1 crystal (`C17`) took **`8.097s`**, projecting to `~162s` for 20 crystals via CLI subprocesses versus **`20.228s` total** for all 20 crystals × 3 arms + figure generation when importing the skill modules in-process! |
| **Evidence** | Measured timings recorded in terminal logs & [`results/antigravity_v04_eval/summary_metrics.json`](../results/antigravity_v04_eval/summary_metrics.json): `"in_process_20_crystal_3_arm_total_seconds": 20.228`, `"warm_uv_run_4_skill_subprocess_chain_1_crystal_seconds": 8.097` (commit `baf9fc5`). |
| **Reproduction** | 1. Run `time uv run --cache-dir /tmp/uv_cold skills/cif-structure-validator/scripts/validate_structure.py --input results/antigravity_v04_eval/crystals/C01_candidate.cif --output /tmp/out.json`. 2. Run `evaluate_hull.py` and `simulate_xrd.py` sequentially and observe separate `Installed 39 packages` builds. |
| **Impact** | `8×` throughput penalty (`~162s` vs. `20.2s`) on 20-item screening batches; `458 MiB` cold download can trip tight default tool-call timeouts (`5–10s`) on uncached sandboxes. |
| **Workaround** | Designed every skill script (`validate_structure.py`, `evaluate_hull.py`, `simulate_xrd.py`, `evaluate_gate.py`) with clean importable Python APIs alongside PEP 723 CLI `main()`, and supported batch `--candidate-json` / in-process module loading for multi-crystal evaluations while verifying CLI parity via subprocess tests. |
| **Attribution** | **`05 Infrastructure`** (secondary: `07 Plugin & Ecosystem`) |
| **Owner Team Hypothesis** | **Runtime Infrastructure & `science-skills` Template Team** — document `--batch-input` JSONL patterns in the `science-skills` author guide for heavy scientific libraries (`pymatgen`, `rdkit`, `biopython`) and pre-warm common scientific wheels in Antigravity cloud VMs. |
| **Status** | `Reproduced — Mitigated via Dual CLI/Importable Architecture (7321ec3, baf9fc5)` |
| **Recommended Lever & Exit Metric** | Add `--batch` CLI pattern to official `science-skills` templates and pre-populate `pymatgen-core`/`scipy`/`numpy` in Science VM images. *Exit metric:* `<2s` first-turn skill latency; `>10` crystals/sec batch throughput. |

---

### `INC-MI-05`: `[P0]` Silent GGA vs. GGA+U Reference Hull Mixing & Non-Integer Composition Exception Caught by Physics Contract Tests

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W2` & `W3` — Build `cif-structure-validator` oxidation-state checker and `phase-stability-hull` reference competing-phase database, and verify via `tests/check_antigravity_skills.py`. |
| **Environment** | Antigravity VM, `.venv` (`pymatgen==2026.10.24`, `pymatgen-core==2026.12.3`). |
| **Expected** | Multi-component convex hulls (`Li-Fe-P-O`, `Ti-O`) place known experimental ground states (`LiFePO4` triphylite, `TiO2` rutile) at `e_above_hull = 0.000 eV/atom`, and `oxi_state_guesses()` handles disordered/fractional compositions without crashing. |
| **Actual** | Two subtle domain-library traps surfaced during skill engineering: (1) Calling `Composition("Al2O2.5").oxi_state_guesses()` directly raised `ValueError: Charge balance analysis requires integer values in Composition!` (`pymatgen/core/composition.py:1160`), requiring pre-normalization via `get_integer_formula_and_factor()` + `is_ordered` guards; (2) In the initial draft of `reference_phases_dft.json`, pairing an uncorrected GGA `FeO` energy (`-8.1180 eV/atom`) with Hubbard-`+U` `LiFePO4` (`-7.5150 eV/atom`) lowered the `Li3PO4 + 3 FeO + P2O5` decomposition simplex to `-7.558 eV/atom`, falsely pushing ground-state `LiFePO4` to `e_above_hull = +0.0430 eV/atom` (`HOLD_FOR_CALIBRATION` instead of `ADVANCE`). `tests/check_antigravity_skills.py` immediately caught the `0.043 eV/atom` hull error on first execution (`FAIL phase-stability-hull: ground-state LiFePO4 e_above_hull=0.0`). |
| **Evidence** | Traceback `pymatgen/core/composition.py:1160: ValueError: Charge balance analysis requires integer values in Composition!`; Hull audit log `ABOVE HULL: ref-LiFePO4 LiFePO4 e_hull= 0.043 e_pa= -7.515`; fixed and verified `34/34 ALL_OK` in commit `7321ec3`. |
| **Reproduction** | Construct a `PhaseDiagram` mixing uncorrected GGA `FeO` (`-8.118 eV/atom`) with GGA+U `LiFePO4` (`-7.515 eV/atom`) and query `get_e_above_hull(LiFePO4)` (`0.043 eV/atom` > `0.025 eV/atom` stable cutoff). |
| **Impact** | **Critical scientific validity risk (`P0`)**: Without Tier-2 domain physics assertions on known ground-state fixtures, mixed DFT functional references silently misclassify synthesisable battery cathodes/electrolytes. |
| **Workaround** | Audited all 12 chemical systems in `reference_phases_dft.json` programmatically against `PhaseDiagram` (`e_above_hull == 0.0` verified for every ground-state vertex using consistent MP2020-compatible energies) and guarded `validate_structure.py` with `get_integer_formula_and_factor()`. |
| **Attribution** | **`08 Trust & Governance`** (secondary: `03 Model Capability`, `07 Plugin & Ecosystem`) |
| **Owner Team Hypothesis** | **Science QA & Partner Marketplace Team** — require Tier-2 "known ground-state / positive & negative control" fixture tests alongside Tier-1 CLI schema checks for all scientific plugins submitted to Antigravity Customizations. |
| **Status** | `Caught by Contract Suite & Resolved in Commit 7321ec3` |
| **Recommended Lever & Exit Metric** | Mandate positive/negative scientific control fixtures (`tests/check_<plugin>.py`) in the `science-skills` Partner Submission Checklist. *Exit metric:* `100%` of Marketplace science skills ship automated physical invariant checks. |

---

### `INC-MI-06`: `[P1]` Crystallographic ITA Origin-Choice (`1` vs. `2`) Silent Corruption in `Structure.from_spacegroup` (`03` vs. `04` Isolated)

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W3` & `W4` — Construct realistic tetragonal garnet `Li7La3Zr2O12` (`I4_1/acd`, #142) and anatase `TiO2` (`I4_1/amd`, #141, case `C17`) structures via `pymatgen`. |
| **Environment** | Antigravity VM, `.venv` (`pymatgen==2026.10.24`, `spglib==2.8.0`), `evals/run_skills_ablation.py`. |
| **Expected** | Literature Wyckoff coordinates for Awaka et al. (2011) tetragonal `Li7La3Zr2O12` (`I4_1/acd:2`) and anatase `TiO2` (`I4_1/amd:2`) generate valid `192`-atom (`d_min = 1.84 Å`) and `12`-atom (`d_min = 1.93 Å`) crystals. |
| **Actual** | Passing `"I4_1/acd:2"` to `Structure.from_spacegroup` raised `ValueError: Bad international symbol 'I4_1/acd:2'` (`pymatgen/symmetry/groups.py:396`), while passing integer `142` or `"I4_1/amd"` silently applied **ITA Origin Choice 1** symmetry operations to **ITA Origin Choice 2** fractional coordinates! For LLZO, unshifted coordinates generated a wrong `232`-atom `Li10La6ZrO12` cell with `1.157 Å O-O` clashes; for `C17` Anatase `TiO2`, Origin-2 coordinates `[[0, 0.75, 0.125], [0, 0.75, 0.333]]` under Origin-1 operators created an unphysical `1.397 Å O-O` clash, which `cif-structure-validator` immediately flagged (`19/20` on initial benchmark run → `20/20` after applying exact Origin-1 coordinates `[[0,0,0], [0,0,0.2081]]` and LLZO origin shift `(0, -0.25, +0.125)`). |
| **Evidence** | **2-Step `03` vs. `04` Isolation Check:** (1) *Harness check:* Full untampered Python tracebacks and `REPORT.md` table (`C17` `True d_min = 1.397 Å`) were delivered cleanly by the Antigravity tool harness (zero context truncation → NOT `04 Harness`). (2) *Model check:* Model parameterization initially paired ITA Origin-2 coordinates with `pymatgen`'s Origin-1 `from_spacegroup` default (`03 Model Capability`), which our `cif-structure-validator` skill caught deterministically! Resolved in commit `baf9fc5`. |
| **Reproduction** | Run `Structure.from_spacegroup("I4_1/amd", Lattice.tetragonal(3.785, 9.514), ["Ti", "O"], [[0, 0.75, 0.125], [0, 0.75, 0.333]])` and pass resulting CIF into `uv run skills/cif-structure-validator/scripts/validate_structure.py` (`FAIL: STERIC_CLASH`, `min_d = 1.397 Å`). |
| **Impact** | Without `cif-structure-validator` in the loop, LLM-generated `Structure.from_spacegroup` scripts silently fabricate clashing crystal structures for all 24 centrosymmetric spacegroups that have two ITA origin choices (`#141`, `#142`, `#227`, etc.). |
| **Workaround** | Applied exact ITA Origin-2 → Origin-1 translation `(0, -1/4, +1/8)` for `#142` LLZO (`192` sites, `BVAnalyzer` `PASS`, `min_d = 1.838 Å`) and Origin-1 Wyckoff positions for `#141` anatase (`12` sites, `min_d = 1.934 Å`), achieving `20/20` (`100.0%`) benchmark accuracy (`baf9fc5`). |
| **Attribution** | **`03 Model Capability`** (mitigated by **`08 Trust & Governance`** domain skill guardrail) |
| **Owner Team Hypothesis** | **Gemini Science Post-Training & `materials-intelligence` Plugin Authors** — embed explicit ITA origin-choice verification (`cif-structure-validator` post-generation hook) whenever generating crystal structures programmatically. |
| **Status** | `Caught by cif-structure-validator & Resolved in Commit baf9fc5` |
| **Recommended Lever & Exit Metric** | Include `cif-structure-validator` as a mandatory post-generation verification step in solid-state materials skills & model post-training RL environments. *Exit metric:* `0%` unflagged ITA origin-choice clashes reaching DFT/MLIP queues. |

---

### `INC-MI-07`: `[P2]` Missing Pre-Flight Entitlement / Credential Introspection Contract for Headless Multi-Arm Evaluations

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W4` & `W5` — Configure and execute a 3-arm capability benchmark (`evals/run_skills_ablation.py`) inside a headless subagent VM with `Connected plugins: none`. |
| **Environment** | Antigravity remote Linux VM, `<plugins> Connected plugins: none`, `/opt/antigravity/bin` stand-in OAuth wrappers restricted when disconnected, `GEMINI_API_KEY` / `GOOGLE_API_KEY` unset in shell environment. |
| **Expected** | A documented environment/entitlement introspection variable or `antigravity eval status` helper exposing active model-API entitlements, connected plugins, and quota budget before launching batch evaluations. |
| **Actual** | Shell inspection (`env \| grep -E 'API_KEY'`) confirmed no external LLM API key is injected into the workspace environment by default, while `/opt/antigravity/bin` holds plugin CLI binaries whose execution is prohibited when `Connected plugins: none`. Without a standard harness environment manifest, evaluation scripts must manually probe `os.environ` and avoid unentitled binaries to uphold scientific honesty (`external_llm_api_key_present: false`). |
| **Evidence** | `env \| grep -E 'API_KEY\|UV\|PYTHON'` output (no `*_API_KEY` present); [`results/antigravity_v04_eval/config.json`](../results/antigravity_v04_eval/config.json) (`"external_llm_api_key_present": false`); commit `baf9fc5`. |
| **Reproduction** | Inspect `os.environ` inside a fresh Antigravity cloud devbox with zero connected plugins and run `evals/run_skills_ablation.py`. |
| **Impact** | Low blocking impact once gated (`P2`), but creates methodological ambiguity for external benchmark authors comparing deterministic baselines vs. live model-API calls across local and cloud workspaces. |
| **Workaround** | Implemented explicit pre-flight credential detection in [`evals/run_skills_ablation.py`](../evals/run_skills_ablation.py), logged `"external_llm_api_key_present": false` in `config.json`, and structured Arms A/B/C as 100% transparent, deterministic executable baselines (`baf9fc5`). |
| **Attribution** | **`06 Entitlement & Quota`** (secondary: `04 Agent Harness`, `01 Discovery & Documentation`) |
| **Owner Team Hypothesis** | **Product Ops, Entitlements & CLI Harness Team** — expose read-only `ANTIGRAVITY_CONNECTED_PLUGINS` / `ANTIGRAVITY_EVAL_MODE` environment metadata (and pre-flight quota burn estimates for multi-agent batch runs). |
| **Status** | `Observed — Explicitly Logged in Benchmark Provenance (baf9fc5)` |
| **Recommended Lever & Exit Metric** | Inject standardized read-only runtime capability metadata (`ANTIGRAVITY_RUNTIME_MANIFEST`) into workspace shells and surface pre-flight quota estimates before batch/subagent launches. |

---

### `INC-MI-08`: `[P1]` Mid-Session OAuth `<plugin-card>` Safari WebKit Renderer Freeze & Missing In-Session Credential Hot-Reload

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W5` — Connect official `github` OAuth plugin mid-session via inline `<plugin-card catalog-id="github">` to push completed `main` commits from the cloud VM directly to `github.com/dekunsun/*`. |
| **Environment** | macOS client (default system browser Safari / WebKit) + Google Antigravity Remote Agents Linux VM (`Connected plugins: none` at conversation boot). |
| **Expected** | Clicking `Add / Connect` on `<plugin-card>` completes OAuth smoothly (or lets the user open the flow in Chrome) and immediately enables `git push` inside the active workspace where 2+ hours of scientific code and commits reside. |
| **Actual** | Two compounded frictions blocked direct mid-session push: (1) **Client OAuth launch hang on macOS Safari**: Clicking the inline `<plugin-card>` routed to Safari, where WebKit froze under the long artifact-heavy conversation DOM (`"This webpage and one other page are not responding. To visit the selected page, the page 'Google Antigravity' must be force reloaded"`), forcing manual migration to Google Chrome (`https://antigravity.google.com`) to complete OAuth; (2) **Isolated-VM credential dead-end**: Even after GitHub OAuth succeeded in Chrome, `GIT_TERMINAL_PROMPT=0 git push --dry-run origin feat/v0.4-antigravity-skills` inside the active session still failed (`fatal: could not read Username for 'https://github.com'`) because Remote Agent VMs bind OAuth proxy credentials only at conversation creation time, while starting a `+ New Chat` provisions a fresh isolated VM that does not share `/home/antigravity/*` with the completed workspace. |
| **Evidence** | Client dialog: `"This webpage and one other page are not responding... 'Google Antigravity' must be force reloaded"`; VM terminal log: `fatal: could not read Username for 'https://github.com': terminal prompts disabled`. |
| **Reproduction** | 1. Run a multi-artifact Remote Agent session started with `Connected plugins: none` on macOS with Safari as default browser. 2. Click `<plugin-card catalog-id="github">`. 3. Complete OAuth in Chrome and attempt `git push` from the existing conversation. |
| **Impact** | **`~15 mins` recovery & high abandonment risk (`P1`)**: Users who connect GitHub *after* finishing engineering work hit a structural catch-22 (old VM has the code without credentials; new VM has credentials without the code). |
| **Workaround** | Completed OAuth via `https://antigravity.google.com` in Chrome and exported a verified self-contained fast-forward bundle (`sync_both_repos_to_main.sh` / `.patch` files) portable to `+ New Chat` or local macOS `git am`. |
| **Attribution** | **`07 Plugin & Ecosystem`** (secondary: `04 Agent Harness`, `05 Infrastructure`) |
| **Owner Team Hypothesis** | **Remote Agents Token Proxy & Web/Desktop Client UX Team** — support dynamic OAuth token hot-reload into running Remote Agent egress proxies, and add a `"Copy OAuth Link"` secondary action on `<plugin-card>` + DOM virtualization for long conversations on WebKit. |
| **Status** | `Reproduced Live — Workaround Bundled via Portable Patch Script` |
| **Recommended Lever & Exit Metric** | Enable hot-attaching newly authorized OAuth plugins to active Remote Agent VMs without requiring a new isolated session. *Exit metric:* `git push` succeeds `<5s` after in-chat `<plugin-card>` OAuth completion; `0` WebKit forced reloads. |

---

### `INC-MI-09`: `[P2]` UX Mental-Model Mismatch Between Background `invoke_subagent` (`conversation://`) and Opening a Separate Top-Level Window

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W1`–`W5` — User requested *"你可以再开一个对话，开始做 materials-intelligence 项目吗？"* expecting a separate visible chat window/session running alongside `BioEvidenceBench`. |
| **Environment** | Google Antigravity Remote Agents UI, `invoke_subagent` (`TypeName: "self"`, `Workspace: "inherit"`). |
| **Expected** | Asking the agent to "open another conversation" for a second repository either spawns a visible sibling session/tab in the left Conversations sidebar or clearly distinguishes an in-session background worker from a new window. |
| **Actual** | `invoke_subagent` (`TypeName: "self"`) executed concurrently in an isolated LLM context (`conversation://36d255c99d328935ee955c58ea778f69`) sharing `/home/antigravity`, completing all 4 skills and benchmarks in the background—but because child subagent threads do not appear as top-level windows/tabs in the left sidebar, the user had to ask whether it was actually running in another session or still inside the same session. |
| **Evidence** | User prompt (`2026-12-08T15:11:42-08:00` & `15:29:29-08:00`): *"我说新开一个session，其实还是在同一个 session，我期待的是一个新窗口"*; subagent transcript `36d255c99d328935ee955c58ea778f69`. |
| **Reproduction** | Ask an active agent to "open a new conversation for project B" while keeping project A open; observe `invoke_subagent` renders an inline `conversation://` link rather than a top-level sidebar window. |
| **Impact** | UX mental-model ambiguity (`P2`) around concurrency visibility, plugin state boundaries, and window management during multi-repo R&D workflows. |
| **Workaround** | Clarified in-session background subagent concurrency (`conversation://` inspector + isolated directory `/home/antigravity/materials-intelligence`) vs. `+ New Chat` top-level VM sessions. |
| **Attribution** | **`04 Agent Harness`** (secondary: `01 Discovery & Documentation`) |
| **Owner Team Hypothesis** | **Antigravity App / Web Multi-Agent UX Team** — render active `self` subagents as expandable child items (with a `"Pop out to split view / new window"` button) in the left Conversations sidebar. |
| **Status** | `Observed Live — Documented in Field Report` |
| **Recommended Lever & Exit Metric** | Add sidebar subagent tree + `"Fork / Open in New Window"` affordance. *Exit metric:* `100%` visibility of parallel agent threads without hunting for inline `conversation://` links. |

---

### `INC-MI-10`: `[P1]` Cross-Session VM Disk Isolation & `8,000`-Char Trigger Cap Prevent Agent-Assisted Workspace Handoff (Architectural Divergence vs. Claude Code Shared Host State)

| Field | Recorded Evidence |
| :--- | :--- |
| **Task** | `W5` — User asked *"你能自己开一个新对话，做这件事情吗"* so the agent could automatically spawn a new GitHub-authenticated top-level conversation and push the `153 KB` multi-repo patch bundle (`sync_both_repos_to_main.sh`) without manual download/upload. |
| **Environment** | Google Antigravity Remote Agents (`Nothing is shared with the user's other conversations`, `create_trigger` `prompt` cap `8,000` chars) contrasted against Claude Code local-host CLI (`shared host working tree + live OS credentials`). |
| **Expected** | Developers migrating from Claude Code expect a second conversation/session on the same project—or an agent-initiated session handoff—to access the existing uncommitted/unpushed repository state without manually downloading files to their laptop and dragging them back into a new chat box. |
| **Actual** | Unlike Claude Code—where every terminal tab shares the local filesystem and live `~/.gitconfig` / `gh auth` credentials—Antigravity isolates each top-level `+ New Chat` in its own ephemeral cloud VM for security and reproducibility. Consequently: (1) `invoke_subagent` shares the current VM disk (`/home/antigravity`) *and* its stale pre-OAuth `Connected plugins: none` snapshot; (2) `create_trigger` (`resume_current_conversation: false`) can start a fresh top-level conversation with the newly connected GitHub OAuth token, *but* boots an empty VM disk and restricts `prompt` payloads to `8,000` characters (`19×` smaller than the `153,279`-byte `sync_both_repos_to_main.sh` patch script). Neither tool path allows automated cross-session workspace handoff. |
| **Evidence** | User prompts (`2026-12-08T16:35:09-08:00` & `16:37:28-08:00`); `export_patches/sync_both_repos_to_main.sh` (`153,279` bytes vs. `create_trigger` `8,000`-character schema limit); platform isolation rule (`Nothing is shared with the user's other conversations`). |
| **Reproduction** | 1. Author >100 KB of multi-commit changes in a Remote Agent VM started prior to GitHub OAuth connection. 2. Connect GitHub OAuth on the account. 3. Attempt to delegate `git push` automatically via either `invoke_subagent` (lacks new OAuth token) or `create_trigger` with `resume_current_conversation: false` (new VM lacks `/home/antigravity` files and rejects >8,000-char payloads). |
| **Impact** | **High workflow-continuity friction (`P1`) for Claude Code / Cursor migrants**: Forces a manual 3-step human relay (download `.sh` bundle from VM A → open `+ New Chat` VM B → drag-and-drop upload `.sh` bundle to run `git am && git push`). |
| **Workaround** | Packaged both repositories' fast-forward commit chains into a single idempotent `153 KB` script (`export_patches/sync_both_repos_to_main.sh`) verified via clean temporary-clone `git am` prior to user upload into `+ New Chat`. |
| **Attribution** | **`04 Agent Harness`** (secondary: `05 Infrastructure`, `02 Migration & Compatibility`) |
| **Owner Team Hypothesis** | **Remote Agents Orchestration & Workspace Snapshot Team** — add an explicit, user-approved **"Fork / Handoff Workspace Snapshot to New Chat"** primitive (or shared cloud volume mount option) that clones `/home/antigravity` into a newly authenticated top-level session while preserving default VM isolation across unrelated chats. |
| **Status** | `Reproduced Live — Architectural Contrast vs. Claude Code Documented` |
| **Recommended Lever & Exit Metric** | Ship 1-click / agent-proposable `"Continue in New Chat with Workspace Snapshot"` handoff (refreshing plugin OAuth bindings while carrying disk state). *Exit metric:* `0` manual file download/re-upload relays across session transitions. |

---

## 7. Prioritized Product & Partner Program Roadmap

| Priority | Initiative | Target Layer(s) | Effort | Concrete Deliverable & Measurable Exit Criteria |
| :---: | :--- | :---: | :---: | :--- |
| **`P0`** | **Sanitized Brownfield Rule Importer (`antigravity init --from-claude`)** | `02`, `08`, `01` | Low | CLI & IDE banner detecting `CLAUDE.md` / `.cursorrules`, generating `GEMINI.md`, preserving `git config` / frozen-path hashes, and **stripping cross-vendor `Co-Authored-By` trailers** (`INC-MI-01`). *Exit:* `<60s` migration, `0` false attribution commits. |
| **`P0`** | **`antigravity skills lint` (Tier-1 Schema + Tier-2 Scientific Control Runner)** | `07`, `08`, `05` | Medium | Official partner validator checking `plugin.json`, `SKILL.md` frontmatter, PEP 723 cold-cache build time, `--output` JSON provenance, and mandatory positive/negative domain control fixtures (`INC-MI-05`). *Exit:* `100%` of Marketplace science plugins validated in CI. |
| **`P1`** | **In-Session OAuth Hot-Reload & Cross-Session Workspace Snapshot Handoff** | `07`, `04`, `05` | Medium | Hot-inject newly authorized OAuth tokens into active Remote Agent egress proxies (`INC-MI-08`), add `"Continue in New Chat with Workspace Snapshot"` to bridge isolated cloud VMs with Claude Code's shared-disk ergonomics (`INC-MI-10`), and add `"Copy OAuth Link"` on `<plugin-card>`. *Exit:* `0` stranded commits or manual patch download/re-upload relays. |
| **`P1`** | **Unified Local Dev Plugin Discovery (`plugin.json` ↔ `.agents/skills/`)** | `07`, `01` | Low | Automatically register `<workspace>/skills/*/SKILL.md` when `<workspace>/plugin.json` is present (`INC-MI-03`). *Exit:* Local `/<skill>` discovery works identically to post-publish `npx skills add`. |
| **`P1`** | **Shared PEP 723 Dependency-Hash Cache & `--batch` Science Skill Pattern** | `05`, `07` | Medium | Deduplicate `uv` script environments across identical `# /// script` blocks within a plugin and pre-warm `pymatgen-core`/`scipy`/`numpy` on Science VMs (`INC-MI-04`). *Exit:* `3×` disk/build reduction; `>10` structures/sec batch throughput. |
| **`P2`** | **Sidebar Subagent Tree & `"Pop Out to New Window"` Affordance** | `04`, `01` | Low | Surface active `invoke_subagent` threads under the parent session in the left sidebar with split-pane / pop-out controls (`INC-MI-09`) alongside `ANTIGRAVITY_RUNTIME_MANIFEST` shell metadata (`INC-MI-02`, `INC-MI-07`). |
