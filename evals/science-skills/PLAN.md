# Commercial Evidence Gate: proposed evaluation

Status: draft for review, not a frozen pre-registration, not an executed study.

## Question

Does a reusable domain protocol improve the quality and boundedness of evidence-grounded materials R&D reviews when used by an agent? Are any gains transferable between agent environments? Do not assume an improvement.

## Phases

1. Smoke/replay: use known historical cases or labeled fixtures only to test output contract, tool invocation, budget ledger and read-only behavior. Their outcomes are already known; do not count them as held-out results. Do not reopen completed commercial gates.
2. Development: if a real new review is warranted, draft a protocol for that scope. Tune the workflow only on development cases.
3. Independent evaluation: assemble new or frozen historical evidence packs with task-specific criteria, dates, candidate decisions, and independently reviewed evidence references. Keep gold judgments and prior outcomes inaccessible to the evaluated agent. Use a separate evaluation workspace without answer-bearing repository files or native skill discovery in control arms.

## Comparisons

Within each environment and available model, compare base agent (no skill) against the same agent with the portable skill. Give both the same question-specific pass criteria, allowed sources, decision mapping, inputs, tool permissions and budget; the skill adds reusable execution and verification guidance, not privileged answers. Keep model, product settings and task order controlled as far as supported. Record any differences and versions. Do not attribute cross-platform differences to the base model alone.

Use a small pilot to check feasibility; decide sample size, repeats, paired analysis, minimum meaningful improvement, missing-run handling and stopping rule before any scored calls. If the platform cannot expose a necessary control or operation ledger, report that rather than asserting a controlled comparison. Do not reuse a test set for tuning.

## Candidate metrics (freeze definitions before testing)

- Claim-level citation support: supported factual claims / all factual claims requiring support; count missing citations as unsupported.
- Source compliance: accepted evidence rows meeting the protocol's primary-source criteria / all accepted rows.
- Question-level outcome agreement: exact agreement with reviewed task rubric; report mixed/unknown/partial cases explicitly.
- Decision-rule adherence: proposed action follows the fixed mapping.
- Budget and stop-rule compliance: report all over-budget or unobservable cases.
- Unsupported material/buyer inference, unverified numerical claims and inappropriate decision upgrades: report counts and examples.
- Task completion, active intervention, wall time and cost/usage only when observable; failed or blocked runs remain in the denominator according to the frozen rule.

An independent human reviewer should verify source support and adjudicate ambiguous decisions using the protocol. Report raw paired counts and uncertainty; a small pilot is descriptive. Do not declare a null result as equivalence or a single-user friction observation as a general platform finding.

The evaluation produces proposals and findings in new directories; it never writes to historical results or the live decision board. Freeze the protocol and task hashes before a real scored study.
