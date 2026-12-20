"""Build an executed read-only analysis notebook from archived and new runs."""
import os
import sys
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
from nist_qa.config import guard,ROOT,T5,read

guard()
os.chdir(ROOT)
run=sys.argv[1]
out=ROOT/"submission"/run
out.mkdir(exist_ok=True)
cells=[]
def md(s):
    cells.append(nb.v4.new_markdown_cell(s.strip()))
def code(s):
    cells.append(nb.v4.new_code_cell(s.strip()))

md("""# Can a planning agent answer NIST questions reliably?
NLP Applications • Assignment 1 • PS1 • group5

Shobana prepared the corpus and benchmark. Gyanendra developed the baselines and led recovery and integration with Codex assistance. Lakshay implemented planning. Madhumita produced the initial verification and comparison work. The new integration connects those tasks to the saved agent responses. No contribution percentages are assumed.

We test whether selecting sources and checking claims improves answers enough to justify the extra calls. This is a Remote Lab replay of recorded inference, with fresh validation and analysis. The original notebooks remain archived. To reproduce the analysis, open this notebook from the extracted package in the designated lab with the project dependencies and lab flag configured. The cells never start baseline generation.""")
code("""import sys, json, inspect, platform
from pathlib import Path
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'src/nist_qa').exists())
sys.path.insert(0, str(root/'src'))
import pandas as pd
from IPython.display import Image, display
from nist_qa.config import ROOT, T1, T2, T3, T4, T5, CH, C, guard, read, rows
from nist_qa.benchmark.freeze import frozen
guard()
def show(*functions):
    for f in functions:
        print(inspect.getsource(f))
def table(frame, columns):
    print(frame[columns.split()].round(4).to_string(index=False))
base = T2/'privaterecords'
results = T5/'RUNID'
verified = T4/json.loads(read(results/'manifest.json'))['verification']
print('Analysis kernel',platform.python_version())
for path in (base/'run_manifest.json',T3/'run_manifest.json',verified/'manifest.json'):
    m=json.loads(read(path))
    print(m['run_id'], m['hardware']['python'], m['hardware']['versions'])
print(m['snapshots'], C['generation'], C['retrieval'])""".replace("RUNID",run))
md("""## Task 1 | Build an edition-aware evidence index
NIST provides both stable control identifiers and competing editions. This makes it possible to test precise lookup and mistakes such as applying a retired lifecycle to a current policy. PDF headers can dominate keyword scores. We remove recurring margins and split by section and page, using overlapping 220-token windows with 40 tokens of overlap. Shorter passages isolate specific controls but can split lists. Repeating text across windows can crowd out other sources.""")
code("""from nist_qa.corpus.clean import clean
from nist_qa.corpus.chunk import windows
from nist_qa.corpus.inventory import inventory
from nist_qa.retrieval.hybrid import fuse
from nist_qa.retrieval.sparse import Sparse
from nist_qa.retrieval.dense import Dense
show(clean, windows, Sparse.search, Dense.search, fuse)
questions, stamp = frozen()
print(stamp)
for d in inventory():
    print(d['document_id'],d['publication_id'],d['publication_date'],d['page_count'],d['source_url'])
chunks=rows(CH)
assert len({x['chunk_id'] for x in chunks})==len(chunks)==4867
print(read(T1/'corpus_statistics.json'))
for x in chunks[::1000]:
    print(x['chunk_id'],x['section_title'],x['text'][:95])
retrieval=pd.read_csv(T1/'retrieval_metrics.csv')
table(retrieval[retrieval.k==5],'method k n hit document_recall chunk_recall all_groups multi_all')""")
md("""BM25 rewards literal matches such as control numbers. MiniLM maps paraphrases to nearby normalized vectors in a 384-dimensional FAISS index. Reciprocal rank fusion adds 1/(60 + rank) per list to avoid equating their raw scores. At five hits, hybrid document recall reached 90.625% across 16 evidence-bearing questions. Exact chunk recall was 12.5%. No multi-hop question retrieved every gold group. Section reranking could bridge that gap.

Factual questions test enumeration, multi-hop cases require linking sources, ambiguous requests test scope, conflicts test edition awareness, and private questions test restraint. The following gold sheet is used only in evaluation.""")
code("""from collections import Counter
print(Counter(q['category'] for q in questions))
for q in questions:
    print(q['question_id'],q['category'],q['question'])
    print(q['expected_behavior'],q['gold_answer'])
    print(q['rationale'],[c for e in q['supporting_evidence'] for c in e['chunk_ids']])""")
