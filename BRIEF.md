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

## NEXT

1. Pull the implementation on Windows and run the offline tests.
2. Run one default 36-call batch with local qwen3.5:4b.
3. Audit and share its report.json, preserve failures, then document observed
   grounding/evidence-support outcomes for the Final report.

## NEVER REDO

- Do not replace or relabel the historical outputs with the new task's scores.
- Do not claim an Ollama grounding result before its report is produced/inspected.
- Do not rerun a full batch merely to improve the observed score.
- Do not call this finite supporting-span check general semantic entailment,
  real-build validation, or general prompt injection protection.
