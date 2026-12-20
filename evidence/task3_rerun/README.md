# Task 3 re-run on the BITS lab VM (review views 3a/3b)

- Code: origin/main at cb285c5 (revised agent from 2c138fb)
- Run id: 20261220T161447Z (CPU, offline cache, Qwen2.5-0.5B-Instruct, 20 questions, agent + planner_disabled)
- Raw outputs: outputs/task3/20261220T161447Z/
- Commands: python scripts/revise_agent.py; python scripts/related_example.py 20261220T161447Z; python scripts/review_views_3.py 3a; python scripts/review_views_3.py 3b

review_views_3.py is a copy of scripts/review_views.py with only the hardcoded run ids set to this run (the original points at run folders that exist only on the author machine).

- review_view_3a.png: multi-hop Q05-Q08. Q05, Q07, Q08 reach both publications and finish OK. Q06 reaches both publications (DOC03 + DOC05) but answer synthesis fails with PARSE_ERROR (successful multi-hop retrieval, unsuccessful synthesis).
- review_view_3b.png: AU-2 supplement example. First control_lookup fails, agent falls back to an exact section scan of AU-2, looks up AC-2 and answers that AU-2 lists AC-2 first, heading ACCOUNT MANAGEMENT, citing DOC05_P0093_C006 and DOC05_P0046_C002.
- run_console.txt: console output of the run (progress bars removed).