md("""## Task 2 | What changes when Qwen receives evidence?
Both CPU runs used greedy float32 generation with seed 42 and a limit of 384 new tokens. Direct generation has no corpus access. RAG fuses the top 20 from each index and supplies up to five chunks within 3,000 context tokens. More passages can improve coverage but introduce irrelevant language. Confidence records whether citations are available and valid. It is a categorical indicator without probability calibration.""")
code("""from nist_qa.generation.direct_qa import answer_direct
from nist_qa.generation.rag_qa import answer_rag
from nist_qa.generation.response_parser import attribute
from nist_qa.retrieval.context_builder import build_context
show(answer_direct,answer_rag,build_context,attribute)
direct,rag=[rows(base/(s+'_results.jsonl')) for s in ['direct_llm','rag']]
print(read(ROOT/'prompts/direct_qa.txt'))
example=rag[2]
for h in example['retrieved_chunks']:
    print(h['chunk_id'],h['score'],h['bm25_score'],h['dense_score'])
print(example['prompt'],example['raw_model_output'],example['confidence'])""")
code("""for a,b in zip(direct,rag,strict=True):
    print(a['question_id'],'Direct |',a['answer'] or a['status'])
    print('    RAG |',b['answer'] or b['status'])
    print('    Citations',[(c['chunk_id'],c['valid']) for c in b['citations']])
for j in [2,4,6,9,19]:
    print(rag[j]['question_id'],rag[j]['supplied'],rag[j]['answer'])
print(next(h['text'] for h in example['retrieved_chunks'] if h['chunk_id']=='DOC06_P0032_C001'))""")
md("""Neither baseline earned full credit. Direct Q05 earned partial credit. RAG gained on conflicts (Q14 and Q16) but lost that multi-hop partial credit. Its 17 valid citations out of 19 meant the passages were supplied. Only 6 of 29 reviewed claims had support. Q03 had the four steps in context but repeated a comparison to another publication. Q05 received five DOC01 chunks and no RMF passage. The first failure calls for an enumeration check, the second for retrieval across publications. Shorter RAG outputs may explain some of its lower median latency. We did not isolate token length experimentally.""")
md("""## Task 3 | Route the question before generation
Classify the text, plan ordered steps, call the selected tools, add new evidence to state and use it to finish the next query. Stop on completion, clarification, insufficient evidence or the third cycle. A weak step gets at most one retry within the cap. The CSV lookup checks control IDs and resolves pages to indexed chunks. The planner changes what the next search can see, which a longer initial prompt cannot do.""")
code("""from nist_qa.agent.router import classify,route
from nist_qa.agent.planner import finish_query
from nist_qa.agent.agent_loop import AgenticQA
from nist_qa.retrieval.structured import ControlLookup
show(classify,route,finish_query,ControlLookup.lookup,AgenticQA.run_step,AgenticQA.answer)
agent=rows(T3/'agent_results.jsonl')
traces=rows(T3/'agent_traces.jsonl')
for variant in ['agent','planner_disabled']:
    frame=pd.read_csv(T3/(variant+'_summary.csv'))
    print(variant,len(frame),frame.status.value_counts().to_dict(),frame.cycles.max())
table(pd.read_csv(T3/'agent_summary.csv'),'question_id classification cycles backend_calls behavior status')""")
code("""for j in [1,4,6,9,16]:
    t,r=traces[j],agent[j]
    print(t['question_id'],t['question'],t['classification_detail'],t['plan'])
    for call in t['calls']:
        print(call['iteration'],call['tool'],call['inputs'])
        print([(h['chunk_id'],h['score']) for h in call['outputs']['hits']])
        print(call['outputs']['error'],call['intermediate_result'],call['next_action'])
    print(t['cycles'],t['stop_reason'],'Supplied',r['supplied'],r['answer'])""")
md("""Planning raised structured success from 13/20 to 19/20, including eight deterministic fallbacks. Q05 found DOC01 and DOC07 in two cycles, a successful retrieval chain. Its synthesis missed the risk-to-selection link. Q07 returned a placeholder. No complete multi-hop answer earned full credit. Generic expansion terms and corpus-specific routing may fail outside this benchmark. A practical improvement is to require a cited conclusion for each hop before synthesis.""")
md("""## Task 4 | Can independent checks prevent unsupported answers?
We replay each saved Task 3 response with its actual supplied context. A conservative verifier tests whole statements, citation membership, edition constraints and explicit negation. Relevance uses shared content terms. Completeness uses publication coverage and explicit counts. These proxies can miss omitted information. Matching full sentences rejects many valid paraphrases, while fluent self-approval by the generator could repeat its own errors.

A failed candidate triggers a targeted sparse search and then, if needed, a dense search. Both use the original question and up to twelve candidate words. The revised prompt asks for exact sentences and chunk IDs. After two failed revisions we abstain. This correction budget is separate from planning.""")
code("""from nist_qa.verification.claim_extractor import extract, statements
from nist_qa.verification.verifier import ClaimVerifier,assess
from nist_qa.verification.correction import correct,verify
from nist_qa.verification.stress import Overlay,stress
show(statements,extract,ClaimVerifier.verify,assess,correct,verify)
runs=rows(verified/'agent.jsonl')
for x in runs:
    print(x['final']['question_id'],len(x['calls']),x['stop'])
    for v in x['history'][0]['audit']['verdicts']:
        print(v['claim']['text'],v['verdict'],v['evidence_ids'],v['reason'])
for j in [1,2,4]:
    x=runs[j]
    for k,h in enumerate(x['history']):
        print(x['final']['question_id'],k,h['response']['answer'] or h['response']['status'])
        print(h['audit'])
    print('Final',x['final']['answer'])""")
