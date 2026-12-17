# Task 3 · Agentic planning, tool selection and bounded multi-step reasoning

Status: IMPLEMENTED, PENDING_REMOTE_LAB_EXECUTION. Owner: Lakshay (took over from Mandhumita, see team chat).

## Files
- src/nist_qa/agent/router.py: `classify(question)` labels the question from its wording only. `route(step)` picks tools.
- src/nist_qa/agent/planner.py: `plan()` builds ordered steps. `finish_query()` completes a dependent step from earlier evidence.
- src/nist_qa/agent/tools.py: `Toolbox` wraps `Search("sparse")`, `Search("dense")` and `ControlLookup` as three tools. A failed call is recorded instead of raised.
- src/nist_qa/agent/state.py: `Step` and `State` hold the intermediate evidence per step.
- src/nist_qa/agent/agent_loop.py: `AgenticQA(llm, tools, use_planner)` runs the bounded loop. `answer()` returns the shared `QAResponse` and leaves the full trace in `self.trace`.
- src/nist_qa/agent/run.py and scripts/run_task3.py: the Lab runner for the planned agent and the planner-disabled ablation.
- tests/test_agent.py: mock-backend tests covering classification of reworded questions, dependent queries, the cycle bound, lookup fallback, clarify/abstain and the ablation.
- notebooks/03_agentic_planning.ipynb: the Task 3 notebook section.

## Routes
| Label | Trigger in the question | Action |
|---|---|---|
| private_data | password, named employee, exact internal figure, budget, "last month" | abstain, no tools |
| needs_scope | my/our + should/must | clarify, no tools |
| ambiguous_edition | CSF or SP 800-61 without an edition | one probe search, then ask which edition |
| edition_comparison | two editions, or one edition + comparison words | one filtered step per edition |
| control_lookup | SP 800-53 control ID | structured lookup, BM25 fallback in DOC05 |
| multi_hop | two different publications | step 1 in the first, step 2 in the second with step-1 terms, optional control lookup |
| single_document / open | one or no publication | one filtered or unfiltered step |

Limits: at most 3 cycles (`agent.max_planning_cycles`), one retry per step, top 5 hits per tool call. Generation reuses the Task 2 model, settings and prompts/rag_qa.txt unchanged.

## Trace fields (outputs/task3/*_traces.jsonl)
question, classification, classification_detail, plan, calls (iteration, tool, inputs, outputs, evidence_ids, intermediate_result, next_action, elapsed_ms), stop_reason, cycles, backend_calls, documents_found, evidence_ids, behavior, latency_ms, retrieval_ms, generation_ms.

## Running in the Lab
```bash
export NIST_REMOTE_LAB=1 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
python -m pytest tests/test_agent.py
python scripts/run_task3.py
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/03_agentic_planning.ipynb
```
Capture full-screen screenshots as evidence/task3/task3_01.png … task3_04.png (routing table, a multi-hop trace, stop reasons, the five traces), then rerun the evidence cell.

## Known limitations
The rules were written with the 20 benchmark questions in view, so their routing accuracy on them is optimistic. Only AC-2 and IR-4 are validated control rows. The relevance check is lexical. Dependent queries add frequent words from step 1, which can be generic.
