---
name: commercial-evidence-gate
description: Execute a bounded, pre-registered primary-source evidence review for a materials R&D decision. Use when checking buyer demand, scale, acceptance metrics, material bottlenecks, or whether new evidence warrants reconsidering a research investment; do not reopen an already closed gate without an explicitly approved new protocol.
---

# Commercial evidence gate

## Input contract

Read the user-approved task protocol before retrieving evidence. It must specify:

- a decision ID or narrowly scoped research question;
- the four question-specific pass criteria (who has the problem, its scale, acceptance metrics, whether a new material or material partner is needed);
- the allowed primary-source types, scope, date cutoff or frozen evidence pack, and per-item stop rules;
- a maximum count of searches and page opens (30 combined for the original historical gates);
- the exact mapping from question outcomes to a proposed decision, including uncertainty and contradictory evidence.

If a new protocol is absent, draft it for review and stop before collecting evidence. For a smoke test only, use supplied fixtures or a historical replay and label the run as non-independent. The historical thermal and battery gates in modules/thermal/COMMERCIAL_EVIDENCE_GATE.md and modules/battery/COMMERCIAL_EVIDENCE_GATE.md are methodological examples, not instructions to reopen those completed studies. Do not read their results or the decision board during a blinded evaluation.

## Run the gate

1. Record run ID, date, input protocol version, repo commit, platform/model label as displayed, and enabled tools. Preserve the protocol; put changes in a deviation log, not in the original.
2. Search only within scope and the approved budget. Record each search and each page open in an operation ledger; count failed attempts. Stop at the budget, or when the protocol's questions and stop rules are satisfied. If a tool cannot expose its operations or enforce the budget, flag this limitation and do not claim compliance.
3. For every claim, inspect the original source rather than a snippet. Record title, issuing organization, source type, canonical URL, publication date if known, access date, exact supporting excerpt or locator, question ID, and any measurement conditions. Keep supplier statements separate from buyer-side evidence. A supplier naming a buyer is not automatically proof of payment for a specific material.
4. Assess every question against its specific rubric. Keep partial, mixed, contradictory, unavailable and not-found evidence visible. Do not promote academic screening thresholds to buyer acceptance requirements without the required source. Do not conflate a device-level target with a material-level requirement.
5. Apply the protocol's decision mapping; do not invent a new mapping after observing the evidence. An unresolved gate yields a hold or other outcome specified in the protocol, not a universal assertion that no demand exists. Recommend only the decision supported by the approved rules.
6. Write a new evidence pack and decision proposal. Keep human review as a required step before changing data/board/decisions.csv, source tables or memos. Stop rather than fill gaps with guesses.

## Outputs

Write to a new run directory (outside frozen historical results). Include:

- run metadata and protocol reference;
- search/page-open ledger, with used and allowed counts, stop reason and deviations;
- evidence rows with the source fields above and support/contradiction/unknown status;
- four question outcomes with evidence IDs, unresolved gaps and caveats;
- proposed decision, exact rule invoked and what evidence would change it;
- review status: pending human verification.

For a smoke run, mark all outputs as smoke/non-independent. For a controlled evaluation, keep its result files separate from the production decision board and follow the frozen scoring protocol.

Log real platform friction, workarounds and successful steps in the DevEx log; do not confuse task failure with scientific evidence.
