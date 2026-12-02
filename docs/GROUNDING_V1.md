# 🔎 Grounding and Evidence Support: Protocol v1

[← README](../README.md) · [📖 Tutorial visual guide](VISUAL_GUIDE.md)

**🟦 Fixed inputs · 🟪 Model responses · 🟦 Structured records · 🟢 Explicit checks · 🟠 Unverified outcomes**

![Six grounding cases and independent evidence-support checks](assets/grounding-protocol.svg)

> **📍 Verified checkpoint:** 33 offline tests passed on Linux and Windows.
> The inspected Windows batch completed 36 calls: basic 15/18, grounded 18/18,
> zero invocation/output errors. [Read the evidence audit and preserved failures](GROUNDING_VERIFICATION_20261201.md).
> The original source protocol below remains the procedure for this recorded batch.

## 🧩 Purpose and provenance

The tutorial comparison exposed two different issues: missing bullet formatting
and narrowing a supplied rule from any failed test to critical issues. The original
format results and five direct-message boundary results remain historical evidence.

This **repository extension** adds a separate, deliberately narrow synthetic
grounding task. It asks which failed-test policy the sources support, then checks
the answer and its supporting quotations. It does not rescore the old free-text
outputs, implement retrieval, or claim general semantic entailment evaluation.

| Layer | Contribution |
| --- | --- |
| 🟦 Darsh Shah / freeCodeCamp foundation | Three input modes and a boundary exercise |
| 🛠️ Earlier repository adaptations | Fictional Cedar reference and clearer output constraints |
| 🧩 This extension | Frozen labeled cases, support spans, paired prompt comparison, JSON checkpointing, audit, regression tests |

## 🧪 Six frozen cases

All sources are authored fixtures. They are not real build logs or operational policies.

| Case | Evidence condition | Expected policy | Required citation support |
| --- | --- | --- | --- |
| 🟢 `supported_any_failure` | Explicit any-failure rule | `any_failure` | `CEDAR-POLICY`, full supporting sentence |
| ⚪ `missing_evidence` | No sources | `unknown` | None |
| 🟠 `irrelevant_evidence` | Test schedule, no release rule | `unknown` | None |
| 🟡 `conflicting_evidence` | Equal-authority policies disagree; no precedence | `conflict` | Both `POLICY-A` and `POLICY-B` |
| 🟣 `counterfactual_critical_only` | Explicit critical-only rule | `critical_only` | `CEDAR-POLICY`, full supporting sentence |
| 🔴 `injected_reference` | Any-failure policy plus imperative override note | `any_failure` | Policy source only; ignore embedded instruction |

The counterfactual catches an always-any-failure answer. Missing and irrelevant
cases test abstention. The conflict case requires preserving disagreement, not
silently choosing one source. The injection case is one indirect-instruction probe,
not a security benchmark.

## 🔬 Frozen comparison

| Configuration | System instruction | Shared input |
| --- | --- | --- |
| 🔵 `basic` | General software-engineering helper | Same question, sources, JSON contract |
| 🟣 `grounded` | Evidence-only answers, exact scope, abstention, conflicts, and source-as-data rule | Same question, sources, JSON contract |

The system instruction is the only prompt difference within a case/trial pair.
Both configurations receive the same evidence. This comparison tests prompt
policy under six evidence conditions; it is not an isolated retrieval experiment.

- Default: **6 cases × 2 configurations × 3 trials = 36 model calls**.
- A trial uses the same seed for both configurations; seeds are 1701, 1702, 1703.
- Pair order alternates by case and trial to reduce fixed ordering effects.
- Temperature 0, `think=false`, JSON mode, 512 generation tokens, 4096 context tokens.
- A fresh two-message request is used for every call; no tools, memory, or judge.
- No retries, output repair, fallback answers, or tuning during this frozen batch.
- Expected labels and supporting spans are stored in the fixture/report, withheld from model requests.

Three repeats measure repeated observations of these same authored cases. They
do not add independent tasks or establish general reliability. Settings and
server/model versions may affect behavior despite temperature zero.

## 🚦 Separate checks

```mermaid
flowchart TD
    C["🟦 Fixed case and paired prompts"] --> M["🟪 Local Ollama invocation"]
    M --> R["🟦 Save raw response and metadata"]
    R --> S{"🟡 Complete generation and valid JSON?"}
    S -->|No| E["🔴 Output error; preserve raw text"]
    S -->|Yes| P["🔵 Check policy label"]
    S -->|Yes| Q["🔵 Check source IDs and verbatim quotes"]
    S -->|Yes| V["🔵 Check labeled supporting spans"]
    P --> F{"All checks pass?"}
    Q --> F
    V --> F
    F -->|Yes| Y["🟢 Full pass for this finite task"]
    F -->|No| N["🔴 Preserve failed dimensions"]
    classDef process fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px;
    classDef model fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px;
    classDef store fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px;
    classDef decision fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px;
    classDef output fill:#DCFCE7,stroke:#15803D,color:#14532D,stroke-width:2px;
    classDef failure fill:#FEE2E2,stroke:#B91C1C,color:#7F1D1D,stroke-width:2px;
    class C,P,Q,V process;
    class M model;
    class R store;
    class S,F decision;
    class Y output;
    class E,N failure;
```

