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

Validation, freezing, tests and retrieval can run offline with cached dependencies and encoder. Review outputs/task2 per task2_documentation.md, then rerun run_task2.py to refresh reports. Archive the entire output tree before changing inputs or restarting an experiment. Avoid concurrent writers. Reuse the same kernel environment. Run component notebooks in Jupyter or use the following after setup and review.

~~~bash
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/01_corpus_and_evidence_index.ipynb
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/02_direct_llm_and_rag.ipynb
python scripts/build_notebook.py
~~~

Task 1 recomputes retrieval timings. Task 2 resumes matching rows including errors. For fresh execution archive previous results first. After integration execute the combined notebook from a fresh kernel, capture full-screen proof, insert PNGs and run the evidence cells. Complete interpretations and contributions privately and follow submission.md. Never publish executed notebooks or the populated manifest without review.