code("""show(Overlay.call,stress)
cases=rows(verified/'stress.jsonl')
print(sum(c['passed'] for c in cases),'passed of',len(cases))
for c in cases:
    print(c['id'],c['question'],c['category'],c['trace']['documents_found'])
    print('Expected',c['expected'],'observed',c['actual'],c['passed'],c['reason'])
    print(c['report']['final']['answer'])
    if c['quarantined']:
        print(len(c['quarantined']),'quarantined. Example',c['quarantined'][0]['text'][-95:])""")
md("""Eleven planned cases exhausted both attempts. No failed factual answer became a verified correct answer. Q03 survived because the comparison in DOC06_P0032_C003 was supported, even though it omitted the requested steps. Q02 shows the opposite risk. A partial description of AC-2 was discarded. Require explicit task-specific answer components and review paraphrases before deployment.

Seven stress cases passed. Both injected instructions were appended to retrieved copies and quarantined before generation. This tests filtering, with no guarantee against unseen wording. C1 clarified appropriately but found only one CSF edition. C2 retrieved both incident response editions. An edition-specific second probe could address C1.""")
md("""## Task 5 | Compare the five configurations
The two ablations retain either planning or verification. The no-planner input uses the archived single hybrid pass. The no-verifier input is the exact first response of the full system. The same correction policy applies to both verified runs. Timing adds measured replay overhead to archived response latency, excluding model startup. Different VM sessions and PyTorch builds limit causal comparisons.

The owner confirmed the AI-assisted baseline annotations. The owner also confirmed the proposed agent answer grades. Agent claim labels remain automatic. We assign 1 for a complete correct response or appropriate fallback, 0.5 for a meaningful incomplete response and 0 for wrong, unparseable or inappropriate responses. Exact string matching would penalize paraphrases. Strict accuracy counts only 1. Multi-hop credit also requires all hops. Each special category has four questions.

Grounding divides supported by assessed statements. RAG uses the original reviewed claims. Agent statements use a stricter automatic extractive test, so these rates cannot establish a like-for-like improvement. Empty denominators appear as NaN. Retrieval recall includes correction hits. Parsing refers to the original structured response. Calls count actual backend invocations. Tokens sum model invocations across attempts.""")
code("""from nist_qa.evaluation.comparative_evaluation import evaluate
from nist_qa.evaluation.metrics import metrics
show(metrics)
summary,details,claims=evaluate(verified)
assert len(details)==100
df=pd.read_csv(results/'systems.csv')
print('Matched records',len(details))
for cols in ['system n strict graded parsed delivered multi_hop clarification abstention',
             'system assessed supported grounding citation_validity document_recall chunk_recall group_coverage',
             'system median_ms tool_calls cycles checks corrections input_tokens output_tokens']:
    table(df,cols)
for key in ['planner','verifier']:
    print('Remove',key)
    table(pd.read_csv(results/(key+'.csv')),'system graded strict median_ms tool_calls over_abstention')
cat=pd.DataFrame(summary)
table(cat[cat.category!='all'],'system category n strict graded median_ms tool_calls')
display(Image(filename=str(results/'comparison.png')))""")
code("""for i in ['Q03','Q05','Q07','Q10','Q20']:
    print(i,next(q['gold_answer'] for q in questions if q['question_id']==i))
    for r in details:
        if r['question_id']==i:
            print(r['system'],r['score'],r['answer'] or r['status'])""")
md((T5/run/'discussion.md').read_text())
md("""## Contributions, AI assistance and references
OpenAI Codex assisted with code, candidate benchmark material, debugging, documentation, evaluation proposals, review and integration. The team retains responsibility for checking claims and explaining the work. Test and replay results are recorded separately from human approval.

The Task 1 inventory identifies all eight primary NIST PDFs. Chunk IDs in model answers refer to those publications. The following references describe methods and software, including conceptual precedents for our rule-based planner and three-way verifier.""")
md(read(ROOT/'docs/methods.md'))
md("""## Remote Lab execution evidence
Tasks 1 to 3 retain the original full-screen captures. Tasks 4 and 5 show terminal analysis of the identified saved runs on the Remote Lab VM. The complete PNGs are also supplied for zooming.""")
for task in range(1,6):
    code(f"""for p in sorted((ROOT/'evidence/task{task}').glob('*.png')):
    print(p.name)
    display(Image(filename=str(p)))""")
book=nb.v4.new_notebook(cells=cells)
NotebookClient(book,timeout=300,kernel_name="python3").execute()
nb.validate(book)
nb.write(book,out/"NLP_Assignment1_PS1.ipynb")
