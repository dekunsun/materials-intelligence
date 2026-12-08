# Developer experience field log

Purpose: capture the actual experience of moving an existing scientific R&D workflow between agent platforms. This is a single-developer field study, not a representative user survey or a model leaderboard.

Record both friction and improvements as they occur. Continue ordinary project work. Never create unrelated work only to collect problems.

## Capture

At session start, record the real task, repository/commit, platform surface (App/CLI/IDE), runtime (local/remote), version, model label, OS, relevant permissions and enabled tools. Do not record secrets. Distinguish tool availability from actual invocation.

For each unexpected behavior or success, append one JSON object per line to friction-log.jsonl after redacting it. Keep raw screenshots/traces and private account information outside this public repository. Use a stable local evidence reference or a sanitized reproducible artifact; do not commit sensitive screenshots. Update by appending a correction referencing the original ID, rather than silently overwriting.

Record:
- id, observed_at (ISO 8601 with time zone), project, task, stage;
- environment (surface, version, runtime, displayed model, commit, relevant tools);
- expected behavior, actual behavior, evidence_refs, reproduction steps, attempts and reproducible (yes/no/unknown);
- impact (blocked/degraded/minor/none), active_minutes_lost (null if unmeasured), retries, workaround, switched_tool, switch_reason;
- kind (friction/success), suspected_layer, attribution_confidence, status, next_verification.

Stages: discovery, migration, setup, first-run, daily-use, long-run, skill, plugin, distribution, retention.
Suspected layers: documentation, migration, model, harness, infrastructure, permissions, entitlement, ecosystem, own-code, unknown. Separate observed facts from attribution. A platform restriction that is documented and working as designed is not necessarily a bug.

A switch back to the previous tool is a valuable observation, not a failure label: record the reason, whether the task was completed, and what changed.

## Baseline and reporting

See baseline.md for the repository-side starting point; add measured local details at the first real session. Do not populate historical times or model performance by inference. A missing measurement is null.

Summarize high-impact, reproducible findings, affected workflows, mitigations, and improvements. Distinguish frequency in this one user's sessions from population prevalence. Estimate impact only from observed data; do not estimate internal engineering effort as fact.

friction-log.jsonl starts empty deliberately. No observed issue or successful migration is claimed by this scaffold.
