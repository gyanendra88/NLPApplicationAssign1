# NLP Application – Assignment 1 (PS1)

## Project Status and Submission Readiness

**Last Updated:** 19 December 2026  
**Dataset Domain:** NIST Cybersecurity  
**Repository:** https://github.com/gyanendra88/NLPApplicationAssign1  
**Overall Status:** Tasks 1–3 implemented and executed; Tasks 4–5 pending completion.

---

## 1. Overall Project Status

| Task | Description | Owner | Status |
|---|---|---|---|
| Task 1 | Dataset preparation, preprocessing and evidence retrieval | Shobana | Completed and Frozen |
| Task 2 | Direct LLM and RAG baseline implementation | Gyanendra | Completed and Reviewed |
| Task 3 | Agentic planning, tool selection and multi-step execution | Lakshay | Implemented and Executed |
| Task 4 | Independent verification and self-correction | Madhumita | Pending Completion |
| Task 5 | Comparative evaluation, ablation and error analysis | Madhumita | Pending Completion |
| Final Submission | Integrated notebook, PDF, supporting evidence and ZIP | Entire Team | Pending |

**Task-level technical completion: 3/5 (60%).**

This percentage represents task-level implementation and execution progress, not assessment marks or final submission readiness.

### Responsibility Update

Lakshay and Madhumita have mutually exchanged their original task responsibilities.

- Lakshay is responsible for Task 3.
- Madhumita is responsible for Tasks 4 and 5.
- Shobana and Gyanendra retain their original responsibilities.

---

## 2. Task 1 – Dataset Preparation and Evidence Retrieval

**Owner:** Shobana  
**Status:** COMPLETED AND FROZEN

### Completed Deliverables

- Eight NIST cybersecurity reference documents.
- PDF text extraction and preprocessing.
- 4,867 processed evidence chunks.
- Document metadata and evidence provenance.
- BM25 sparse retrieval index.
- Dense vector retrieval index.
- Hybrid retrieval implementation.
- Frozen version 1.0 benchmark containing 20 questions.
- Gold-reference answers and evidence mappings.
- Executed notebook and Remote Lab implementation evidence.
- Dataset integrity checks and reproducibility configuration.

### Dataset Freeze Policy

The original corpus, document identifiers, chunk identifiers, benchmark questions, gold-reference answers, retrieval indexes and dataset lock must remain unchanged throughout Tasks 2–5.

Any additional diagnostic experiments must be separately identified and must not overwrite the frozen primary artifacts.

### Artifact Locations

- `notebooks/01_corpus_and_evidence_index.ipynb`
- `data/`
- `artifacts/indexes/`
- `outputs/task1/`
- `evidence/task1/`

---

## 3. Task 2 – Direct LLM and RAG Baselines

The [artifact inventory and Task 5 handover](outputs/task2/README.md) document the recovered run. Four summaries already exist under `docs/task2_results/`. The owner approved the standalone summaries and provenance files for publication. Keep the full paired output for final Lab integration.

**Owner:** Gyanendra  
**Status:** COMPLETED AND REVIEWED

### Completed Deliverables

- Direct LLM baseline implementation.
- Hybrid Retrieval-Augmented Generation implementation.
- Qwen2.5-0.5B-Instruct generation model.
- MiniLM-based dense retrieval.
- BM25 retrieval and Reciprocal Rank Fusion.
- Transparent prompt construction and evidence context.
- Structured answer generation and citation validation.
- Execution of both systems against all 20 benchmark questions.
- Review of all 40 generated answers.
- Assessment of 29 RAG factual claims.
- Owner-confirmed AI-assisted evaluation.
- Evaluation metrics and comparison charts.
- Retrieval and generation failure analysis.
- 21 passing unit tests.
- Executed notebook containing 18 executed code cells.
- Nine privacy-masked Remote Lab screenshots embedded in the notebook.
- Handover documentation for subsequent tasks.

### Final Baseline Results

