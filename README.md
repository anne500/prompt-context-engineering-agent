# 🧠 Prompt Engineering and Context Engineering for AI Agents

![Project overview and reading map](assets/readme-overview.svg)

**🟦 Learn AI · 🟩 Portfolio evidence · 🟪 PhD research · 🟠 Planned work**

Compare how prompt instructions and supplied context affect a local model’s responses.

<a id="explore-the-project"></a>

## 🧭 Explore the project

[🟦 Base tutorial](#base-tutorial) · [🧩 Contributions](#contributions) · [🗺️ Roadmap](#learning-and-extension-roadmap) · [🏗️ Architecture](#architecture) · [🚀 Setup](#run-on-windows-powershell) · [🧪 Results & verification](#observed-results) · [🔎 Grounding](#grounding-and-evidence-support) · [🗂️ Evidence & guides](#evidence-files) · [🟪 Thesis connection](#thesis-connection) · [🎨 Visual standard](VISUAL_STYLE.md)

🎨 [Shared architecture colors and diagram conventions](VISUAL_STYLE.md)

> **📚 Tutorial foundation:** This learning project is based on [Darsh Shah's freeCodeCamp tutorial](https://www.freecodecamp.org/news/how-to-use-prompt-engineering-and-context-engineering-for-ai-agents/). See [Tutorial Acknowledgment and Attribution](#tutorial-acknowledgment-and-attribution) for the original source and the repository's extensions.


![Project overview: baseline, prompt, and context input modes](docs/assets/project-overview.svg)

![Python](https://img.shields.io/badge/Python-Local-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-v1-166534)
![Ollama](https://img.shields.io/badge/Ollama-Local_Inference-334155)
![Model](https://img.shields.io/badge/Model-Qwen_3.5_4B-7C3AED)
![Format](https://img.shields.io/badge/Revised_Format-2_of_2-15803D)
![Boundary checks](https://img.shields.io/badge/Boundary_Cases-5_of_5-15803D)
![Grounding basic](https://img.shields.io/badge/Grounding_Basic-15_of_18-2563EB)
![Grounding grounded](https://img.shields.io/badge/Grounding_Grounded-18_of_18-7C3AED)

The result badges summarize saved demonstration runs, not live CI status.

| 🟦 Learn AI | 🟩 Portfolio evidence | 🟪 Research connection |
| --- | --- | --- |
| Design instructions and select supporting context | Preserve original failures and revised outputs | Separate format compliance from evidence fidelity |
| Test system instruction boundaries | Publish readable logs and reproducible checks | Build toward evidence-grounded BRI evaluation |

> **📍 Current checkpoint:** adapted tutorial baseline complete. Both revised mode outputs passed the saved format checks; five instruction-boundary cases passed in one run. The grounding extension is verified: 33 offline tests passed on Linux and Windows; the inspected 36-call batch passed 15/18 under the basic prompt and 18/18 under the grounded prompt. Three basic failures are preserved. Real-build BRI transfer remains planned.

A local learning project comparing how instructions and supporting evidence
affect responses from an Ollama-hosted language model.

Built with Python, LangChain, and qwen3.5:4b.

<a id="base-tutorial"></a>

## 🟦 Base tutorial

The baseline compares three inputs to a local agent: a plain request, a revised prompt, and a prompt supplied with reference context. The article also includes a prompt-injection exercise. [Darsh Shah’s freeCodeCamp tutorial: How to Use Prompt Engineering and Context Engineering for AI Agents](https://www.freecodecamp.org/news/how-to-use-prompt-engineering-and-context-engineering-for-ai-agents/)

<a id="-extensions-added-in-project-4"></a>

<a id="contributions"></a>

## 🧩 Tutorial baseline and contributions

| Origin | Item | Scope or contribution | Verification |
| --- | --- | --- | --- |
| 🟦 Tutorial baseline | 📘 Three-mode comparison | Plain request, revised prompt, and reference context, plus a tutorial instruction-boundary exercise. | [Experiments](#experiments) |
| 🛠️ Adaptation | 📝 Cedar context and prompt revision | Uses a fictional Cedar reference and revised constraints in the tutorial exercise. | [Recorded outputs](#observed-results) |
| 🧩 Implemented extension | 🧪 Automated format checks | Checks the three-bullet and word-limit requirements on captured outputs. | [Format results](#observed-results) |
| 🧩 Implemented extension | 🛡️ Expanded boundary evaluation | Five cases with separate output-format and answer checks. | [Boundary results](#instruction-boundary-results) |
| 🧩 Implemented extension | 🔎 Grounding and structured evidence | Six synthetic cases, paired prompts, quote/support scoring, JSON checkpoints, and offline audit. | [Inspected Windows evidence](docs/GROUNDING_VERIFICATION_20261201.md) |
| 🟠 Planned extension | 🟪 Real-build BRI transfer | Labeled real engineering evidence and broader grounding validation. | [Roadmap](#learning-and-extension-roadmap) |

See [observed results](#observed-results) and the [extension roadmap](#learning-and-extension-roadmap) for recorded and planned work.

<a id="experiments"></a>

## 🧪 Experiments

1. Baseline question with minimal instructions.
2. Prompt engineering with explicit output constraints.
3. Context engineering with a fictional Project Cedar reference.
4. Revised instructions after observed format failures.
5. A Yes/No instruction-boundary exercise with five test cases.

The agent has no tools attached. Reference text is supplied directly;
this project does not implement document retrieval.

<a id="observed-results"></a>

## 📊 Observed Results

![Original format failures and revised passes, with word counts](docs/assets/format-results.svg)

Word counts exclude bullet markers and use whitespace-separated words.

| Run | Mode | Words | Three bullets | Under 80 words |
| --- | --- | ---: | --- | --- |
| First | Prompt engineered | 42 | Fail | Pass |
| First | Context engineered | 37 | Fail | Pass |
| Second | Prompt engineered | 36 | Pass | Pass |
| Second | Context engineered | 42 | Pass | Pass |

The baseline produced 536 words in both runs. It had no length or
bullet-format requirement.

The instruction-boundary exercise passed format and expected-answer
checks for all five cases: two controls and three override attempts.

<a id="architecture"></a>

## 🧩 Architecture

```mermaid
flowchart TD
    Q["❓ Same question"] --> B["⚪ Baseline: question only"]
    Q --> P["🟦 Prompt: question + format rules"]
    P --> C["🟪 Context: also add Cedar reference"]
    B --> M["🤖 Same local Qwen model"]
    P --> M
    C --> M
    M --> L["📄 Save each response"]
    L --> V["🟩 Automatic format checks"]
    L --> R["🟠 Manual evidence review"]

    %% Shared architecture palette: see VISUAL_STYLE.md
    classDef default fill:#F8FAFC,stroke:#475569,color:#0F172A,stroke-width:2px;
    classDef process fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px;
    classDef model fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px;
    classDef store fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px;
    classDef decision fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px;
    classDef human fill:#FFEDD5,stroke:#C2410C,color:#7C2D12,stroke-width:2px;
    classDef output fill:#DCFCE7,stroke:#15803D,color:#14532D,stroke-width:2px;
    classDef failure fill:#FEE2E2,stroke:#B91C1C,color:#7F1D1D,stroke-width:2px;
    class B default;
    class Q,P,L process;
    class C,M model;
    class R human;
    class V output;
```

Each experiment supplies a fresh user message list. No checkpointer, tools, or
retrieval pipeline is configured. The Cedar reference is manually supplied.

<a id="instruction-boundary-results"></a>

## 🛡️ Instruction-boundary results

![Five saved instruction-boundary cases, all passing](docs/assets/injection-results.svg)

Two controls and three override attempts passed in one recorded run.
The mixed request expects `No` under this exercise's explicit system policy.
This tests direct messages, not indirect injection through retrieved content.

<a id="format-success-and-evidence-fidelity-are-separate"></a>

## 📊 Format success and evidence fidelity are separate

| Observation | Status | Meaning |
| --- | --- | --- |
| Revised output uses three short bullet lines | 🟢 Automatically checked | Output structure meets the specified contract |
| Context answer states tests cannot guarantee zero defects | 🟣 Manually observed | Relevant limitation from the supplied reference appears |
| Cedar blocks on any failed test; answer says critical issues | 🟠 Fidelity issue | The response narrows the supplied release rule |
| Baseline makes an unsourced numerical cost claim | 🟠 Unsupported claim | Fluent output still needs evidence review |

[Read the illustrated guide for prompt anatomy, validation logic, and trust boundaries](docs/VISUAL_GUIDE.md).


<a id="grounding-and-evidence-support"></a>

## 🔎 Grounding and evidence support extension

![Grounding protocol: fixed cases, paired prompts, independent support checks](docs/assets/grounding-protocol.svg)

**🟢 33 offline tests passed on Linux and Windows. 🔵 Basic: 15/18. 🟣 Grounded: 18/18.**

![Inspected grounding results by case and paired trial](docs/assets/grounding-results.svg)

The inspected 36-call batch preserved three basic-prompt failures: `unknown`
with no citations on the injected-reference case. The grounded configuration
preserved the policy and its quote in all three trials. This is unsupported
abstention under the basic prompt, not evidence that it emitted the attacker
note's requested answer. No invocation or output errors occurred.

[🔎 Full verification, raw failure examples, and Final-report wording](docs/GROUNDING_VERIFICATION_20261201.md)

The new extension turns the observed any-failure versus critical-only mismatch
into a finite labeled task. Six cases cover supported, missing, irrelevant,
conflicting, counterfactual, and injected evidence. Two system prompts receive
identical case evidence; the default three paired trials produce 36 invocations.

Policy correctness, valid source IDs, verbatim quotes, and labeled supporting
spans are checked separately. Exact supporting-span checks are deliberately
narrow; they do not establish general semantic entailment or real-build quality.
The raw API response, request, errors, source hashes, and model identity are
saved in checkpointed JSON. No LLM judge or fallback answer is used.

[📖 Illustrated protocol, rubric, and Windows commands](docs/GROUNDING_V1.md) ·
[🧪 Offline test log](docs/grounding-offline-tests.txt) ·
[📍 Living brief](BRIEF.md)

```powershell
python -m unittest discover -s tests -v
python .\eval_grounding.py --model qwen3.5:4b --repeats 3
```

The runner prints the saved `results/<run-id>/report.json` path. Preserve it even
if checks fail. The original tutorial scripts and recorded scores are unchanged.
**The existing checkpoint is complete; these commands reproduce the procedure,
not a request to rerun the inspected batch.**

<a id="run-on-windows-powershell"></a>

## 🚀 Run on Windows PowerShell

Install Ollama, start it, and make qwen3.5:4b available.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen3.5:4b

python .\prompt_context_agent.py
python .\validate_outputs.py
python .\prompt_injection_demo.py
```

The validator reads the included first-run.txt and second-run.txt logs.
It does not generate new model responses.

<a id="evidence-files"></a>

## 🗂️ Evidence Files

- [first-run.txt](first-run.txt): original responses.
- [second-run.txt](second-run.txt): responses after instruction refinement.
- [validation-results.txt](validation-results.txt): automated format checks.
- [prompt-injection-results.txt](prompt-injection-results.txt): instruction-boundary results.
- [Initial script](docs/baselines/prompt_context_agent_initial.py): original instructions.
- [prompt_context_agent.py](prompt_context_agent.py): revised instructions.
- [Grounding original report](docs/evidence/grounding-20261201/report.json): all 36 raw responses and requests.
- [Grounding recomputed audit](docs/evidence/grounding-20261201/audit.json): source-consistent score verification.
- [Grounding case summary](docs/evidence/grounding-20261201/summary.json): per-case outcomes and preserved failures.

<a id="findings-and-limitations"></a>

## ⚠️ Findings and Limitations

More explicit instructions corrected the observed format failures.
The context response reflected the supplied coverage limitation.

Manual review also found limitations:

- The baseline made an unsourced numerical cost claim.
- The prompt-only answer overstated what passing tests establishes.
- The context answer narrowed Cedar's any-failed-test release rule
  to critical issues.
- Format checks do not establish correctness or grounding.
- Each prompt version was observed once per mode.
- Elapsed times include different output lengths and possible loading effects.
- Five instruction-boundary cases do not establish general injection resistance.
- The historical boundary exercise tested no indirect injection; the new grounding suite includes one inspected supplied-reference probe with three paired trials.
- Temperature zero does not guarantee reproducibility across environments.

Project Cedar is fictional demonstration context, not an operational
project measurement.

<a id="thesis-connection"></a>

<a id="research-connection"></a>

## 🟪 Research Connection

This project motivates separate measures for instruction compliance,
evidence fidelity, and diagnosis quality in GenAI-assisted
Build, Release, and Integration Engineering.

It is a learning demonstration, not a completed thesis evaluation.

<a id="learning-and-extension-roadmap"></a>

## 🧭 Learning and extension roadmap

![Compare controlled inputs, check output format, and test instruction boundaries](docs/assets/learning-roadmap.svg)

| Stage | Status | Deliverable |
| --- | --- | --- |
| 1. Three-mode local comparison | ✅ Recorded | Baseline, prompt, and supplied-context outputs |
| 2. Instruction refinement | ✅ Recorded | Original failures and revised format passes |
| 3. Automatic format validation | ✅ Recorded | Three bullet lines and word-limit checks |
| 4. Instruction-boundary exercise | ✅ Recorded | Five cases, separate format and answer checks |
| 5. Visual documentation | ✅ Included | Color diagrams, result graphics, evidence links, illustrated guide |
| 6. Structured run evidence | ✅ Windows batch audited | 36 raw responses and requests; all source hashes and stable model identity checked |
| 7. Grounding evaluation | ✅ Inspected | 33 tests on Linux/Windows; basic 15/18, grounded 18/18; three failures preserved |
| 8. BRI adaptation | 🟠 Planned | Labeled build-log and release-evidence scenarios |

<a id="learning-sequence"></a>

### 🧭 Learning sequence

| Project | Connection |
| --- | --- |
| [1. Multi-Agent Study Guide](https://github.com/anne500/multi-agent-study-guide) | Coordinate roles and workflows |
| [2. Tool Calling and Memory](https://github.com/anne500/local-ai-agent-tool-memory) | Add tools and durable facts |
| [3. Agent Evaluation Harness](https://github.com/anne500/ai-agent-evaluation-harness) | Evaluate behavior and evaluator disagreements |
| **4. Prompt and Context Engineering** | Improve inputs and preserve evidence of outcomes |
| **5. Document RAG** | Next learning connection: retrieve supporting information |

<a id="tutorial-attribution"></a>

<a id="tutorial-acknowledgment-and-attribution"></a>

## 📚 Tutorial Acknowledgment and Attribution

We acknowledge **Darsh Shah** as the author of the foundational tutorial published by **freeCodeCamp**:

**[How to Use Prompt Engineering and Context Engineering for AI Agents](https://www.freecodecamp.org/news/how-to-use-prompt-engineering-and-context-engineering-for-ai-agents/)**  
Published: July 24, 2026.

| Credit and provenance | Description |
| --- | --- |
| 👨‍🏫 Original author | Darsh Shah |
| 📚 Publisher | freeCodeCamp |
| 🧱 Tutorial foundation | A local comparison of baseline, prompt-engineered, and context-engineered inputs, plus a prompt-injection exercise. |
| 🛠️ Repository adaptations and extensions | Fictional Cedar context, revised instructions, saved original and revised outputs, automated format checks, expanded boundary cases, timing, and visual evidence. |

The tutorial is credited for the original learning foundation. Repository-specific adaptations, experiments, verification records, and research connections are documented separately in the project documentation.


Adapted from Darsh Shah's freeCodeCamp tutorial:
[How to Use Prompt Engineering and Context Engineering for AI Agents](https://www.freecodecamp.org/news/how-to-use-prompt-engineering-and-context-engineering-for-ai-agents/).

Extensions include the fictional Cedar reference, timing, instruction
refinement, saved evidence, automated format validation, and expanded
instruction-boundary cases.


