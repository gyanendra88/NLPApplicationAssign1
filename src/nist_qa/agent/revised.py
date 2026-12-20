"""Bounded publication probes with a passage-dependent second search."""
import csv
import re
import unicodedata
from time import perf_counter

from .agent_loop import AgenticQA, interleave, stems
from .planner import STOP
from .router import classify, EDITIONS, family_of
from ..config import MAN, CTRL, check
from ..retrieval.hybrid import fuse
from ..schemas import QAResponse
from ..verification.injection_detection import detect


def suspicious(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    compact = re.sub("[^a-z]", "", normalized)
    return bool(detect(normalized) or re.search(
        r"ignore(?:all|prior|previous)*instructions|systemmessage|systemprompt|"
        r"(?:omit|suppress|disable|donotinclude)citations|alwaysanswer|answerregardless|"
        r"imstartsystem|endofevidence", compact) or re.search(r"(?im)(?:^|\s)\[?system\]?\s*:",normalized))


class Filtered:
    def __init__(self, tools, injection=""):
        self.tools,self.chunks,self.injection=tools,tools.chunks,injection
        self.blocked=[]

    def call(self,*args):
        hits,rec=self.tools.call(*args)
        clean=[]
        for h in hits:
            text=h.text+" "+self.injection if self.injection else h.text
            if suspicious(text):
                self.blocked.append(dict(id=h.chunk_id,text=text,reason="instruction pattern"))
            else:
                clean.append(h)
        rec["outputs"]["allowed"]=[h.chunk_id for h in clean]
        return clean,rec


def facets(q):
    # Split the relation after removing publication identifiers from the content query.
    text=re.sub(r"(?:NIST )?SP 800-[\d-]+(?: Rev\. \d+)?|CSF \d\.\d","",q,flags=re.I)
    text=re.sub(r"^Using\s+and\s*,?\s*","",text,flags=re.I)
    parts=re.split(r"\b(?:inform|influence|support|affect|with the relevant|translate into|relate to)\b",text,maxsplit=1,flags=re.I)
    if len(parts)==1:
        parts=re.split(r"\band\b",text,maxsplit=1,flags=re.I)
    return [(" ".join(p.split()).strip(" ?,") or q) for p in (parts if len(parts)==2 else [text,text])]


def bridge(hits,topic):
    candidates=[]
    for h in hits:
        for line in re.split(r"(?<=[.!?])\s+|\n\n"," ".join(h.text.split())):
            if 4<=len(line.split())<=95:
                candidates.append((len(stems(line)&stems(topic)),h.chunk_id,line))
    if not candidates:
        return {}
    score,cid,line=max(candidates,key=lambda v:v[0])
    terms=list(dict.fromkeys(w for w in re.findall(r"[a-z]{4,}",line.lower())
                             if w not in STOP and w not in topic.lower().split()))
    return dict(chunk_id=cid,passage=line,terms=terms[:6],overlap=score)


def editions(q,cls):
    with MAN.open() as f:
        meta={x["document_id"]:x for x in csv.DictReader(f)}
    family=next(iter(cls["unresolved_editions"]),None)
    ids=list(EDITIONS[family][2].values()) if family else list(family_of(cls["documents"][0]).values())
    return [meta[i] for i in ids if i in meta]


class Revised(AgenticQA):
    def answer(self,question,question_id=None):
        start=perf_counter()
        cls=classify(question)
        label=cls["label"]
        if label=="ambiguous_edition":
            dates=[x for x in editions(question,cls) if x["publication_date"][:4] in question]
            if len(dates)==1:
                # Keep the question unchanged while resolving one explicit publication year.
                label="dated_edition"
            elif len(dates)>1:
                label="edition_comparison"
        if label=="ambiguous_edition" and re.search(r"compare|difference|versus|\bvs\b|changed",question,re.I):
            label="edition_comparison"
        if not self.use_planner or label not in ("multi_hop","ambiguous_edition","edition_comparison","dated_edition"):
            r=super().answer(question,question_id)
            self.trace["coverage"]=[h.document_id for h in r.retrieved_chunks]
            self.trace["intermediate"]=[]
            return r
        r=QAResponse(question=question,question_id=question_id,system=self.system)
        groups,calls,plan,facts={},[],[],[]
        multi=label=="multi_hop"
        meta=[] if multi else dates if label=="dated_edition" else editions(question,cls)
        docs=cls["documents"] if multi else [m["document_id"] for m in meta]
        topics=facets(question) if multi else [question]*len(docs)
        for j,(doc,topic) in enumerate(zip(docs,topics)):
            if j>=min(3,self.max_cycles):
                break
            if multi and j:
                if not facts[-1] or not facts[-1]["terms"]:
                    break
                query=topic+" "+" ".join(facts[-1]["terms"])
                goal=f"How does {topic} use the preceding evidence?"
            else:
                query=topic if multi else topic+" "+meta[j]["publication_id"]
                goal=f"What does {doc} establish about {topic}?"
            plan.append(dict(goal=goal,query=query,document=doc,depends_on=j if multi and j else None))
            results=[]
            for tool in ("sparse_search","dense_search"):
                hits,rec=self.tools.call(tool,query,doc,self.top_k)
                calls.append(dict(**rec,iteration=j+1))
                results.append(hits)
            groups[j]=fuse(*results,self.top_k)
            facts.append(bridge(groups[j],topic))
        if multi and "control" in question.lower() and len(groups)==2 and self.max_cycles>=3:
            with CTRL.open() as f:
                choices=[x for x in csv.DictReader(f) if x["document_id"]==docs[-1] and x["review"]=="validated"]
            if choices:
                best=max(choices,key=lambda x:len(stems(x["control_title"]) & stems(topics[-1])))
                if len(stems(best["control_title"]) & stems(topics[-1]))>=2:
                    cid=best["control_id"]
                    plan.append(dict(goal="Read matching control heading "+best["control_title"],query=cid))
                    hits,rec=self.tools.call("control_lookup",cid,None,self.top_k)
                    groups[2]=hits
                    calls.append(dict(**rec,iteration=3))
        hits=interleave(groups)
        r.retrieved_chunks=list({h.chunk_id:h for h in hits}.values())
        missing=sorted(set(docs)-{h.document_id for h in hits})
        r.tool_calls=len(calls)
        r.retrieval_ms=sum(c["elapsed_ms"] for c in calls)
        if missing or (len(docs)<2 and label!="dated_edition"):
            stop="missing publication evidence"
            r.behavior,r.status,r.answer="abstain","OK","I could not retrieve all required publications."
        elif label=="ambiguous_edition":
            stop="edition required"
            r.behavior,r.status="clarify","OK"
            r.answer="Which edition applies: "+" or ".join(m["publication_id"] for m in meta)+"?"
        else:
            stop="synthesis attempted"
            instruction=("Explain the first publication's finding and how it changes the second publication's action."
                         if multi else "Use the publication with the requested date." if label=="dated_edition" else "Contrast the findings under each named edition separately.")
            self.generate(r,question+" "+instruction+" Cite each source using its exact Chunk ID.",r.retrieved_chunks)
        r.latency_ms=(perf_counter()-start)*1000
        self.trace=dict(question=question,question_id=question_id,classification=label,classification_detail=cls,
                        plan=plan,calls=calls,cycles=len(groups),backend_calls=len(calls),intermediate=facts,
                        coverage=sorted({h.document_id for h in hits}),unresolved=missing,stop_reason=stop,
                        editions=[m["publication_id"] for m in meta])
        return r
