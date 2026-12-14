# Collaboration
Clone with git clone https://github.com/gyanendra88/NLPApplicationAssign1.git and enter NLPApplicationAssign1. Start from main with git switch main and git pull --ff-only origin main. Use git switch -c feature/task1-corpus or choose feature/task2-rag, feature/task3-agent, feature/task4-verification or feature/task5-evaluation by ownership.
Synchronize via git fetch origin then git merge origin/main. Stage named files and inspect git diff --cached before git commit. After approval use git push -u origin HEAD and open a GitHub pull request targeting main. Request owner review before crossing module boundaries. Agree schema changes first and test consumers together. Freeze jointly before evaluation. Correct genuine benchmark errors only in a new documented version and rerun all systems.

---

## Task 1 Contribution Record — Shobana (2 / 10 marks)

**Role:** Owner of Domain Corpus, Evidence Index, and Adversarial QA Benchmark (Task 1).  
**Execution Environment:** Designated Remote Lab (`g3.prayogshala.bits-pilani.ac.in`, user `s2025aa05258`, Python `3.11.18` in `nist-qa` conda environment, `NIST_REMOTE_LAB=1`).  
**Commits:** `af397ac`, `a2adcda`, `95f7786`, `ce65686`, `f1e98bc`, `b200d5b`.

### Implemented & Verified Deliverables
1. **Remote Lab Environment & Dependency Lock (`outputs/requirements.lock.txt`):**
   - Configured Python `3.11.18` (`nist-qa` kernel), installed editable package (`nist-qa==0.1.0`) and dependencies (`torch 2.15.0`, `transformers 5.27.1`, `sentence-transformers 6.3.0`, `faiss-cpu 1.16.1`, `rank-bm25 0.2.2`, `pymupdf 2.2`, `pydantic 2.14.4`), verified via `scripts/check_environment.py` and `pip check`.
2. **Eight-Document NIST Corpus & Provenance (`data/raw/nist/`, `data/metadata/manifest.csv`):**
   - Verified all 8 original NIST publications (`DOC01`–`DOC08`, 1,081 total pages): CSF 2.0 (32 pp.), CSF 1.1 (55 pp.), SP 800-61 Rev. 3 (48 pp.), SP 800-61 Rev. 2 withdrawn (80 pp.), SP 800-53 Rev. 5 (492 pp.), SP 800-30 Rev. 1 (95 pp.), SP 800-37 Rev. 2 (183 pp.), and SP 800-63-4 (96 pp.) — all `VALID_PDF` with SHA-256 checksums.
3. **Cleaning, Section-Aware Chunking & Structured Control Lookup (`data/processed/`, `data/structured/controls/nist_controls.csv`):**
   - Ran `scripts/prepare_corpus.py`, producing `pages.jsonl` (1,081 pages), `sections.jsonl`, `documents.jsonl`, `chunks.jsonl` (**4,867** chunks capped at **220** MiniLM tokens with **40**-token overlap), and `preparation.json`.
   - Extracted **215** structured controls into `nist_controls.csv` and human-validated `AC-2` (pp. 46–47) and `IR-4` (p. 179).
4. **Persistent Sparse (BM25) & Dense (FAISS) Indexes (`artifacts/indexes/`, `artifacts/embeddings/`):**
   - Ran `scripts/build_indexes.py` to build the BM25 token index (`artifacts/indexes/sparse/`), `sentence-transformers/all-MiniLM-L6-v2` 384-dim normalized embeddings (`chunk_embeddings.npy`), and FAISS index (`artifacts/indexes/dense/`, hash `dcfeb1287bb62f984f23e540842520f33b363cc6b1c304767c2c29c63378b071`), supporting RRF (`k = 60`) hybrid retrieval.
5. **20-Question Adversarial Benchmark Review & Freeze (`data/benchmark/`):**
   - Reviewed all 20 benchmark questions (`Q01`–`Q20`: 4 Factual, 4 Multi-hop, 4 Ambiguity, 4 Conflict, 4 Unanswerable) in batches, verified verbatim chunk excerpts and metadata (`document_id`, `publication_revision`, `section_id`, `section_title`, `page_start`, `page_end`, `source_url`, `chunk_ids`) against `chunks.jsonl`, and marked all 20 records `validated`.
   - Validated via `scripts/validate_benchmark.py` (`20/20`) and froze via `scripts/freeze_benchmark.py` (`version: 1.0`, `status: FROZEN`, benchmark hash `b3af0933b483435267cb72d8361c43cb67d52184803e860cc4430889dd602fb6`, corpus hash `c44954e7b44d3c4f5286c9f9c68eb14709ce165b6cf14df61870537dcb6c7d1e`).
6. **Retrieval Evaluation, Unit Tests, Executed Notebook & Evidence (`outputs/task1/`, `evidence/task1/`, `notebooks/01_corpus_and_evidence_index.ipynb`):**
   - Executed `scripts/run_task1.py` across 20 questions x 3 methods (`dense`, `sparse`, `hybrid` at `k = 1, 3, 5, 10`; `n = 16`, `multi_n = 4`; `multi_all = 0.0` at `k <= 10`, demonstrating the need for Task 3 multi-step retrieval).
   - Passed all **12** Task 1 unit tests (`pytest` across 8 test modules) and verified the Section 7 handover smoke check (`AC-2 rows 1`).
   - Captured 8 full-screen Remote Lab screenshots (`task1_01_...png` to `task1_08_...png`) in `evidence/task1/`, executed `notebooks/01_corpus_and_evidence_index.ipynb` end-to-end with the `nist-qa` kernel, and authored `Handover/GYANENDRA_TASK2_AI_HANDOFF.md` for Task 2 continuity.
