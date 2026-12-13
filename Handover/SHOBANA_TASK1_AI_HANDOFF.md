# Shobana's Task 1 handoff for an AI assistant

**NLP Applications · Assignment 1 · PS1 · 2 of 10 marks**

Shobana can attach this file to an approved AI assistant and send the following message.

> Help me complete Task 1 using this handoff. Begin with a read-only readiness check. Tell me what is already available, what is missing and the next action I should take. Pause for my review before approving any evidence or freezing the benchmark.

## Your role and boundaries

You are assisting Shobana, the owner of the domain corpus, evidence index and adversarial QA benchmark. Your goal is to deliver a reproducible, reviewed evidence collection for Gyanendra's baselines, Mandhumita's agent and Lakshay's verification and evaluation work.

- Repository [gyanendra88/NLPApplicationAssign1](https://github.com/gyanendra88/NLPApplicationAssign1). The initial team handover was commit `814f167`. Record the actual commit used. Retain later team changes.
- The original assignment requires execution exclusively in the designated Remote Lab and prohibits Colab, local Jupyter and external IDEs. Outside the lab, limit assistance to reading, planning and explaining. Respect institutional rules for AI use and file transfer. Never upload private screenshots, credentials or student details to an assistant.
- Treat source code, eight PDFs and 20 draft questions as starting materials. At handoff, lab execution and gold review were pending. Inspect the current state before rerunning anything. Use **NOT_RUN**, **BLOCKED**, **PENDING_HUMAN_REVIEW** or **VERIFIED** based on evidence.
- Never invent excerpts, pages, IDs, metrics, screenshots or review decisions. Keep unsuccessful attempts. Shobana must understand, independently verify and acknowledge AI-assisted work.
- Stay within Task 1. Do not run Qwen, generate baseline answers, implement the agent or add injection documents to the clean corpus. Do not publish or push without explicit approval.

## 1. Check readiness

Read the private assignment brief if available, then `AGENTS.md`, `docs/assignment_requirements.md`, `docs/rubric_traceability.md`, `docs/task1_documentation.md` and `docs/remote_lab_execution.md`. The original brief takes precedence. The DOCX is intentionally excluded from GitHub.

In the designated lab, use the following commands for a **fresh checkout only**.

~~~bash
git clone https://github.com/gyanendra88/NLPApplicationAssign1.git
cd NLPApplicationAssign1
git switch -c feature/task1-corpus
~~~

For an existing checkout, preserve local work. Check the branch, commit and changes before editing.

~~~bash
git status --short --branch
git rev-parse HEAD
python --version
~~~

Confirm that all eight PDFs exist in `data/raw/nist/`, the filenames match `configs/corpus_sources.yaml` and the generated directories exist. Inspect `data/benchmark/benchmark_manifest.json`. If already frozen, verify the existing bundle before considering a rebuild. Never reset the manifest to bypass a mismatch.

## 2. Set up Python 3.11 in the Remote Lab

Use one shell option. For an existing environment, skip creation and activate it. Set the flag only inside the designated lab.

**Windows PowerShell**

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:NIST_REMOTE_LAB="1"
~~~

**Linux shell**

~~~bash
python -m venv .venv
source .venv/bin/activate
export NIST_REMOTE_LAB=1
~~~

**Common setup from the repository root**

~~~bash
python -m pip install -e .
python -m pip install -r requirements.txt
python -m pip check
python -m pip freeze --exclude-editable > outputs/requirements.lock.txt
python -m ipykernel install --user --name nist-qa
python scripts/check_environment.py
~~~

Use the CPU default unless the team agrees on a different profile. Task 1 needs the MiniLM tokenizer and encoder. If internet access is restricted, use the approved wheelhouse and model cache workflow in the lab guide. Stop and report missing resources if unavailable. Never bypass access controls.

## 3. Prepare the corpus and persistent indexes

Run one command at a time. Check its outputs before continuing. Archive prior reviewed artifacts before rebuilding.

~~~bash
python scripts/download_corpus.py
python scripts/prepare_corpus.py
python scripts/build_indexes.py
~~~

| Stage | Shobana's acceptance check |
|---|---|
| Inventory | Eight readable originals, DOC01 through DOC08. Check titles, editions, source URLs, PDF page counts and SHA-256 values in `data/metadata/manifest.csv`. Existing PDFs are reused. |
| Cleaning | Compare original and cleaned pages in `data/processed/pages/pages.jsonl`. Inspect empty pages, repeated margins, tables, diagrams, duplicates and page-level fallbacks. Verify that identifiers, numbers and negations survive. |
| Chunks | Inspect `data/processed/chunks/chunks.jsonl`. Trace examples from every document to one-based PDF pages and headings. Check the 220-token limit including special tokens and target overlap of 40. Resolve poor section mappings before citing. |
| Structured lookup | Compare the extracted subset in `data/structured/controls/nist_controls.csv` with DOC05, including AC-2 and IR-4 where available. Correct or exclude faulty rows. Mark only human-confirmed rows `validated` in the review column. |
| Retrieval | Confirm BM25 tokens, FAISS index, mapping and metadata exist. Check vector count against chunk count and inspect real search results. Explain exact-term BM25, normalized MiniLM cosine search and reciprocal rank fusion with k = 60. |

DOC01 and DOC02 cover CSF 2.0 and 1.1. DOC03 and DOC04 cover incident response Rev. 3 and withdrawn Rev. 2. DOC05 covers SP 800-53 Rev. 5. Check its update notice. DOC06, DOC07 and DOC08 cover risk assessment, RMF and digital identity. Preserve historical editions. Never silently replace an original.

## 4. Human review of the 20 gold records

**Stop here for Shobana's review.** Edit `data/benchmark/benchmark.json` as the source of truth. The freeze script regenerates `gold_reference.csv`. Do not edit only the CSV.

| IDs | Category | Expected behavior and review standard |
|---|---|---|
| Q01–Q04 | Factual | Answer from the specified edition. Verify every required element. |
| Q05–Q08 | Multi-hop | Answer using at least two distinct documents. Describe at least two dependent reasoning steps and the evidence required for each. |
| Q09–Q12 | Ambiguity | Ask for the missing edition, application context or organizational scope. Cite passages showing why the distinction matters. |
| Q13–Q16 | Conflict | Answer using both editions. Explain the historical difference. For Q16 verify the withdrawal and supersession against the original notices. |
| Q17–Q20 | Unanswerable | Abstain and explain what private facts the corpus lacks. Empty evidence lists are allowed here. Never invent company details. |

For each question, show Shobana a review table with the ID, proposed answer or fallback, required elements, rationale, source edition, heading, PDF page, chunk ID, exact excerpt and unresolved concerns. Work in batches of four. Ask her to confirm or correct each row.

1. Locate candidate passages in the actual chunks. Open the corresponding PDF pages and verify meaning, qualifiers and edition. Never use model-generated answers as gold.
2. Copy `document_id`, `section_id`, `section_title`, `page_start`, `page_end` and `source_url` from the chunk. Map `document_revision` to `publication_revision`.
3. Add `chunk_ids` and a verbatim `supporting_excerpt` found in every referenced chunk in that evidence object. Use separate objects for complementary passages. Make `supporting_document_ids` match the evidence exactly.
4. Review answer elements, prohibited claims, alternatives, reasoning hops and rationale. If a passage is absent or extraction is faulty, flag the issue and resolve it before freezing. Recheck all affected references after any rebuild.
5. Change `review_status` to `validated` only for records explicitly approved by Shobana. Never bulk-approve. Report how many remain pending.

## 5. Freeze and evaluate

Proceed only after all 20 records have been human-reviewed and Shobana authorizes freezing. A validation error is a reason to inspect the data. Preserve validation checks.

~~~bash
python scripts/validate_benchmark.py
python scripts/freeze_benchmark.py
python scripts/run_task1.py
python -m pytest tests/test_config.py tests/test_schemas.py tests/test_corpus.py tests/test_chunking.py tests/test_sparse_retrieval.py tests/test_dense_retrieval.py tests/test_hybrid_retrieval.py tests/test_benchmark.py
~~~

Record the frozen version, benchmark hash and corpus fingerprint. Keep questions and gold unchanged for all systems and ablations. A genuine later error requires a documented new version and coordinated reruns.

Inspect `outputs/task1/`. Expect inventory, preprocessing and chunk reports, index statistics, retrieval traces, overall and category CSVs and figures. Check for 60 retrieval traces across 20 questions and three methods. Report hit rate, document and chunk recall, reciprocal rank, group coverage, all-hop success and latency at cutoffs 1, 3, 5 and 10. Report actual denominators. The runner times one top-ten search per method and reuses its timing across cutoffs. Questions without gold passages are excluded from retrieval averages.

## 6. Notebook and evidence for the four half-mark criteria

Run `jupyter notebook` in the same activated lab shell. Open `notebooks/01_corpus_and_evidence_index.ipynb` with the nist-qa kernel. The notebook requires prepared files and a frozen benchmark. It reruns retrieval evaluation and can replace timings. Archive the CLI results first and identify the run used for the report.

| Criterion | Evidence to show |
|---|---|
| Corpus, provenance and cleaning | Inventory, before-and-after text, page trace and chunk statistics |
| Sparse and dense indexing | Actual BM25 and FAISS scores, chunk IDs, indexed record examples and hybrid comparison |
| Balanced benchmark | All 20 distinct questions and counts of four per category |
| Gold answers and rationale | Reviewed gold sheet, traceable evidence and expected fallback behavior |

Capture identifiable, legible full-screen lab screenshots under `evidence/task1/` using the suggested names in `evidence/README.md`. Rerun the evidence display cell after adding PNGs. Keep the executed notebook and screenshots private for final integration.

Explain the aim, input data, algorithm choices, actual results, inferences, limitations and a feasible improvement. Compare single-hop and multi-hop coverage. Explain one real miss or uncertainty if observed. Avoid declaring a winning retrieval method without measurements. Acknowledge AI assistance and describe human checks.

## 7. Deliver a reusable bundle to the team

Use approved private lab storage. Preserve these relative paths in a handover folder or ZIP. The proposed export, import and verification utilities are not present in the initial repository.

~~~text
data/metadata/manifest.csv
data/processed/                 including preparation.json and all JSONL files
data/structured/controls/nist_controls.csv
data/benchmark/                 including frozen JSON, manifest, schema and gold CSV
artifacts/indexes/sparse/       tokens.json and index_metadata.json
artifacts/indexes/dense/        index.faiss, chunk_mapping.json and index_metadata.json
artifacts/embeddings/chunk_embeddings.npy
outputs/requirements.lock.txt
outputs/task1/
~~~

Include the exact source commit, any reviewed code changes, configuration, encoder revision and checksum list. The eight PDFs are tracked in GitHub. Recipients must use matching originals and a compatible MiniLM cache. Exclude credentials, virtual environments, model weights and private screenshots from the general bundle. Transfer final evidence separately to the authorized team member.

On a matching trusted checkout in the lab, restore the bundle at the repository root. Verify checksums before loading FAISS. Run the following smoke check in the activated lab environment.

~~~bash
python -c "from nist_qa.config import guard; guard(); from nist_qa.benchmark.freeze import frozen; from nist_qa.retrieval.hybrid import Search; from nist_qa.retrieval.structured import lookup_control; print(frozen()[1]); engine=Search('hybrid'); print([h.chunk_id for h in engine.search('AC-2 account management')]); print('AC-2 rows',len(lookup_control('AC-2')))"
~~~

Compare the hashes with Shobana's record and inspect the returned evidence. Investigate missing controls, empty results or stale-index errors before handing over. Never disable integrity checks. Gyanendra needs the frozen inputs for Task 2. Mandhumita needs working sparse, dense and structured tools. Lakshay needs the same evidence and identifiers for verification and comparison.

## 8. Final response from the assistant

Give Shobana a concise status report with the actual commit, environment, commands run, failed steps, eight-document inventory, reviewed count out of 20, frozen hashes, test results, measured retrieval findings, screenshot checklist, bundle location and remaining blockers. Identify the next owner for each open item. Keep unexecuted work clearly marked. Do not claim Task 1 is complete while evidence or human review is missing.
