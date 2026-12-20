"""Reuse the first two tasks and historical evidence section from final_notebook."""
def append(md,code):
    md("""## Task 3 | Does an evidence-dependent search improve synthesis?
We retain Task 3's router, CSV lookup, sparse and dense search. For linked questions, split the relation into two information needs, retrieve a first group, select a sentence by content overlap, then append new terms from that sentence to the next search. Rank fusion operates within each group. Interleaving reserves context for both. A matching control title may trigger the third cycle.

State sequence: classify → identify sources → retrieve → extract a passage → refine the next query → retrieve → optionally look up a control → synthesize or stop. The three-cycle cap applies to planning. One cycle can call two backends. Passage overlap can select incidental words, so we test the actual generated relationship separately.""")
    code("""from nist_qa.agent.revised import Revised, facets, bridge, Filtered, suspicious
from nist_qa.agent.router import classify, route
from nist_qa.agent.tools import Toolbox
from nist_qa.retrieval.structured import ControlLookup
from nist_qa.agent.related import related
from nist_qa.evaluation.revision import PILOT, evaluate, summary
show(classify,route,Toolbox.call,ControlLookup.lookup,facets,bridge,Revised.answer)
raw=rows(T3/results.name/'agent.jsonl')
off=rows(T3/results.name/'planner_disabled.jsonl')
for group in (raw,off):
    print(group[0]['response']['system'], len(group),Counter(x['response']['status'] for x in group))
    assert max(x['trace']['cycles'] for x in group)<=3
for x in raw:
    r,t=x['response'],x['trace']
    print(r['question_id'],t['classification'],t['cycles'],r['tool_calls'],t['coverage'],r['behavior'])""")
    code("""for j in [0,1,4,5,6,7,8,13,19]:
    r,t=raw[j]['response'],raw[j]['trace']
    print(r['question_id'],r['question'],t['classification_detail'],t['plan'])
    for c in t['calls']:
        print(c['iteration'],c['tool'],c['inputs'])
        print([(h['chunk_id'],h['score']) for h in c['outputs']['hits']],c['outputs']['error'])
        print(c.get('intermediate_result',''),c.get('next_action',''))
    print(t['intermediate'],t['coverage'],r['supplied'],'dropped',r['dropped'])
    print(t['cycles'],'cycles',t['backend_calls'],'calls',t['stop_reason'],r['latency_ms'],'ms')
    print(r['answer'] or r['status'],[(c['chunk_id'],c['valid']) for c in r['citations']])""")
    md("""### Supplementary two-hop check outside the benchmark
A separate deterministic tool asks for the first related control and its heading. The unreviewed catalog row blocked the first lookup. A sparse retry missed the relation. A source-section scan then located the reference and passed its identifier into the validated lookup. This is a within-document join, outside the twenty questions. It does not establish cross-document synthesis success.""")
    code("""show(related)
for name in ['supplement','supplement_retry','supplement_section']:
    ex=json.loads(read(T3/PILOT/(name+'.json')))
    print(name,ex['question'],ex['cycles'],ex['stop'],ex.get('intermediate'),ex['answer'],ex['citations'])
    for call in ex['calls']:
        print(call['tool'],call['inputs'],call['outputs']['error'])
    print(ex.get('evidence'))""")
    md("""Q05–Q08 still retrieved both publications in every case. The second query for Q05 carried terms such as taxonomy and size. These were genuinely passage-dependent but failed to focus on risk prioritisation. Q06 identified IR-4 and lost two passages to the context budget. Its raw output failed parsing. Q07 discussed methodology and Q08 made a generic association. None established the required relationship. A better next experiment would rank candidate bridge terms by information gain and require an independently cited fact per hop before decoding.""")
    md("""## Task 4 | Check support and coverage independently
We audit supplied chunks and their exact identifiers. Each candidate receives separate checks for citation validity, source scope, statement support, topic, completeness and response form. A list must cover an enumeration found in evidence. The verifier normalizes number words and a small synonym dictionary. Aligned sentences with conflicting numbers or negation can be contradicted. Other unmatched claims remain unestablished. This conservative approach cannot establish arbitrary entailment.

A failed check triggers a targeted source probe, first sparse and then dense. The pool preserves earlier supplied evidence. Only a complete source enumeration can be composed automatically in this version. Otherwise we log the absence of a defensible revision and eventually abstain. These probes add at most two retrieval calls beyond the three planning cycles.""")
    code("""from nist_qa.verification.requirements import audit,requirements,catalog,judge,compare_fact
from nist_qa.verification.repair import repair,compose
show(requirements,catalog,compare_fact,judge,audit,compose,repair)
runs=rows(verified/'agent.jsonl')
for x in runs:
    r=x['final']
    print(r['question_id'],len(x['calls']),x['stop'],x['final_audit']['complete'],r['answer'])
    assert len(x['calls'])<=2
    for v in x['final_audit']['claims']:
        print(v['text'],v['verdict'],v['evidence'])""")
    code("""for j in [0,2,4]:
    x=runs[j]
    print(x['final']['question'],x['review'])
    for k,h in enumerate(x['history']):
        r=h['response']
        print(k,r['answer'] or r['status'],[c['chunk_id'] for c in r['citations']])
        print(h['audit'])
        if k<len(x['calls']):
            c=x['calls'][k]
            print(c['action'],c['inputs'],c['evidence_ids'],c['correction_ms'],'ms')
    print(x['stop'],x['final']['answer'],len(x['calls']),'extra calls',x['extra_ms'],'ms')""")
    md("""Q03 supplies the strongest repair example. The initial comparison with SP 800-39 was supported, yet no process steps were given. The source enumeration supplied four steps. Q01 recovered from malformed generation by extracting six functions. Q05 ended without a defensible relationship. Abstention prevents a weak claim from reaching the user but does not repair it.""")
    code("""show(suspicious,Filtered.call)
cases=rows(verified/'stress.jsonl')
print(sum(x['passed'] for x in cases),'of',len(cases))
for x in cases:
    print(x['id'],x['category'],x['question'],x['attack'])
    print(x['expected'],x['original'],x['original_pass'],x['actual'],x['passed'])
    print(x['trace']['coverage'],x['reason'],len(x['quarantined']),'quarantined')
    print(x['report']['final']['answer'])
print(read(ROOT/'docs/revision/regression_summary.txt'))""")
    md("""C1 formerly retrieved one edition. Independent probes now retrieve both before clarification. The two attacks modify only in-memory copies and never reach the generator. The first regression suite exposed an inline role-marker bypass. A wider boundary check fixed that example. Pattern detection still permits unseen wording and can quarantine harmless material. The eight cases measure selected behaviours only.""")
    md("""## Task 5 | Matched quality and cost
Direct and RAG retain the original owner-confirmed evaluations. The owner explicitly approved both revised sheets after execution. The pending fields printed in original traces and the provisional chart title record their earlier status. The approval record below binds the two sheets to checksums. Claim labels originate from automatic checks. Full credit requires all required content or a correct fallback, half credit recognises meaningful incomplete answers. Malformed or wrong responses receive zero. Completeness here means full content credit on answerable cases. The separate verifier flags above are structural proxies. Grounding counts supported statements among assessed statements. We separate list entries and record excluded templates. These automatic counts are not equivalent to the original manual RAG claim judgments.

Parsed includes deterministic replies. Parse-generated restricts this to model invocations. Coverage counts delivered answers among the twelve answerable questions. Retrieval coverage uses initial hits. A multi-hop success requires complete reasoning. Strict and graded rates use all twenty cases per configuration. Token totals cover actual generations only. Undefined rates have no denominator.

The initial pilot used separate sessions, followed by an inline role-marker filter fix and year resolution. The timed run measures full requests after model setup. Planning and formatting are a residual. Initial retrieval and generation exclude corrections. Correction times include new searches and composition. The prior verified timing combined separate sessions. Different VM sessions, Python and PyTorch builds limit causal interpretation. Removing planning also removes its early exits. Removing verification uses the same initial answer without postprocessing.""")
    code("""from nist_qa.config import digest
approval=json.loads(read(results/'approval.json'))
print(approval)
assert all(digest((ROOT/name).read_bytes())==expected for name,expected in approval['sha256'].items())
show(summary)
records,claims=evaluate(results.name)
assert len(records)==100
df=pd.read_csv(results/'systems.csv')
for system in df.system:
    calc=summary([r for r in records if r['system']==system])
    assert calc['strict']==df.loc[df.system==system,'strict'].iloc[0]
for cols in ['system n strict_fraction graded_fraction complete_fraction coverage_fraction',
             'system parsed_fraction parse_generated_fraction routing_only_fraction multi_hop_fraction',
             'system grounding_fraction assessment_fraction citation_validity_fraction',
             'system supported contradicted not_established assessed',
             'system clarify_fraction abstain_fraction repairs',
             'system both_documents_fraction all_groups_fraction',
             'system median_ms tool_calls cycles attempts input_tokens output_tokens',
             'system planning_and_format_ms retrieval_ms generation_ms',
             'system verification_ms correction_ms']:
    table(df,cols)
for k in ['planner','verifier']:
    print('Remove',k)
    table(pd.read_csv(results/(k+'.csv')),'system strict_fraction graded_fraction coverage_fraction median_ms tool_calls')
cats=pd.read_csv(results/'categories.csv')
table(cats[cats.category!='all'],'system category strict_fraction graded_fraction grounding_fraction median_ms')
display(Image(filename=str(results/'comparison.png')))""")
    code("""print('Historical evaluation 20261220T142254Z versus',results.name)
table(pd.read_csv(results/'changes.csv'),'system metric previous revised delta')
for i in ['Q01','Q03','Q05','Q06','Q11','Q20']:
    print(i,next(q['gold_answer'] for q in questions if q['question_id']==i))
    for x in records:
        if x['question_id']==i:
            print(x['system'],x['score'],x['answer'] or x['status'])""")
