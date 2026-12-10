# Materials Intelligence: From Research to Market

**A market-led strategy for AI materials discovery, scientific validation, and commercialization**

**English** · [中文](README_zh.md)

> Status: v0.4.2, 10 December 2026. The analysis (market, technical and decision layers) is unchanged since v0.3 (30 November 2026); v0.4 adds four agent skills and a trial of them on real data. An outside-in analysis using public information only; it does not represent the plans of Google DeepMind or any company. Every recommendation is an inference and is marked as such; unverified numbers are marked unverified.

## What this project does

Core question:

> Based on public evidence, to turn AI materials-discovery capability into industrial impact, which markets should come first, which technical bottlenecks should be solved, which business model should be chosen, and how should research and lab resources be allocated?

The approach has three layers: the market layer gives buyers' thresholds; the technical layer reproduces public benchmarks and finds where their conclusions stop holding; the decision layer combines both into investment recommendations. The project does not propose new algorithms or benchmarks; it tests existing research and benchmarks, then turns the evidence into resource decisions.

## Results at a glance

| Module | What was done | Main findings | Report |
|---|---|---|---|
| Solid-state electrolytes | Used 499 measured OBELiX compositions as an offline lab and compared how many experiments six selection policies need | In known chemical families, prior measured data saves far more experiments than the differences between algorithms; with whole doping series held out, ML saves only 3–4 more experiments than a "test sulfides first" rule; transfer to a new family works for sulfides and fails for oxides | [modules/battery/REPORT.md](modules/battery/REPORT.md) |
| Chip cooling | Re-scored 62 models on Matbench Discovery's κ_SRME, with a rule-of-thumb baseline and measured values for 7 materials | On 103 simple binary compounds, the better models rank high-conductivity candidates almost identically, but the test set is too easy to show that discovery is solved; the DFT reference is 10–27% below measurement for 6 of 7 materials | [modules/thermal/REPORT.md](modules/thermal/REPORT.md) |
| Stability screening & CSP | Re-scored the stability predictions of 73 models, read as "which structures to pick for a given validation budget"; audited one CSP benchmark paper | At a 1% budget, 48 models pick at least 95% DFT-stable structures (random: 15.5%); past the candidates a model is confident about, models differ a lot; on the CSP benchmark, generative models do not beat a template method; our pre-registered, size-matched random-removal control (3 training seeds per arm) supports prototype dependence: consensus 8, 8, 8 with random removal vs 3, 4, 4 with the perovskite frameworks removed | [modules/csp/REPORT.md](modules/csp/REPORT.md) |

Both re-scoring modules match the official leaderboard value by value (κ_SRME: 62 models; stability: 146 metric sets), with tests that compare against the official logic per material and per structure.

**Commercial evidence gates.** Each of two directions had one demand check with exit conditions set in advance: four questions only, primary sources only, at most 30 searches.
- [Chip cooling](modules/thermal/COMMERCIAL_EVIDENCE_GATE.md): the problem and its scale have primary support and the acceptance metric is known; but buyer-side sources all point to cooling architecture, with no primary evidence that a new material is needed, so the direction moved to watch.
- [Solid-state electrolytes](modules/battery/COMMERCIAL_EVIDENCE_GATE.md): the rules were committed to git before any search (commit `80f062e`). Buyer-side cell-level acceptance metrics were found; the material limit buyers name is interface durability, not conductivity; there is no buyer-side conductivity threshold.

**Decisions.** The decisions for 11 investments are in [data/board/decisions.csv](data/board/decisions.csv) and can be browsed by direction on the board. Each has a continue condition; six also have a stop condition. In short: near term, approve only cheap investments that can be checked quickly; larger-scale crystal screening is a candidate investment (listed, not yet approved), chip cooling is on watch, and a battery partnership is limited to joint exploration.

![Stability screening results](results/csp_screening_20261121T192919Z/screening_summary.png)

**CSP random-removal control.** With the perovskite frameworks removed, the three training seeds recover 3, 4 and 4 targets; with the same number of structures removed at random, every seed recovers 8. Under the pre-registered rules the outcome is template_specific. Design and scope: [modules/csp/RANDOM_REMOVAL_CONTROL.md](modules/csp/RANDOM_REMOVAL_CONTROL.md); results: [results/csp_r_eval_20261124T0335Z/report.md](results/csp_r_eval_20261124T0335Z/report.md).

![CSP random-removal control: per-target results](results/csp_r_eval_20261124T0335Z/per_target_consensus.png)

**Stability test far from training data (pre-registered, two stages).** On candidates whose framework is absent from MP but whose chemistry is familiar, MP-only models pick stable structures about as well as on familiar candidates: Stage 1 (WBM) ratio 0.91 (after a post-hoc fix), Stage 2 (Alexandria, four models) 0.97, with both 95% lower bounds just above the 0.8 threshold. When chemistry and framework are both unfamiliar, performance starts to drop (partial). By the pre-registered rule, D10 moves from "defer" to "candidate investment". Design: [modules/csp/FAR_FROM_TRAINING_TEST.md](modules/csp/FAR_FROM_TRAINING_TEST.md) and [modules/csp/FAR_FROM_TRAINING_STAGE2.md](modules/csp/FAR_FROM_TRAINING_STAGE2.md); results: [Stage 1](results/csp_far_stage1_20261124T0908Z/report.md) and [Stage 2](results/csp_far_stage2_20261125T1725Z/report.md).