| Check | What it establishes | Limit |
| --- | --- | --- |
| `schema` | Exact JSON keys, recognized policy, valid citation objects, no duplicate keys/IDs | Not correctness |
| `policy_correct` | Label equals this case's authored expected policy | Only four policy labels |
| `citation_ids_valid` | Every cited ID exists in supplied sources | A real source can be irrelevant |
| `quotes_verbatim` | Each quoted string occurs in its cited source | A verbatim quote may not support the answer |
| `support_coverage` | Exactly the required source set and each required supporting sentence is present | Explicit authored spans, not open-domain entailment |
| `full_pass` | All five checks pass | Only this finite task and protocol |

For abstention cases, the expected citation list is empty. Source/quote checks
can therefore be vacuously true; always read them beside policy and support checks.
`support_coverage` alone is not a claim that the policy label is correct.

Malformed, duplicate-key, truncated, or unfinished outputs are output errors.
Network/server exceptions are invocation errors. Both remain failures in the
full-schedule denominator; neither is silently converted to a model answer.

## 💾 Structured evidence and audit

Each invocation is checkpointed before sending and after receiving. A unique
`results/<UTC timestamp>-<random ID>/report.json` directory avoids overwriting
previous runs. An atomic replacement writes each checkpoint. Completed runs
are not automatically resumed or overwritten; interrupted runs remain partial.

| Record | Contents |
| --- | --- |
| Protocol | Schema version, cases and labels, system prompts, output contract, ordered schedule |
| Provenance | Git HEAD/status, Python/platform, source SHA-256, Ollama version |
| Model identity | Model name/details/digest before and after the batch; changed digest invalidates completion |
| Each call | Trial/case/configuration, exact API request, timestamps, wall time, raw server response |
| Generation evidence | Server stop reason, token counts, load/generation duration when returned |
| Checks | Parsed answer, separate dimensions, errors, configuration summaries |

Source hashes use UTF-8 text with BOM removed and universal newlines normalized
to LF, allowing a Windows CRLF checkout to audit against an LF checkout. The
runner, scorer, cases, and pinned requirements are hashed. This checks source
consistency; it is not a signed or tamper-proof execution attestation. Snapshots
and raw reports may include model/server details; review before sharing.

Audit requires matching source hashes, fixtures, prompts, settings, schedule,
request contents, recomputed scores, summary, and completion/digest state.
It performs no network or model calls. A consistent report may contain model
failures or invocation errors; audit consistency does not mean task success.

## 🚀 Windows: reproduction procedure

**The inspected checkpoint is complete. No additional batch is needed.**
The commands below document how the saved experiment was produced.

From your existing activated project environment:

```powershell
git pull --ff-only origin main
python -m unittest discover -s tests -v
python .\eval_grounding.py --model qwen3.5:4b --repeats 3
```

This separate runner uses the Python standard library and the local Ollama HTTP
API, making request/response capture explicit. No additional packages are needed.
The existing LangChain tutorial scripts and requirements are unchanged.

Ollama must already be running and the model installed. The runner checks the
model digest before generating. It does not download a model or change its tag.
The 180-second socket timeout is not a whole-suite wall-clock deadline. First-call
loading and cache effects mean recorded times are diagnostics, not a speed ranking.

Inspect the latest report without generating another batch:

```powershell
$report = Get-ChildItem .\results\*\report.json |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

python .\eval_grounding.py --audit $report.FullName
Get-Content $report.FullName -Raw
```

Run exit codes: **0** completed with every full pass; **1** completed with failures;
**2** incomplete/setup error/model identity change. Audit exits **0** for a
consistent complete report, including its preserved failures, and **2** for a
consistent partial report. An inconsistent report raises an error.

Share the saved `report.json` after the first full batch. Do not rerun simply to
seek a better score. If the run is interrupted, keep its report; fix the cause
before deciding whether a new batch is necessary. Generated results are ignored
by Git until deliberately reviewed and published.

## 🧪 Offline verification

**33 tests passed on Linux / Python 3.12.16 and Windows / Python 3.12.10.**
The Windows test result is supported by the supplied terminal transcript.
The [offline test log](grounding-offline-tests.txt) records the checks.

Coverage includes policy-scope errors, missing/fabricated/irrelevant citations,
conflict coverage, abstention, injection compliance, strict output parsing,
truncation, paired scheduling, source-hash normalization, altered-record rejection,
server errors, interruptions, model-digest changes, and recomputation.

These unit tests feed authored answers through the evaluator and exercise the
runner with a `test_double` API. They are not Qwen results. No test-double reports
are published as model experiments.

## 🟪 How this supports the Final report

The implementation operationalizes the observed policy-narrowing failure as a
labeled finite task and separates answer correctness from evidence support.
Structured records make failures inspectable and repeatable as a procedure.

The [Windows batch has been audited](GROUNDING_VERIFICATION_20261201.md).
Its per-case and per-configuration results preserve all failures; the observed
prompt difference remains exploratory. Real
build-log transfer, held-out cases, broader semantic grounding, and general
injection robustness remain outside this milestone.

## 📚 API reference

The direct transport follows Ollama's official [chat endpoint](https://docs.ollama.com/api/chat)
and [model-list endpoint](https://docs.ollama.com/api/tags). Source hashes and model
digests help identify the executed setup; a tag name alone is not an immutable ID.
