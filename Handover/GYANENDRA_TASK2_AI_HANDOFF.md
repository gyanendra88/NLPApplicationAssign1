# Gyanendra's Task 2 Handoff

**NLP Applications · Assignment 1 · PS1 · Task 2 (2 of 10 marks)**  
**From:** Shobana (Task 1 Owner)  
**To:** Gyanendra (Task 2 Owner — Generative QA Baselines, RAG and Evidence Attribution)

---

## 1. What Shobana Has Completed (Already on `main`)

Task 1 is **complete, validated, and frozen** on `origin/main` (through commit `f1e98bc`):

- **Environment & Lockfile:** Python `3.11.18` (`nist-qa` conda environment), [outputs/requirements.lock.txt](file:///home/s2025aa05258/workspace/NLPApplicationAssign1/outputs/requirements.lock.txt).
- **8-Document NIST Corpus (`data/raw/nist/`, `data/metadata/manifest.csv`):** All 8 PDFs (`DOC01`–`DOC08`, 1,081 pages total) verified `VALID_PDF` with SHA-256 hashes.
- **Processed Corpus & Chunks (`data/processed/`):** `4,867` chunks in `chunks.jsonl` (`<= 220` tokens, `40` overlap), plus `pages.jsonl`, `sections.jsonl`, `documents.jsonl`, and `preparation.json`.
- **Structured Controls (`data/structured/controls/nist_controls.csv`):** `215` extracted controls (`AC-2` and `IR-4` human-validated).
- **Persistent Indexes (`artifacts/`):**
  - Sparse BM25 index: `artifacts/indexes/sparse/`
  - Dense FAISS index (`sentence-transformers/all-MiniLM-L6-v2`, 384-dim, 4,867 vectors): `artifacts/indexes/dense/`
  - Embeddings: `artifacts/embeddings/chunk_embeddings.npy`
- **Frozen 20-Question Benchmark (`data/benchmark/`):**
  - All 20 questions (`Q01`–`Q20`, 4 per category) human-reviewed and `validated` in `benchmark.json` and `gold_reference.csv`.
  - `benchmark_manifest.json` status: **`FROZEN`** (`version: 1.0`)
  - **Benchmark hash:** `b3af0933b483435267cb72d8361c43cb67d52184803e860cc4430889dd602fb6`
  - **Corpus hash:** `c44954e7b44d3c4f5286c9f9c68eb14709ce165b6cf14df61870537dcb6c7d1e`
- **Task 1 Evaluation & Notebook:** `outputs/task1/` generated (`retrieval_metrics.csv`, `retrieval_category_comparison.csv`, `retrieval_results.jsonl`, `figures/coverage.png`), all `12` Task 1 unit tests passing, 8 screenshots in `evidence/task1/`, and `notebooks/01_corpus_and_evidence_index.ipynb` executed.

---

## 2. How to Start in the Designated Remote Lab

Run **only inside the designated Remote Lab** (Colab, local Jupyter, and external IDEs are prohibited):

### A. Pull latest `main` and set up Python 3.11
```bash
git pull origin main
conda create -n nist-qa python=3.11 -y   # or reuse existing Python 3.11 env
conda activate nist-qa
export NIST_REMOTE_LAB=1
python -m pip install -e .
python -m pip install -r requirements.txt
python -m ipykernel install --user --name nist-qa
python scripts/check_environment.py
```

### B. Verify the Frozen Task 1 Handover (Do NOT rebuild or modify!)
```bash
python -c "from nist_qa.config import guard; guard(); from nist_qa.benchmark.freeze import frozen; from nist_qa.retrieval.hybrid import Search; from nist_qa.retrieval.structured import lookup_control; print(frozen()[1]); engine=Search('hybrid'); print([h.chunk_id for h in engine.search('AC-2 account management')]); print('AC-2 rows',len(lookup_control('AC-2')))"
```
Confirm:
- `status: FROZEN`, `version: 1.0`
- `benchmark`: `b3af0933b483435267cb72d8361c43cb67d52184803e860cc4430889dd602fb6`
- `corpus`: `c44954e7b44d3c4f5286c9f9c68eb14709ce165b6cf14df61870537dcb6c7d1e`
- `AC-2 rows 1` and 5 chunk IDs returned.

**Important:** Never modify `data/benchmark/`, `data/raw/nist/`, or rerun `freeze_benchmark.py` / `build_indexes.py`. All Tasks 2–5 must use this exact frozen benchmark and index set.

---

## 3. Your Task 2 Instructions (`2 / 10 marks`)

Read `docs/task2_documentation.md`, `docs/remote_lab_execution.md`, and `docs/rubric_traceability.md` before starting.

### Step 1: Run Direct-LLM (Baseline A) and RAG (Baseline B)
- Model configured in `configs/default.yaml`: `Qwen/Qwen2.5-0.5B-Instruct` (`device: cpu`, `do_sample: false`, `max_new_tokens: 384`, `seed: 42`), using `final_top_k: 5`, `max_context_tokens: 3000`, and hybrid retrieval (RRF `k = 60`).
- Run:
  ```bash
  python scripts/run_task2.py
  ```
- Inspect `outputs/task2/` (`direct_llm_results.jsonl`, `rag_results.jsonl`, `prompt_traces.jsonl`, `rag_failure_analysis.jsonl`, and review CSV templates).

### Step 2: Human Review & Failure Analysis (`docs/task2_documentation.md`)
- Complete `answer_review_template.csv` and `claim_review_template.csv` privately without changing keys:
  - Score `1` (all required elements, no prohibited claims), `0.5` (useful incomplete, no material error), `0` (error, guess, or wrong behavior).
  - Verify each RAG atomic claim against cited supplied text (`supported`, `contradicted`, or `not_established`); mark `support_reviewed` only when all facts are checked and supported.
- Document **at least 2 genuine RAG failure traces** (`failure_category`, `incorrect_evidence`, `root_cause`, `improvement`). If fewer than 2 occur naturally, run a separate diagnostic with `NIST_SENSITIVITY=1` and disclose it clearly while keeping primary results intact.
- Rerun `python scripts/run_task2.py` to refresh summary reports after completing the review templates, then run:
  ```bash
  python -m pytest tests/
  ```

### Step 3: Execute Notebook & Capture Evidence Screenshots
Execute `notebooks/02_direct_llm_and_rag.ipynb` with the `nist-qa` kernel in the Remote Lab:
```bash
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=nist-qa notebooks/02_direct_llm_and_rag.ipynb
```
Capture legible, full-screen Remote Lab screenshots under `evidence/task2/` (per `evidence/README.md`):
- `task2_01_model_loading.png`
- `task2_02_direct_llm_execution.png`
- `task2_03_rag_retrieval_scores.png`
- `task2_04_grounded_prompt_and_context.png`
- `task2_05_cited_answer.png`
- `task2_06_baseline_comparison.png`
- `task2_07_rag_failure_case_1.png`
- `task2_08_rag_failure_case_2.png`
- `task2_09_evaluation_metrics.png`

Ensure your notebook includes: aim, inputs, Python implementation, prompt templates, actual outputs, side-by-side 20-question comparison, 2+ RAG failure analyses, explanations/inferences, limitations, a feasible improvement, and AI assistance disclosure.

---

## 4. Handover After Task 2
Once Task 2 is complete and reviewed, pass your `outputs/task2/` baselines and notebook to **Mandhumita (Task 3: Agentic Planning, Tool Selection & Bounded Multi-Step Reasoning)** and **Lakshay (Task 4: Verification & Stress Testing; Task 5: Comparative Evaluation & Ablations)**.
