# Task 3 handover for Mandhumita

PS1 requires an evidence-grounded NIST QA agent with observable plans and bounded tool use. This is a working handover from feature/task2-rag based on 2714de6. Task 2 inference is complete. The [Task 2 documentation](../docs/task2_documentation.md) has the environment, hashes and run ID. The owner confirmed the AI-assisted annotations. All nine screenshots are embedded in the executed Task 2 notebook with private details masked. Keep browser session details out of public copies.

## Starting safely

Use only the university Lab, conda nist-qa, NIST_REMOTE_LAB=1, HF_HUB_OFFLINE=1, OMP_NUM_THREADS=4 and MKL_NUM_THREADS=4. Run python scripts/check_task2.py and python scripts/audit_task2.py with the complete approved private outputs in place. Preserve the original eight PDFs, frozen v1.0 benchmark, gold references and indexes. Do not rebuild them or resume the Task 2 generation run after source changes. Obtain the full benchmark-linked files through approved team storage.

Use the same Qwen/Qwen2.5-0.5B-Instruct CPU decoder, seed 42, greedy decoding and 384 generated tokens. Initialize LocalLLM().load() once from generation.model. Pass only question text to routing. Keep IDs for logging and join gold data only after inference. From retrieval.hybrid instantiate Search("sparse"), Search("dense") or Search("hybrid") and call search(question, top_k=5). Hybrid invokes two tools. It fuses 20 candidates per backend with RRF constant 60. Use retrieval.structured.ControlLookup().lookup(control_id) for validated control rows. Keep provenance when converting EvidenceChunk to RetrievalResult. Feed ranked results to build_context with the Qwen tokenizer and a maximum of 3,000 tokens subject to remaining model capacity. Keep whole blocks and verify cited IDs against supplied blocks.

## Demonstration and evaluation

1. Show routing criteria, pseudocode and three genuine tools. Record each ToolCallTrace with inputs, outputs, evidence IDs and timing. Assemble AgentTrace with classification, plan, selected tools, iterations and stop reason. Return the shared QAResponse.
2. Decompose cross-document questions into dependent steps. Q05 retrieved only DOC01. Test whether risk priorities from CSF can drive targeted retrieval of the RMF Select step. Q02 suggests testing exact control lookup. Avoid question-ID-specific routes.
3. Stop after at most three cycles. Request missing scope or abstain on insufficient evidence. Show five complete traces across routes plus successful and unsuccessful multi-hop attempts. Report negative results if no success occurs.
4. Preserve a planner-disabled variant for Task 5. Count actual backend invocations and report latency without initial loading. Compare with outputs/task2/direct_llm_results.jsonl and rag_results.jsonl. Use outputs/task2/baseline_validation.csv for confirmed measurements.

Direct parsed 4/20 and RAG 16/20. Median times were 3.56 and 3.20 seconds. Confirmed strict accuracy is zero for both. Mean document recall reached 90.625% over 16 applicable cases but reference-group coverage was 12.5%. Q03 had sufficient evidence yet failed generation. Planning benefits require measurement. Include code, actual traces, reasoning, limitations, improvement and identifiable Lab screenshots for final notebook integration.