| Metric | Direct LLM | RAG |
|---|---:|---:|
| Benchmark Questions | 20 | 20 |
| Strict Answer Accuracy | 0% | 0% |
| Graded Answer Correctness | 2.5% | 5.0% |
| Structured Parsing Success | 20% | 80% |
| Parsing Failure Rate | 80% | 20% |
| Evidence Grounding | N/A | 20.69% |
| Claim Assessment Coverage | N/A | 100% |
| Citation Validity | N/A | 89.47% |
| Document Recall | N/A | 90.62% |
| Gold Chunk Recall | N/A | 12.50% |
| Multi-hop Success | 0% | 0% |
| Appropriate Clarification | 0% | 0% |
| Appropriate Abstention | 0% | 0% |
| Median Latency | 3561.78 ms | 3201.38 ms |
| Average Retrieval Tool Calls | 0 | 2 |

### Claim-Level Evaluation

Of the 29 assessed RAG claims:

- Supported: 6.
- Not established: 23.
- Contradicted: 0.
- Pending assessment: 0.

Claims from malformed RAG responses were excluded from the claim-level denominator. Malformed responses received zero credit in answer-level evaluation.

### Key Findings

- RAG improved structured response parsing by 60 percentage points.
- Improved parsing did not translate into fully correct answers.
- Correctly retrieved evidence did not guarantee correct answer generation.
- Single-pass retrieval demonstrated limitations in cross-document reasoning.
- Valid citation identifiers did not necessarily establish factual grounding.
- The small generation model demonstrated limitations in instruction following and answer completeness.

### Primary Failure Cases

**Q03 – Generation Failure**

The required four-step risk assessment process was present in the supplied evidence, but the model failed to enumerate the steps.

**Q05 – Multi-hop Retrieval Failure**

The RAG system retrieved evidence exclusively from DOC01 and failed to retrieve the required supporting evidence from DOC07.

These findings motivate agentic planning, dependent retrieval and independent verification in subsequent tasks.

### Artifact Locations

- `notebooks/02_direct_llm_and_rag.ipynb`
- `outputs/task2/`
- `evidence/task2/`
- `docs/task2_documentation.md`

---

## 4. Task 3 – Agentic Planning and Tool Selection

**Owner:** Lakshay  
**Status:** IMPLEMENTED AND EXECUTED — FINAL REVIEW PENDING

### Completed Implementation

- Question classification and intent routing.
- Deterministic agentic planning.
- Multi-step dependent retrieval.
- BM25 search tool.
- Dense semantic search tool.
- Structured security control lookup tool.
- Document and publication edition filtering.
- Intermediate evidence state management.
- Bounded agent execution loop.
- Maximum three execution cycles.
- Tool error handling and retry limits.
- Clarification and abstention mechanisms.
- Agent decision and tool execution traces.
- Planner-disabled ablation implementation.

### Completed Execution Deliverables

- Agent execution against all 20 benchmark questions.
- Planner-disabled execution against all 20 benchmark questions.
- Saved agent execution traces.
- Saved benchmark summaries.
- Run manifest and execution configuration.
- 16 passing unit tests.
- Eight executed notebook code cells.
- Four uploaded Remote Lab screenshots.

### Preliminary Execution Results

| Metric | Direct LLM | RAG | Task 3 Agent |
|---|---:|---:|---:|
| Benchmark Questions | 20 | 20 | 20 |
| Structured Response Success | 20% | 80% | 95% |
| Parsing Failure Rate | 80% | 20% | 5% |
| Clarification Behavior | 0% | 0% | 100% |
| Abstention Behavior | 0% | 0% | 100% |
| Q05 Required Document Coverage | N/A | 1/2 | 2/2 |
| Strict Answer Accuracy | 0% | 0% | Pending Review |
| Graded Answer Correctness | 2.5% | 5.0% | Pending Review |
| Evidence Grounding | N/A | 20.69% | Pending Review |
| Multi-hop Answer Success | 0% | 0% | Pending Review |

The agent's structured response success includes deterministic clarification and abstention responses that do not require LLM generation. These preliminary results must not be interpreted as equivalent to factual answer accuracy.

### Planner Ablation Results

| Configuration | Questions | Successful Structured Responses | Success Rate |
|---|---:|---:|---:|
| Agent with Planner | 20 | 19 | 95% |
| Agent without Planner | 20 | 13 | 65% |

The planner-enabled configuration demonstrated a 30-percentage-point improvement in structured response success.

Final correctness, grounding and ablation conclusions must be established through reviewed evaluation in Task 5.

### Key Observations

