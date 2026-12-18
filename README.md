# NLPApplicationAssign1

Evidence-Grounded Agentic Question Answering System for NIST Cybersecurity Standards Using Hybrid RAG, Multi-Step Planning and Self-Correction

NLP Applications Assignment 1, PS1. Measure quality and cost of evidence use against direct generation. Task 1 is frozen. Task 2 ran with owner-confirmed AI-assisted evaluation. Lakshay executed Task 3, with correctness and grounding review pending. Tasks 4, 5 and final integration remain open. AI-assisted development requires human validation. See docs/ai_assistance.md, limitations.md and references.md in docs.

# Ownership


| Member | Responsibility |
|---|---|
| Shobana | Task 1 – Domain Corpus, Evidence Index and Adversarial QA Benchmark |
| Gyanendra | Task 2 – Generative QA Baselines, RAG and Evidence Attribution |
| Lakshay | Task 3 – Agentic Planning, Tool Selection and Bounded Multi-Step Reasoning |
| Madhumita | Task 4 – Claim-Level Verification, Self-Correction and Attack Resistance |
| Madhumita | Task 5 – Controlled Comparative Evaluation and Error Analysis |

Madhumita can load the [confirmed Task 2 baselines](outputs/task2/README.md) without running inference.

The proposed contribution percentage is 25% per member, subject to confirmation based on actual work.

ID | Edition | Publication | Status
---|---|---|---
DOC01 | [NIST Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) | 2024-02 | [published (currency requires review)](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20)
DOC02 | [NIST Cybersecurity Framework 1.1](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.04162018.pdf) | 2018-04 | [historical](https://www.nist.gov/cyberframework/csf-11-quick-start-guide)
DOC03 | [NIST SP 800-61 Rev. 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf) | 2025-04 | [published (currency requires review)](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
DOC04 | [NIST SP 800-61 Rev. 2](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r2.pdf) | 2012-08 | [withdrawn](https://csrc.nist.gov/pubs/sp/800/61/r2/final)
DOC05 | [NIST SP 800-53 Rev. 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) | 2020-09 | [Rev. 5 - check Dec 2020 update on PDF](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)
DOC06 | [NIST SP 800-30 Rev. 1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-30r1.pdf) | 2012-09 | [published (currency requires review)](https://csrc.nist.gov/pubs/sp/800/30/r1/final)
DOC07 | [NIST SP 800-37 Rev. 2](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-37r2.pdf) | 2018-12 | [published (currency requires review)](https://csrc.nist.gov/pubs/sp/800/37/r2/final)
DOC08 | [NIST SP 800-63-4](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63-4.pdf) | 2025-07 | [published (currency requires review)](https://csrc.nist.gov/pubs/sp/800/63/4/final)

# Architecture
Planning, verification and comparative evaluation are planned. Dependencies flow through schemas and config. Only evaluation joins gold data.
```mermaid
flowchart TD
    A[NIST Source PDFs] --> B[PDF Extraction]
    B --> C[Cleaning and Section Parsing]
    C --> D[Evidence Chunks]

    D --> E[BM25 Index]
    D --> F[MiniLM Embeddings]
    F --> G[FAISS Index]
    D --> H[Structured Control Catalog]

    Q[User Question] --> I[Direct LLM]
    Q --> J[Standard RAG]
    Q --> K[Agentic Planner]

    E --> J
    G --> J
    J --> L[Context Builder]
    L --> M[Shared Qwen Model]

    K --> N[Tool Router]
    N --> E
    N --> G
    N --> H
    N --> O[Multi-Step Evidence State]
    O --> M

    M --> P[Claim Verification]
    P --> R{Evidence Sufficient?}
    R -->|Yes| S[Grounded Response]
    R -->|No| T[Bounded Self-Correction]
    T --> P
    T -->|Limit Reached| U[Abstain or Clarify]

    I --> V[Comparative Evaluation]
    J --> V
    S --> V
    U --> V
```

Python 3.11, PyMuPDF, BM25, MiniLM, FAISS, Transformers, PyTorch, Qwen and Pydantic. See configs/default.yaml. Reuse src/nist_qa through scripts and notebooks. Keep generated artifacts, outputs and evidence private. See docs/api_contracts.md and owner handovers before integrating future tasks.

# Designated Remote Lab only
Run from repository root in Python 3.11. Creating source files locally is separate from executing the assignment. Never set the lab flag elsewhere.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:NIST_REMOTE_LAB="1"
~~~

Linux or macOS

~~~bash
python -m venv .venv
source .venv/bin/activate
export NIST_REMOTE_LAB=1
~~~

Common setup with authorized internet access

~~~bash
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install -r requirements.txt
python -m pip check
python -m pip freeze --exclude-editable > outputs/requirements.lock.txt
python -m ipykernel install --user --name nist-qa
python scripts/check_environment.py
python scripts/download_corpus.py
python scripts/prepare_corpus.py
python scripts/build_indexes.py
~~~

First use requires PDF access, MiniLM for preparation and indexing, and Qwen for Task 2. For restricted labs request approved wheelhouse and complete Hugging Face snapshots with cache layout under artifacts/model_cache. Use pip with --no-index --find-links pointing to approved wheels including build tools. Set HF_HUB_OFFLINE=1 and place the originals under data/raw/nist with names from configs/corpus_sources.yaml. No bypass. Optional NIST_PROFILE=gpu requires a compatible PyTorch CUDA build. Select before starting Python.

**Review gate**. Verify original editions and hashes, inspect preprocessing_quality.csv against pages and sections, and check nist_controls.csv against DOC05. Remove incorrect derived rows and mark confirmed rows validated. Review every candidate in data/benchmark/benchmark.json. Search data/processed/chunks/chunks.jsonl for the target sections. Use one evidence object per required passage with document_id, publication_revision from document_revision, section_id, section_title, page_start, page_end, source_url, chunk_ids and a verbatim supporting_excerpt common to those IDs. Separate complementary passages into separate objects. Confirm both editions for conflicts and both reasoning steps for multi-hop. For Q16 inspect withdrawal notices and the revision front matter. Confirm absence for out-of-scope questions. Correct draft answers, independently check all elements and set review_status to validated individually. Freeze regenerates gold_reference.csv. Preserve a private snapshot of all inputs.

~~~bash
python scripts/validate_benchmark.py
python scripts/freeze_benchmark.py
python scripts/run_task1.py
python scripts/run_task2.py
python -m pytest tests/
jupyter notebook
~~~

Validation, freezing, tests and retrieval can run offline with cached dependencies and encoder. For the archived Task 2 experiment, use the saved summaries and leave the run directory unchanged. Archive the entire output tree before changing inputs or restarting an experiment. Avoid concurrent writers. Reuse the same kernel environment. Run component notebooks in Jupyter or use the following after setup and review.

~~~bash
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/01_corpus_and_evidence_index.ipynb
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/02_direct_llm_and_rag.ipynb
python scripts/build_notebook.py
~~~

Task 1 recomputes retrieval timings. Task 2 resumes matching rows including errors. For fresh execution archive previous results first. After integration execute the combined notebook from a fresh kernel, capture full-screen proof, insert PNGs and run the evidence cells. Complete interpretations and contributions privately and follow submission.md. Never publish executed notebooks or the populated manifest without review.
