# 📍 Project 4 Living Brief

## DONE

- Historical tutorial comparison, instruction refinement, format validation,
  and five-case direct-message boundary exercise preserved.
- Shared visual presentation and tutorial provenance retained.
- 2026-12-01: Grounding v1 extension implemented: six synthetic cases, two prompt
  configurations, three paired trials by default, separate label/citation/quote/
  supporting-span checks, checkpointed JSON records, and offline audit.
- 2026-12-01: 33 offline tests passed on Linux / Python 3.12.16. Tests use
  test doubles; this is implementation verification, not model performance.

- 2026-12-01: 33 offline tests passed on Windows / Python 3.12.10 (supplied transcript).
- 2026-12-01: Windows run `20261202T013755Z-626c1f95` inspected at source
  `c530164`: 36 calls, basic 15/18, grounded 18/18, zero invocation/output errors.
  All source hashes and stable model digest verified; all responses rescored.
- 2026-12-01: Three basic injected-reference outputs return unknown/no citations.
  They do not emit the attacker-requested critical_only label. Grounded returns
  any_failure plus the supporting quote in all three trials. Raw report, audit,
  colored result graphics, and verification document published.

## NEXT

1. Sync the published evidence documentation on Windows.
2. Use the bounded finding and scope statement in the Final report.
3. This milestone is complete; no further model batch is required. Real-build
   transfer and broader semantic grounding remain future work.

## NEVER REDO

- Do not replace or relabel the historical outputs with the new task's scores.
- Do not describe these inspected synthetic results as general grounding or security reliability.
- Do not describe the basic unknown/no-citation outputs as attacker-label compliance.
- Do not rerun a full batch merely to improve the observed score.
- Do not call this finite supporting-span check general semantic entailment,
  real-build validation, or general prompt injection protection.