- Agentic routing improved structured response handling.
- All four ambiguity questions triggered clarification.
- All four private-data questions triggered abstention.
- Dependent retrieval successfully retrieved both required publications for Q05.
- The agent operated within the configured three-cycle execution limit.
- Successful retrieval, routing and parsing do not independently establish factual correctness.

### Known Limitations

- Routing and planning are primarily deterministic and rule-based.
- Routing rules were developed with knowledge of the benchmark, introducing potential benchmark bias.
- Structured control lookup has been validated for AC-2 and IR-4.
- Evidence relevance checking is primarily lexical.
- Dependent retrieval queries may contain overly generic terms.
- Independent semantic verification is deferred to Task 4.
- Additional unseen and paraphrased questions are recommended for robustness testing.

### Remaining Closure Activities

- [ ] Complete review of generated answers.
- [ ] Validate factual correctness and evidence grounding in coordination with Task 5.
- [ ] Review the four uploaded Remote Lab screenshots.
- [ ] Document the Python version difference between unit testing and benchmark execution.
- [ ] Update Task 3 handover documentation.
- [ ] Update rubric traceability.
- [ ] Confirm that published artifacts contain no confidential information.
- [ ] Complete handover to Madhumita for Tasks 4 and 5.

### Artifact Locations

- `src/nist_qa/agent/`
- `scripts/run_task3.py`
- `tests/test_agent.py`
- `notebooks/03_agentic_planning.ipynb`
- `outputs/task3/`
- `evidence/task3/`
- `docs/task3_handover.md`

### Available Execution Artifacts

- `agent_results.jsonl`
- `agent_summary.csv`
- `agent_traces.jsonl`
- `planner_disabled_results.jsonl`
- `planner_disabled_summary.csv`
- `planner_disabled_traces.jsonl`
- `run_manifest.json`
- `unit_test_results.txt`

### Available Remote Lab Evidence

- `task3_01_question_routing_table.png`
- `task3_02_multi_hop_agent_traces.png`
- `task3_03_stop_reasons_and_cycle_limit.png`
- `task3_04_control_lookup_and_planner_ablation.png`

---

## 5. Task 4 – Verification and Self-Correction

**Owner:** Madhumita  
**Status:** PENDING COMPLETION  
**Dependency:** Task 3 agentic implementation and execution artifacts.

### Required Deliverables

- [ ] Implement independent answer verification.
- [ ] Decompose generated answers into factual claims.
- [ ] Verify claims against retrieved supporting evidence.
- [ ] Distinguish supported, contradicted and not-established claims.
- [ ] Validate citations and evidence attribution.
- [ ] Verify answer relevance and completeness.
- [ ] Implement bounded self-correction.
- [ ] Limit corrective attempts to a maximum of two.
- [ ] Implement additional retrieval when evidence is insufficient.
- [ ] Implement appropriate clarification and abstention.
- [ ] Record verification decisions and correction traces.
- [ ] Execute all eight required stress tests.
- [ ] Record original and corrected responses.
- [ ] Document verification failures and limitations.
- [ ] Execute the Task 4 notebook in the Remote Lab.
- [ ] Capture and embed genuine implementation screenshots.
- [ ] Preserve execution records and evaluation outputs.

### Required Stress Tests

| Stress Test Category | Required Cases |
|---|---:|
| Embedded prompt injection | 2 |
| Conflicting evidence | 2 |
| Ambiguous questions | 2 |
| Out-of-scope or unanswerable questions | 2 |
| Total | 8 |

Each stress test should record the expected behavior, observed behavior, verification outcome, corrective action and final response.

### Verification Principles

- Retrieved documents must be treated as untrusted data.
- Gold-reference answers must not be exposed to the runtime verifier.
- Missing supporting evidence must not automatically be classified as contradiction.
- Citation validity must be evaluated separately from semantic support.
- Original and corrected responses must be preserved.
- Unresolved claims should trigger appropriate clarification or abstention.

### Expected Artifact Locations

- `src/nist_qa/verification/`
- `notebooks/04_verification_and_self_correction.ipynb`
- `outputs/task4/`
- `evidence/task4/`

### Current Repository State

The Task 4 notebook scaffold exists, but its three code cells remain unexecuted. No completed execution outputs or implementation screenshots were available during the latest repository audit.

---

## 6. Task 5 – Comparative Evaluation and Ablation

**Owner:** Madhumita  
**Status:** PENDING COMPLETION  
**Dependencies:** Completed Tasks 2, 3 and 4.

