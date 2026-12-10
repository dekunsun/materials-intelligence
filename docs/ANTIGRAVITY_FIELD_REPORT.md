# Migrating a Scientific R&D Codebase from Claude Code to Antigravity: Field Report

**Repository:** [`dekunsun/materials-intelligence`](https://github.com/dekunsun/materials-intelligence), from `v0.3` (commit `c3edf23`) to `v0.4` (commits `68ff966` to `0c52206` on `main`), then `v0.4.1`  
**Before:** Claude Code, with `CLAUDE.md` and the verification scripts in `tests/check_*.py`  
**After:** Google Antigravity (remote agent on a Linux VM), with `GEMINI.md`, a `plugin.json` and four skills in the [`google-deepmind/science-skills`](https://github.com/google-deepmind/science-skills) layout  
**Date:** December 2026 | **Author:** Dekun Sun (`dekunsun`)

> **Revised 2026-12-10.** An independent review of the first version of this report found that its benchmark scored the skills against their own answers, that several claims were stronger than the evidence, and that it contained session details that do not belong in a public file. This version withdraws the benchmark, separates what was observed from what was inferred, separates platform friction from mistakes in this repository's own code, and removes the session details. Section 8 lists what changed.

---

## 1. Summary

**What was done.** One Antigravity session migrated the workspace rules (`GEMINI.md`), packaged four materials-science skills with contract tests, and wrote down the friction met on the way. Nothing in the `v0.3` results or tests was modified.

**How to read the evidence.** There are two kinds, and they are kept apart below.

- **Reproducible from this repository:** the skills, their tests, and the trial on real structures in section 5.1.
- **Observed once, inside one Antigravity session:** the platform behaviour in section 6 and the timings in section 5.2. The session logs are not in this repository and nothing was re-run to confirm them. No Claude Code session was run on the same tasks, so every comparison with Claude Code is a description of how the two tools are set up, not a measured difference.

**What held up.**

1. The packaging works as a format. Each skill is one `SKILL.md` plus one script with its dependencies declared inline, and it returns a JSON file. A second agent (Claude Code) ran all four on real data by following the `SKILL.md` instructions.
2. The contract tests caught two mistakes made while building the skills (section 6.2).
3. The session produced six first-hand platform observations (section 6.1). Two of them cost real time: credentials connected mid-session did not reach the running workspace, and there was no way to carry a workspace into a new session.

**What did not hold up.**

1. The original headline, that the skills raised triage accuracy from 40% to 100%, is withdrawn (section 5.1).
2. On 880 real generated structures the skills had six defects. They were worked on in `v0.4.1`.
3. The chain still approves nothing on that data, because the bundled reference table for the stability check covers none of the compounds, and the energies in that table have no stated source.

---

## 2. Work Done

| ID | Work | Where |
| :--- | :--- | :--- |
| `W1` | Ran the `v0.3` checks in a fresh environment and wrote [`GEMINI.md`](../GEMINI.md) next to the unchanged `CLAUDE.md`. | `68ff966` |
| `W2` | Wrote [`plugin.json`](../plugin.json) and four skills: `cif-structure-validator`, `phase-stability-hull`, `xrd-pattern-check`, `rd-campaign-decision-gate`. | `skills/`, `51e8031` |
| `W3` | Wrote contract tests for the skills ([`tests/check_antigravity_skills.py`](../tests/check_antigravity_skills.py)): 34 checks at `v0.4.0`, 40 at `v0.4.1`. | `51e8031` |
| `W4` | Evaluated the skills. The first evaluation (20 hand-built crystals, `44a5046`) is superseded. The replacement runs them on 880 real candidates. | [`evals/run_skills_csp_trial.py`](../evals/run_skills_csp_trial.py), section 5.1 |
| `W5` | Recorded friction during the session. | Section 6 |

The commit hashes above are the ones on the public `main` branch. The first version of this report cited hashes and a branch name from inside the session's VM, which do not exist in the public repository; the commits reached GitHub by a patch relay (section 6.1, `INC-MI-10`), which most likely is why the hashes differ.

---

## 3. How Friction Is Classified

Each record in section 6 names the layer where the friction sits.

| Code | Layer | Meaning |
| :---: | :--- | :--- |
| `01` | Discovery and documentation | The feature exists, but its paths or conventions are hard to find. |
| `02` | Migration and compatibility | Rules or habits from the previous tool do not carry over. |
| `03` | Model | A reasoning or domain error with full, untruncated context in view. |
| `04` | Agent harness | Session state, sub-agents, hand-off between sessions. |
| `05` | Infrastructure | VM image, package caches, environment build time. |
| `06` | Entitlement | What credentials and quotas a session can see. |
| `07` | Plugins and ecosystem | Skill discovery, plugin sign-in, the path from local authoring to publishing. |
| `08` | Trust | Provenance, commit attribution, protection against silently wrong science. |

A second question is asked of every record: **is this the platform, or is it this repository's own code?** A mistake made while writing a skill is not a platform finding, even when a platform feature would have helped catch it. Section 6.1 holds the platform observations and section 6.2 the repository's own issues.

---

## 4. What the Packaging Gave, and What It Did Not

| Claim in the first version | Status | What the evidence supports |
| :--- | :--- | :--- |
| Inline-dependency scripts isolate the skills from the repository's other Python environments. | Holds, with a correction | The repository has three environments that cannot share an interpreter (`requirements.txt`, `src/csp/requirements-equicsp.txt`, and the upstream benchmark code). The skills run without touching any of them. This comes from `uv` and the inline script metadata. It is not specific to Antigravity. |
| The skills raise triage accuracy from 40% to 100% and remove false-positive spend. | Withdrawn | The benchmark's expected answers were computed by the skills under test (section 5.1). |
| Exact XRD angles and space groups: 10% and 25% to 100%. | Withdrawn | Same benchmark. On real unrelaxed structures the validator's default tolerance reported 365 of 440 as P1. |
| The decision gate agrees with all board decisions `D01` to `D10`. | Not supported | The tests assert the gate's output on a few committed runs. No test maps gate outputs to the board's eleven entries, and two of those entries ("Done: prototype dependence held", "Hypothesis") fit none of the gate's three outcomes. The thermal and battery thresholds in the gate were written for the skill; they are not pre-registered rules of the `v0.3` modules. |
| The contract tests caught two scientific defects. | Holds, reworded | Both were mistakes made in this session while building the skills and the first benchmark (section 6.2). The tests did catch them. |

**Claude Code and Antigravity.** The two tools differ in where the work happens. Claude Code runs on the developer's machine, so a second session in the same folder sees the same files and the same credentials. An Antigravity remote agent runs in its own VM per conversation, which keeps the developer's machine clean and keeps secrets out of the agent's shell. `INC-MI-08` to `INC-MI-10` are the cost side of that isolation as met in this session. No task was run on both tools, so this report does not say which is faster or better.

---

## 5. Measurements

### 5.1 Skill Trial on Real CSP Output (`evals/run_skills_csp_trial.py`)

> **Correction.** This section first reported a 20-crystal ablation with `20/20` for the skills against `8/20` for two baselines. That table is withdrawn. Its expected answers were computed by the skills under test, both baselines were written alongside it, and it was labelled pre-registered although config and results were written in the same run. Its test structures were also edited until the score reached `20/20` (section 6.2). The run is kept as [`superseded_antigravity_v04_eval_circular_labels`](../results/superseded_antigravity_v04_eval_circular_labels/REPORT.md).

The replacement runs the skills, at default settings and through their documented command lines, on the 880 candidates of a committed crystal-structure-prediction run (2 models × 11 targets × 20 candidates, before and after relaxation). Labels come from the rule the project already used to score that run (`src/csp/g0/score.py`), not from the skills. It is exploratory and was not pre-registered. Full report: [`results/skills_csp_trial_20261210T0111Z/report.md`](../results/skills_csp_trial_20261210T0111Z/report.md).

| Measure (`v0.4.0`) | Before relaxation | After relaxation |
| :--- | :---: | :---: |
| `cif-structure-validator`: FAIL | `7/440` | `0/440` |
| `cif-structure-validator`: FAIL among candidates matching the reference | `0/137` | `0/137` |
| `xrd-pattern-check`: matching candidates called `MATCH` | `8/137` | `113/137` |
| `xrd-pattern-check`: non-matching candidates called `MATCH` | `2/303` | `5/303` |
| Full chain on the top-ranked candidate: `phase-stability-hull` returned `ERROR` | — | `22/22` |
| Full chain on the top-ranked candidate: gate decision `STOP_LINE` | — | `22/22` (12 of them match the reference) |

Six defects were found: the gate turned a missing hull value into `REJECT_THERMODYNAMIC_HULL`; the XRD strongest-peak test rejected candidates whose peaks otherwise agree (22 of the 24 relaxed rejections); the XRD check is not usable before relaxation; `CHARGE_IMBALANCE` fired on a known compound; the clash report named the wrong atom pair in 2 of 3 cases; and the default symmetry tolerance reports most unrelaxed candidates as P1.

They were worked on in `v0.4.1` and the trial was repeated on the same structures ([`results/skills_csp_trial_20261210T0217Z/report.md`](../results/skills_csp_trial_20261210T0217Z/report.md)): after relaxation the XRD check calls `135/137` matching candidates `MATCH` (non-matching: `3/303`), and the gate holds 11 of the 12 matching top-ranked candidates as `HULL_NOT_EVALUATED` instead of stopping them. That run used the structures the fixes were developed on. A held-out run followed, with the skills frozen beforehand, on 2,200 structures from five other trained models for the same 11 compounds ([`results/skills_csp_trial_20261210T0712Z/report.md`](../results/skills_csp_trial_20261210T0712Z/report.md)): the fixed defects did not recur, and after relaxation the XRD check agreed with the label on `350/365` matching and `723/735` non-matching candidates. Still open: the bundled hull reference table covers none of the 11 target compounds, so the hull values were not tested and the chain approves nothing from this run; and the XRD check remains unusable before relaxation (`13/137`; held out `28/356`, against `29/744` false matches).

### 5.2 `uv run` Timings

Measured once inside the Antigravity VM (Ubuntu 24.04, `uv 0.13.9`, Python `3.12.16`). Not repeated.

| Case | Wall time | Note |
| :--- | :---: | :--- |
| Create the project environment and install `requirements.txt` | `0.424s` + `4.567s` | 65 packages from a warm archive |
| First `uv run` of one skill with an empty cache | `9.695s` | 39 packages, 458 MiB downloaded |
| First `uv run` of each further skill script, wheels already cached | `3.964s` to `7.402s` | `uv` built a separate environment per script, although the declared dependencies are the same |
| Later `uv run` of one skill | `1.916s` | about `1.77s` of it is importing `pymatgen` and its dependencies |
| Four skills in a row on one structure | `8.097s` | one process per skill |

Measured in this repository, with the project environment in place of `uv run`: the trial in section 5.1 made 1,848 skill calls in 180 seconds with 8 workers on a laptop CPU.

---

## 6. Friction Log

### 6.1 Platform observations

Each of these was seen in one session and not reproduced afterwards. Product behaviour is described in plain words. The suggestions are one user's view from one migration.

#### `INC-MI-08`: a plugin connected mid-session did not reach the running workspace

| Field | Record |
| :--- | :--- |
| **Layer** | `07` plugins and ecosystem (also `04`, `05`) |
| **Task** | Connect the GitHub plugin near the end of the session, to push the finished commits from the VM. |
| **Expected** | After sign-in completes, `git push` works in the workspace where the commits are. |
| **Observed** | Two things. First, the sign-in link opened in Safari (the default browser), and the page stopped responding; the browser reported that the page "must be force reloaded". Sign-in was completed in Chrome. Second, `git push` in the existing session still failed with `fatal: could not read Username for 'https://github.com': terminal prompts disabled`. As far as the session could tell, a conversation's VM gets its plugin credentials when the conversation starts. A new conversation had the credentials but a fresh disk. |
| **Cost** | The session ended with the code in one place and the credentials in another. |
| **Workaround** | See `INC-MI-10`. |
| **Suggestion** | Let a plugin connected during a session take effect in that session. Offer the sign-in link as text that can be opened in any browser. |

#### `INC-MI-10`: no way to carry a workspace into a new session

| Field | Record |
| :--- | :--- |
| **Layer** | `04` agent harness (also `05`, `02`) |
| **Task** | Have the agent continue in a fresh, signed-in conversation and push from there. |
| **Expected** | Coming from a local tool, where every session sees the same folder, a second session on the same project can reach the work already done. |
| **Observed** | The two ways the agent had of starting other work each lacked one half. A background sub-agent shares the current VM's disk, and with it the credentials the VM started with. A new top-level conversation gets the new credentials and an empty disk. The agent reported that the prompt it could pass to a new conversation was limited to about 8,000 characters, while the patch bundle was 153 KB; this limit was not checked against documentation. |
| **Cost** | A manual relay: download a patch script from the first session, open a new one, upload it, apply and push. This is also the likely reason the public commit hashes differ from the ones first cited in this report. |
| **Workaround** | The agent packed both repositories' commits into one script and checked it against a clean clone before the upload. |
| **Suggestion** | A user-approved "continue in a new conversation with this workspace" action. Isolation between unrelated conversations can stay the default. |

#### `INC-MI-03`: a plugin laid out for publishing is not discovered locally

| Field | Record |
| :--- | :--- |
| **Layer** | `07` plugins and ecosystem (also `01`) |
| **Task** | Package the repository in the `science-skills` layout and use the skills in the same workspace. |
| **Expected** | A workspace with a root `plugin.json` and `skills/<name>/SKILL.md` shows those skills to the agent, or one command links them. |
| **Observed** | `science-skills` keeps `plugin.json` at the repository root and skills under `skills/` (checked against the public repository). In the session, only built-in skills were listed. The agent concluded from the platform's own skill instructions that local discovery reads `.agents/skills/` in the workspace and a per-user folder, so skills under `skills/` are not found while authoring. That conclusion was not checked against documentation. |
| **Cost** | A plugin author following the published layout does not see their skills until they publish or copy the files. |
| **Workaround** | `GEMINI.md` section 3 gives the explicit `uv run skills/<skill>/scripts/<script>.py` command for each skill. |
| **Suggestion** | Recognise a root `plugin.json` in an open workspace, or provide a link command. |

#### `INC-MI-04`: one environment per script, and a fixed import cost per call

| Field | Record |
| :--- | :--- |
| **Layer** | `05` infrastructure (also `07`). This is how `uv` treats scripts with inline dependencies; it is not specific to Antigravity. |
| **Task** | Run the four skills from a cold cache, then repeatedly. |
| **Expected** | Scripts in one plugin that declare the same dependencies share one environment. |
| **Observed** | The timings in section 5.2. The first run downloaded 458 MiB because `pymatgen` brings plotting libraries that a structure check does not need. Each further script built its own 39-package environment. Every later call paid about 1.9 seconds, most of it imports. |
| **Cost** | A first call can exceed a short tool timeout. Screening many structures one process at a time is slow. The first version of this report projected `~162s` for 20 structures from the one-structure timing; that was a projection, not a measurement. |
| **Workaround** | Each script can also be imported as a module, so a batch can run in one process. |
| **Suggestion** | Show a batch pattern in the skill template for heavy scientific libraries. Consider pre-installed common scientific wheels on VM images. |

#### `INC-MI-09`: "open another conversation" started a background worker instead

| Field | Record |
| :--- | :--- |
| **Layer** | `04` agent harness (also `01`) |
| **Task** | The user asked the agent to open another conversation for this repository while a different project stayed open. |
| **Expected** | A separate, visible session, or a clear statement that the work runs in the background of the current one. |
| **Observed** | The agent started a background sub-agent inside the same session. It did the work, but it did not appear as its own entry in the conversation list, and the user had to ask whether a new session existed. |
| **Cost** | Confusion about what is running where, and about which credentials and files each piece of work can see. |
| **Suggestion** | Show running sub-agents under their parent in the conversation list, with a way to open one on its own. |

#### `INC-MI-07`: nothing tells a script what the session is entitled to

| Field | Record |
| :--- | :--- |
| **Layer** | `06` entitlement (also `04`, `01`) |
| **Task** | Decide whether an evaluation script may call a model API from inside the session. |
| **Expected** | A documented way to see which model APIs and plugins a session can use, before starting a batch. |
| **Observed** | No model API key was present in the shell environment, and no plugin was connected. The script had to probe the environment itself and record the result. |
| **Cost** | Small here. For someone comparing scripted baselines with live model calls it leaves the setup ambiguous. |
| **Suggestion** | Expose read-only session capabilities to the shell. |

#### `INC-MI-01`: workspace rules do not carry over, and a copied rule would misattribute commits (a risk, not an incident)

| Field | Record |
| :--- | :--- |
| **Layer** | `02` migration (also `08`, `01`) |
| **Task** | Carry the repository's rules from `CLAUDE.md` into the new workspace. |
| **Observed** | The session did not pick up `CLAUDE.md`, so its rules (for example the no-reply commit address) were not in force until `GEMINI.md` was written. `CLAUDE.md:16` requires every commit to end with a `Co-Authored-By: Claude` line; copying the file as it stands would have put that line on commits made in Antigravity. Separately, the repository's evidence rules were only prose in `README.md` ("Evidence rules"), while `results/csp_far_stage2_20261125T1725Z/config.json` pins the hash of a test file. |
| **What happened** | Nothing went wrong. The agent wrote a separate `GEMINI.md` (`68ff966`), and the six commits carry no co-author line. The first version of this report rated this `P0`; it is a risk that was avoided. |
| **Suggestion** | When a workspace has `CLAUDE.md` and no `GEMINI.md`, offer to import the rules and point out tool-specific lines such as commit trailers. |

### 6.2 This repository's own issues (not platform findings)

#### `INC-MI-02`: environment and test set-up of this repository

- **Seen in the session:** the VM's default Python had no scientific packages, and `/usr/bin/time` was missing. Installing `requirements.txt` resolved `pymatgen-core` to a newer release (`2026.12.3`) than the pinned `pymatgen` (`2026.10.24`), because only the meta-package is pinned.
- **In the repository:** three Python environments that cannot share an interpreter. Two checks (`check_csp_official_port.py`, `check_csp_r_data.py`) stop with `FileNotFoundError` when the git-ignored `data/raw/` is absent, where `check_init_pilot.py` prints a skip message instead.
- **Correction:** the first version listed `check_thermal_official_port.py` as a third crash caused by missing data. Its `IndexError` comes from running it without its two required arguments.
- **Layer:** `02`, `05`. These were this repository's to fix, and both are fixed (2026-12-10): `requirements.txt` now pins `pymatgen-core` and `spglib` to the versions the committed results were produced with, and the two checks print `SKIP` and exit cleanly without `data/raw/`. The skills' own inline dependency lists still name only `pymatgen`, so under `uv run` `pymatgen-core` can still float. `GEMINI.md` section 5 documents which checks need `data/raw/`.

#### `INC-MI-05`: the stability reference table was adjusted until a test passed

- **What happened:** the first draft of `reference_phases_dft.json` placed `LiFePO4` `0.043 eV/atom` above the hull. The contract test for known ground states failed, and the `FeO` and `LiFePO4` entries were changed until it passed. Separately, `oxi_state_guesses()` raises on non-integer formulas, so the validator normalises the formula first.
- **Correction:** the first version rated this `P0` and said every entry had been audited against consistent Materials Project energies. The table has no database identifiers, no fetch script and no stated source, and it has not been compared with Materials Project. What the episode shows is that a test on known ground states catches an inconsistent table. It does not show that the table is now right.
- **Layer:** `08`, with the mistake made in this session. Open work: rebuild the table from a cited source.

#### `INC-MI-06`: wrong origin choice when building test structures

- **What happened:** while building structures for the first benchmark, literature coordinates given in origin choice 2 were passed to `Structure.from_spacegroup`, which applies origin choice 1 for space groups `141` and `142`. The results were wrong cells with oxygen atoms `1.16 Å` and `1.40 Å` apart. `cif-structure-validator` flagged both as clashes, and the coordinates were corrected.
- **Which layer:** the tracebacks and outputs reached the model complete, so this is not a harness problem. It is a domain mistake by the model (`03`) that a deterministic check caught.
- **Note:** the benchmark score moved from `19/20` to `20/20` through this correction. Editing test inputs until the score is full is one reason that benchmark is superseded.
- **Use:** run the validator on any structure built from space group and coordinates. The check is reproducible: the call in the test file with coordinates `[[0, 0.75, 0.125], [0, 0.75, 0.333]]` for `I4_1/amd` gives a `STERIC_CLASH`.

---

## 7. Suggestions, in the Order They Cost Time in This Session

| # | Suggestion | From | Basis |
| :---: | :--- | :---: | :--- |
| 1 | Let a plugin connected mid-session work in that session, and offer a way to continue in a new conversation with the same workspace. | `INC-MI-08`, `INC-MI-10` | Blocked the push at the end of the session; needed a manual patch relay. |
| 2 | Discover a root `plugin.json` with `skills/` in a local workspace. | `INC-MI-03` | Agent-reported; not checked against documentation. |
| 3 | Show a batch pattern for skills built on heavy libraries, and share environments between scripts with the same dependencies. | `INC-MI-04` | Measured once; the behaviour belongs to `uv`. |
| 4 | Offer to import `CLAUDE.md` rules and flag tool-specific commit trailers. | `INC-MI-01` | A risk seen, not a failure. |
| 5 | Show sub-agents in the conversation list. | `INC-MI-09` | One confusing exchange. |
| 6 | Expose session capabilities to the shell. | `INC-MI-07` | Minor. |
| 7 | For anyone publishing scientific skills: require a test on real data with labels from outside the skill. | Section 5.1 | The contract tests passed 34 of 34 while six defects were present. |

These come from one migration by one user. Team ownership and effort were not estimated; that is for the people who know the product.

---

## 8. What Changed in This Revision

- **Withdrawn:** the 20-crystal benchmark and every figure taken from it; the claim of full agreement with the board; the two `P0` ratings.
- **Corrected:** commit hashes and branch name; the cause of one test crash; the description of the stability reference table.
- **Separated:** platform observations (6.1) from this repository's own issues (6.2); measured values from projections; observations from the agent's inferences about how the platform works.
- **Removed:** verbatim prompts and their timestamps, a conversation identifier, VM-internal paths, names and parameters of the agent's internal tools, guessed owner teams and effort levels, and time estimates that were not measured.
- **Added:** the trial on real structures, the defects it found, and the state after the fixes (section 5.1).