**Pilot starting from initial structures (pre-registered, partial).** Stage 2 started from DFT-relaxed structures; this pilot starts from initial structures rebuilt from a prototype library and relaxes them with MatRIS-10M-MP, on 557 entries where chemistry and framework are both unfamiliar. Somers' D for separating stable structures is 0.62 (95% interval 0.51–0.72), against 0.76 from DFT structures and 0.08 for the template-like baseline Wrenformer. The cost of the starting point is p = 0.81, but its lower bound of 0.70 is below the pre-registered 0.8, so the outcome is partial and D10 stays a candidate investment. One model only; two script errors fixed during scoring change no decision number. Design and results: [modules/csp/INITIAL_STRUCTURE_PILOT.md](modules/csp/INITIAL_STRUCTURE_PILOT.md), Section 14.

## Evidence rules

Every module follows the same rules:
- **Pre-registration.** The design is written to the run's `config.json` before any prediction or result is read; analyses added afterwards are labelled post-hoc.
- **Baselines beyond random.** They include a domain rule of thumb or older models.
- **Independent review.** After each module ran, an independent agent reviewed the code and the conclusions; the fixes are recorded at the end of each report, and superseded runs are kept with a `superseded_` prefix.
- **Provenance.** Each run records input-file hashes, code hashes, package versions, seeds and the git commit.
- **Stated reproduction level.** "Re-score", "re-infer" and "retrain" are kept apart. The three modules only re-score and do not recompute phonons. Only the CSP random-removal control retrains EquiCSP (7 full runs on RunPod A5000s, plus two 1,000-step test runs, on an A40 and an A5000), then samples and relaxes candidates with ORB-v3 on a Mac.

## Portfolio board

A read-only Streamlit app with a Chinese/English toggle: overview (three independent evidence dimensions per direction, no total score), direction detail (six gates, with the source and verification status of every evidence row), decisions, and module results.

![Portfolio board: overview page](board/overview.png)

The overview page (English). Regenerate the image with `board/screenshot.py` while the board is running.

```bash
.venv/bin/streamlit run board/app.py
```

## Agent skills (v0.4)