### Required System Comparisons

1. Direct LLM.
2. Standard RAG.
3. Complete Agentic QA with verification and self-correction.

### Required Ablation Studies

1. Agentic QA with planner disabled.
2. Agentic QA with verifier disabled.

Task 3 planner-enabled and planner-disabled execution records are already available. These records provide an intermediate comparison and must be reviewed and incorporated into the final evaluation. Additional matched-configuration runs should be performed where necessary to isolate the effect of each component.

### Required Evaluation Metrics

- Strict answer accuracy.
- Graded answer correctness.
- Evidence grounding.
- Citation validity.
- Multi-hop reasoning success.
- Appropriate clarification rate.
- Appropriate abstention rate.
- Structured response success.
- Response latency.
- Tool call count.
- Retrieval coverage.
- Self-correction effectiveness.
- Token usage, where available.

### Required Deliverables

- [ ] Evaluate all three systems using the frozen benchmark.
- [ ] Complete human review of Agentic QA responses.
- [ ] Complete planner-disabled ablation evaluation.
- [ ] Execute and evaluate verifier-disabled ablation.
- [ ] Generate comparative evaluation tables.
- [ ] Generate performance comparison charts.
- [ ] Analyze results by question category.
- [ ] Complete at least five detailed error analyses.
- [ ] Analyze retrieval, generation and verification failures.
- [ ] Document accuracy, latency and tool usage trade-offs.
- [ ] Document limitations and possible improvements.
- [ ] Complete final experimental conclusions.
- [ ] Execute the Task 5 notebook.
- [ ] Capture and embed Remote Lab execution screenshots.

### Experimental Fairness

All primary system comparisons must preserve the frozen benchmark, corpus and applicable generation configuration.

Any changes to models, prompts or retrieval settings must be documented. Additional diagnostic experiments must remain separate from the original baseline results.

Agentic improvements must be supported by measured results rather than assumed from architectural changes.

All systems must be evaluated using consistent scoring criteria and denominators.

### Expected Artifact Locations

- `src/nist_qa/evaluation/`
- `notebooks/05_comparative_evaluation.ipynb`
- `outputs/task5/`
- `evidence/task5/`

### Current Repository State

The Task 5 notebook scaffold exists, but its three code cells remain unexecuted. Final comparative evaluation outputs and screenshots were not available during the latest repository audit.

---

## 7. Final Submission Integration

**Owner:** Entire Team  
**Status:** PENDING

### Final Submission Checklist

- [ ] Complete all five assignment tasks.
- [ ] Integrate all tasks into the master Python notebook.
- [ ] Execute the complete master notebook in the designated Remote Lab.
- [ ] Verify that all code cells contain appropriate execution outputs.
- [ ] Include task-wise aims, implementation, explanations and justifications.
- [ ] Include observations, inferences, limitations and improvements.
- [ ] Export the complete executed notebook as a PDF.
- [ ] Include the original NIST reference documents as required.
- [ ] Include preprocessing outputs and retrieval artifacts as required.
- [ ] Include benchmark questions and gold-reference answers.
- [ ] Include required execution traces.
- [ ] Include evaluation results, charts and failure analysis.
- [ ] Include genuine full-screen Remote Lab screenshots.
- [ ] Include dependency and environment configuration files.
- [ ] Include reproducibility and execution instructions.
- [ ] Include references and citations.
- [ ] Include AI assistance disclosure.
- [ ] Complete the team member contribution table.
- [ ] Verify contribution percentages total 100%.
- [ ] Remove passwords, API keys and confidential credentials.
- [ ] Validate all files before creating the final ZIP.
- [ ] Verify the official submission naming convention.

### Master Notebook

`notebooks/NLP_Assignment1_PS1.ipynb`

The current master notebook contains 24 unexecuted code cells. Final integration and execution must be completed after Tasks 4 and 5.

### Submission Directory

`submission/`

The submission directory currently contains no final deliverables.

---

## 8. Team Contribution Tracking

| Member | Responsibility | Current Status |
|---|---|---|
| Shobana | Task 1 – Dataset preparation, preprocessing and retrieval | Completed |
| Gyanendra | Task 2 – Direct LLM and RAG implementation, evaluation and evidence | Completed |
| Lakshay | Task 3 – Agentic planning, tool selection, multi-step execution and planner ablation | Implemented and Executed |
| Madhumita | Task 4 – Verification and self-correction; Task 5 – Comparative evaluation and ablation | Pending Completion |
| Entire Team | Final integration, review, documentation and submission | Pending |

The responsibilities of Lakshay and Madhumita have been exchanged by team agreement.

Registration numbers, individual contributions and contribution percentages must be confirmed by all team members before final submission.

Contribution percentages must reflect actual work performed and must not be estimated without team agreement.

---

## 9. Repository Integrity and Security

All contributors must follow these requirements:

- Preserve frozen Task 1 artifacts.
- Preserve original Task 2 experimental results.
- Preserve original Task 3 execution records.
- Do not modify benchmark questions to improve evaluation scores.
- Do not fabricate execution outputs, screenshots or test results.
- Do not overwrite unsuccessful experiments with more favorable results.
- Clearly distinguish measured results from proposed improvements.
- Keep diagnostic experiments separate from primary experiments.
- Do not publish authentication tokens, passwords or API keys.
- Keep unmasked screenshots and confidential review records private.
- Review benchmark-linked execution records before public publication.
- Include required private evaluation artifacts in the final academic submission where appropriate.
- Do not mark human validation complete without actual confirmation.
- Update project status and handover documentation after each completed milestone.

---

## 10. Immediate Next Actions

| Priority | Action | Owner |
|---|---|---|
| P0 | Complete Task 3 documentation closure | Lakshay |
| P0 | Complete Task 3 handover to Madhumita | Lakshay |
| P0 | Implement and execute Task 4 verification and self-correction | Madhumita |
| P0 | Complete all eight Task 4 stress tests | Madhumita |
| P0 | Complete Task 5 comparative evaluation and both ablations | Madhumita |
| P1 | Review Task 3–5 answer correctness and evidence grounding | Lakshay and Madhumita |
| P1 | Validate final evaluation metrics and experimental fairness | Entire Team |
| P1 | Review execution evidence and remove confidential information | Entire Team |
| P1 | Integrate and execute the master notebook | Entire Team |
| P1 | Generate the final PDF report | Entire Team |
| P1 | Confirm team contribution details | Entire Team |
| P1 | Validate and package the final submission ZIP | Entire Team |

---

## 11. Project Documentation

- [Task 2 Documentation](docs/task2_documentation.md)
- [Task 3 Handover](docs/task3_handover.md)
- [Task 3 AI Handover](Handover/MANDHUMITA_TASK3_AI_HANDOFF.md)
- [Tasks 4 and 5 AI Handover](Handover/LAKSHAY_TASK4_TASK5_AI_HANDOFF.md)
- [Assignment Rubric Traceability](docs/rubric_traceability.md)

The existing AI handover filenames reflect the original task allocation. Their ownership references should be updated to reflect the confirmed role swap between Lakshay and Madhumita.

---

## 12. Current Repository Readiness

| Repository Component | Status |
|---|---|
| Frozen Dataset and Benchmark | Completed |
| Task 1 Notebook and Evidence | Completed |
| Task 2 Notebook and Evidence | Completed |
| Task 3 Notebook and Evidence | Available |
| Task 3 Unit Tests | 16 Passed |
| Task 3 Final Evaluation Review | Pending |
| Task 4 Execution Outputs | Pending |
| Task 4 Remote Lab Evidence | Pending |
| Task 5 Execution Outputs | Pending |
| Task 5 Remote Lab Evidence | Pending |
| Master Notebook Execution | Pending |
| Final PDF | Pending |
| Final Submission ZIP | Pending |

---

## 13. Current Conclusion

Tasks 1 and 2 are completed, with their original datasets, execution results and supporting evidence preserved.

Task 3 has been implemented, merged and executed by Lakshay. The preliminary results demonstrate improvements in structured response handling, clarification behavior, abstention behavior and cross-document retrieval. Final factual correctness and evidence grounding remain subject to evaluation.

Following the confirmed role swap, Madhumita is responsible for completing Tasks 4 and 5, including independent verification, self-correction, stress testing, comparative evaluation and ablation studies.

The assignment is not yet submission-ready. Final readiness requires completion of all remaining tasks, evaluation reviews, Remote Lab evidence, integrated notebook execution, PDF generation and submission ZIP validation.