The repository also ships four skills that an AI coding agent can call. Each is one `SKILL.md` plus one script that declares its own dependencies and writes a JSON result. The layout ([`plugin.json`](plugin.json), [`skills/`](skills/)) follows [`google-deepmind/science-skills`](https://github.com/google-deepmind/science-skills).

| Skill | What it does |
|---|---|
| [`cif-structure-validator`](skills/cif-structure-validator/SKILL.md) | Checks a crystal structure for atoms that sit too close, an implausible cell volume and charge balance |
| [`phase-stability-hull`](skills/phase-stability-hull/SKILL.md) | Computes energy above the convex hull against a table of competing phases |
| [`xrd-pattern-check`](skills/xrd-pattern-check/SKILL.md) | Simulates a powder XRD pattern and compares it with a reference structure or peak list |
| [`rd-campaign-decision-gate`](skills/rd-campaign-decision-gate/SKILL.md) | Turns those three results, or a committed module run, into advance, hold or stop |

```bash
uv run skills/cif-structure-validator/scripts/validate_structure.py --input structure.cif --output result.json
```

**What has been tested.** 40 contract checks, and a trial on 880 real crystal-structure-prediction candidates from this repository, labelled by the scoring rule the CSP module already used. The first trial found six defects in the skills. v0.4.1 addresses them; on the same structures the XRD check now agrees with the label on 135 of 137 relaxed matching candidates (113 before). That second run used the structures the fixes were developed on. On 2,200 held-out structures (five other trained models, the same 11 compounds), with the skills frozen beforehand, the fixed defects did not recur and the XRD check agreed with the label on 350 of 365 relaxed matching candidates and 723 of 735 non-matching ones. Reports: [first trial](results/skills_csp_trial_20261210T0111Z/report.md), [after the fixes](results/skills_csp_trial_20261210T0217Z/report.md), [held out](results/skills_csp_trial_20261210T0712Z/report.md).

**Known limits.** A PASS from the validator means physically plausible, not correct. The XRD check is only usable after relaxation. The hull skill's bundled table covers 12 chemical systems and its energies have no stated source; it covered none of the trial's 11 compounds, so the hull values are untested and the full chain approved no candidate from that run.

The skills were written in a Google Antigravity session. [`docs/ANTIGRAVITY_FIELD_REPORT.md`](docs/ANTIGRAVITY_FIELD_REPORT.md) records the migration from Claude Code and the friction met on the way.

## Reproduction

Requires Python 3.12. Raw data is not in the repository; scripts download it at pinned versions with md5 checks (about 0.9 GB).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Solid-state electrolytes
.venv/bin/python -I src/battery/fetch_obelix.py
.venv/bin/python src/battery/run_experiment.py
.venv/bin/python src/battery/analyze.py results/<run_id>

# Chip cooling
.venv/bin/python -I src/thermal/fetch_kappa.py
.venv/bin/python src/thermal/run_rescore.py
.venv/bin/python src/thermal/analyze_thermal.py results/<run_id>

# Stability screening
.venv/bin/python -I src/csp/fetch_discovery.py
.venv/bin/python src/csp/run_screening.py
.venv/bin/python src/csp/analyze_boundaries.py results/<run_id>

# CSP random-removal control: download and build the splits (training is paid GPU compute; see modules/csp/RANDOM_REMOVAL_CONTROL.md and src/csp/pod/)
.venv/bin/python -I src/csp/fetch_csp_ablation.py
.venv/bin/python -I src/csp/random_removal_control.py
# after training: sample, relax and score, then apply the pre-registered rules
REFS=data/raw/csp_ablation/T180_refs bash src/csp/g0/run_eval.sh results/<run_id> R1_s42 R2_s43 R3_s44
.venv/bin/python -I src/csp/r_decision.py results/<run_id> results/<run_id>
.venv/bin/python -I src/csp/plot_r_control.py results/<run_id>

# Checks against the official implementation
.venv/bin/python tests/check_thermal_official_port.py data/raw/kappa/<commit> results/<thermal_run_id>
.venv/bin/python tests/check_csp_official_port.py

# Agent skills: contract checks (the last check needs uv), then the trial on real CSP output (needs data/raw/csp_ablation)
.venv/bin/python tests/check_antigravity_skills.py
.venv/bin/python evals/run_skills_csp_trial.py   # add --run-dir results/<csp_run> for another CSP run
```

Each module report ends with its full command list, including plotting.

## Repository layout

```
board/          portfolio board (Streamlit, read-only)
data/board/     board data: directions, evidence (with source and verification status), decisions, gates
data/battery/   primary sources for the battery gate
data/thermal/   measured values and literature sources for chip cooling
modules/        reports for the three modules and the two commercial evidence gates (Chinese first, English below)
src/            download, run, analysis and plotting scripts per module
results/        per-run configuration, provenance, raw outputs and figures
tests/          per-material and per-structure checks against the official scoring logic; contract checks for the skills
skills/         four agent skills (SKILL.md + script each); plugin.json at the root describes them
evals/          the trial of the skills on real CSP output
docs/           field report on the migration from Claude Code to Antigravity
GEMINI.md       workspace rules for Antigravity (CLAUDE.md holds the rules for Claude Code)
memo/           decision memos (Markdown snapshots exported from Claude Docs) and their index
PRODUCT_PLAN.md the original build plan (20 November 2026), kept as a record
```

## Data sources and licences

| Source | Use | Licence |
|---|---|---|
| [OBELiX](https://github.com/NRC-Mila/OBELiX) (commit `4eaac88`) | Measured ionic conductivity | CC BY 4.0 |
| [Matbench Discovery](https://github.com/janosh/matbench-discovery) (commit `6d587c1`) | WBM test set, published model predictions, κ_SRME reference values | Code MIT; data: see upstream repository |
| Materials Project (downloaded via Matbench Discovery) | Structure-type labels, IDs of the 2023 snapshot | See upstream notes |
| [The CSP benchmark paper's release](https://github.com/usccolumbia/benchmark_deep_csp) (commit `631c765`) | Ablation removal lists, per-target results, reference structures of the 11 targets | MIT |
| MP-20 splits from [DiffCSP](https://github.com/jiaor17/DiffCSP) (commit `7121d15`) | Train, validation and test splits | Repository MIT; MP-20 derives from Materials Project |
| [EquiCSP](https://github.com/EmperorJia/EquiCSP) | Training and sampling code (run on the pods and the Mac, not in this repository) | MIT |
| [ORB-v3](https://github.com/orbital-materials/orb-models) (orb-models 0.5.5) | Relaxation and energy ranking of candidates | Apache-2.0 |
| Literature and companies' public material | Measured values, demand-side evidence | Only facts and source links are recorded, in `data/*/literature_sources.csv`; quotes in the gate files are under 25 words |

This repository does not redistribute any raw data.

The code (`src/`, `board/`, `tests/`) is MIT licensed; see [LICENSE](LICENSE). The reports, memos, gate files and the evidence tables compiled for this project are not covered by the MIT licence; third-party data keeps its upstream licence.

## Limits

- In both re-scoring modules the truth is DFT, not synthesis or measurement.
- The battery backtest's "experiment count" is reading a published number, not an experiment cost; there is no real cost data for any investment.
- Many market-layer numbers come from an unpublished article series and are not yet verified; the board shows them in grey.
- The three lenses (scientific validation, commercial strategy, S&O) organise the questions; they do not represent anyone's views.
- The agent skills were tried on CSP output for 11 compounds from one family of generative models; the held-out structures share those compounds, so nothing is shown for other chemistries. The hull skill's reference energies have no stated source.
