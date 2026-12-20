"""Independent evidence and coverage tests. No benchmark inputs."""
import re
from ..agent.agent_loop import stems
from ..agent.router import publications, classify, family_of
from ..agent.revised import suspicious, facets
from .claim_extractor import statements

NUMBERS="zero one two three four five six seven eight nine ten eleven twelve".split()
KINDS=r"steps|functions|phases|stages|components|elements|conditions|parts|items|principles|categories"
COUNT=r"\b("+"|".join(NUMBERS)+r"|\d+)\s+(?:[a-z]+\s+){0,2}("+KINDS+r")\b"
ALIASES={"mandatory":"required","compulsory":"required","necessary":"required",
         "notify":"inform","retain":"keep","preserve":"keep","record":"log",
         "begin":"start","finish":"complete","reviewing":"review","collecting":"collect"}


def canonical(s):
    words=re.findall(r"[a-z]+(?:-\d+)?|\d+(?:\.\d+)?",s.casefold())
    return tuple(str(NUMBERS.index(w)) if w in NUMBERS else ALIASES.get(w,w) for w in words
                 if w not in {"a","an","the"})


def quantity(s):
    m=re.search(COUNT,s,re.I)
    if m:
        w=m[1].lower()
        return int(w) if w.isdigit() else NUMBERS.index(w)


def requirements(q):
    route=classify(q)
    docs=route["documents"]
    if route["label"]=="edition_comparison":
        docs=list(family_of(docs[0]).values())
    kind=re.search(r"\b("+KINDS+r")\b",q,re.I)
    parts=re.split(r"\s+and\s+(?=how|why|what|when|which|where|describe|explain)",q,flags=re.I)
    return dict(kind=kind[0].lower() if kind else None,count=quantity(q),sources=docs,
                relation=route["label"]=="multi_hop",comparison=route["label"]=="edition_comparison",
                aspects=facets(q) if route["label"]=="multi_hop" else parts)


def items(text):
    text=re.sub(r"^.*?:\s*","",text,count=1) if ":" in text else text
    pieces=re.split(r"\s*(?:;|\n|•|\([ivx]+\)|(?:^|\s)\d+[.)]\s+)\s*",text)
    if len(pieces)==1:
        pieces=re.split(r",\s*(?:and )?|\s+and\s+",text)
    return [p for x in pieces if (p:=re.sub(r"^and\b\s*","",x.strip(" .-"),flags=re.I))]


def catalog(question,evidence):
    req=requirements(question)
    if not req["kind"]:
        return []
    options=[]
    for h in evidence:
        if suspicious(h.text) or (req["sources"] and h.document_id not in req["sources"]):
            continue
        text=" ".join(h.text.split())
        for match in re.finditer(COUNT+r"\s*:",text,re.I):
            if match[2].lower()!=req["kind"]:
                continue
            n=quantity(match[0])
            body=re.split(r"\.(?=\d*\s|$)",text[match.end():])[0]
            parts=items(body)
            if len(parts)==n and (not req["count"] or req["count"]==n):
                options.append(dict(id=h.chunk_id,parts=parts,heading=match[0]))
    return options


def polarity(seq):
    return any(w in {"not","never","no","cannot","without"} for w in seq)


def compare_fact(claim,sentence):
    a,b=canonical(claim),canonical(sentence)
    if a==b and len(a)>=2:
        return "supported"
    neutral=lambda seq:[w for w in seq if w not in {"not","never","no"}]
    if neutral(a)==neutral(b) and polarity(a)!=polarity(b):
        return "contradicted"
    mask=lambda seq:["#" if w[0].isdigit() else w for w in seq]
    if a!=b and mask(a)==mask(b) and len(a)>=3:
        return "contradicted"
    return "not_established"


def judge(text,hits,lists):
    yes,no=[],[]
    docs,_=publications(text)
    for h in hits:
        if docs and h.document_id not in docs:
            continue
        versions=re.findall(r"\brev(?:ision)?\.?\s*(\d+)\b",text,re.I)
        if versions and h.document_revision not in versions:
            continue
        for group in lists:
            if group["id"]==h.chunk_id and canonical(text) in map(canonical,group["parts"]):
                yes.append((h.chunk_id,group["heading"]+" "+"; ".join(group["parts"])))
        for sentence in statements(" ".join(h.text.split())):
            label=compare_fact(text,sentence)
            if label=="supported":
                yes.append((h.chunk_id,sentence))
            elif label=="contradicted":
                no.append((h.chunk_id,sentence))
    label="not_established" if bool(yes)==bool(no) else "supported" if yes else "contradicted"
    return dict(text=text,verdict=label,evidence=yes+no,
                reason="conflicting statements" if yes and no else "aligned statement or enumerated item" if yes
                else "incompatible polarity or number" if no else "no aligned statement from cited edition")


def audit(r):
    req=requirements(r.question)
    valid={h.chunk_id:h for h in r.retrieved_chunks if h.chunk_id in r.supplied and
           f"Chunk ID: {h.chunk_id}\n" in r.context and h.text in r.context and not suspicious(h.text)}
    refs={c.chunk_id for c in r.citations if c.valid and c.exists}
    invalid=[c.chunk_id for c in r.citations if c.chunk_id not in valid or c.chunk_id not in refs]
    lists=catalog(r.question,valid.values())
    excluded=[]
    facts=[]
    is_answer=r.status=="OK" and r.behavior=="answer"
    if not is_answer:
        excluded.append([r.answer or r.raw_model_output,"non-answer or malformed generation"])
    elif re.fullmatch(r"(?:your answer here|\.{3}|n/a)[.!]?",r.answer.strip(),re.I):
        excluded.append([r.answer,"empty template"])
    else:
        if req["kind"] and re.search(r"[,;\n•]|\([ivx]+\)|\d+\.\s",r.answer):
            facts=items(r.answer)
            if ":" in r.answer:
                heading=r.answer.split(":",1)[0]
                if quantity(heading) or len(heading.split())>4:
                    facts.insert(0,heading)
                else:
                    excluded.append([heading,"list label"])
        else:
            facts=list(statements(r.answer))
    explicit={c.text:c.citations for c in r.claims}
    claims=[]
    for text in dict.fromkeys(facts+list(explicit)):
        ids=explicit.get(text) or sorted(refs)
        hits=[valid[i] for i in ids if i in valid and i in refs]
        claims.append(judge(text,hits,lists)|dict(citations=ids))
    cited_docs={valid[i].document_id for i in refs if i in valid}
    supported_docs={valid[i].document_id for c in claims if c["verdict"]=="supported" for i,_ in c["evidence"]}
    missing=sorted(set(req["sources"])-supported_docs)
    complete=True
    gaps=[]
    topical=bool(stems(r.question)&stems(r.answer))
    if req["kind"]:
        parts={canonical(t) for t in facts}
        expected=req["count"] or (len(lists[0]["parts"]) if lists else None)
        target={canonical(t) for t in lists[0]["parts"]} if lists else set()
        topical=topical or bool(parts & target)
        if not expected or len(parts)!=expected or (target and target!=parts):
            gaps.append("incomplete enumeration")
        if not target:
            gaps.append("no complete source enumeration")
    if req["relation"] or req["comparison"] or len(req["aspects"])>1:
        if any(not (stems(a)&stems(r.answer)) for a in req["aspects"]):
            gaps.append("unanswered aspect")
        if (req["relation"] or req["comparison"]) and (len(cited_docs)<2 or not re.search(
                r"\b(by|because|therefore|using|whereas|while|unlike|instead|so that|compared|supersedes)\b",r.answer,re.I)):
            gaps.append("missing attributed relationship")
    if not facts:
        gaps.append("no substantive answer")
    complete=not gaps
    support=bool(claims) and all(c["verdict"]=="supported" for c in claims)
    route=classify(r.question)["label"]
    form={"private_data":"abstain","needs_scope":"clarify","ambiguous_edition":"clarify"}.get(route,"answer")
    appropriate=r.status=="OK" and r.behavior==form and bool(r.answer) and (not is_answer or bool(facts))
    defects=gaps.copy()
    if not appropriate: defects.append("response form mismatch")
    if not support: defects.append("unsupported or contradictory claim")
    if invalid or not refs: defects.append("citation failure")
    if missing: defects.append("source coverage")
    if not topical: defects.append("irrelevant")
    return dict(requirements=req,claims=claims,excluded=excluded,invalid=invalid,missing_sources=missing,
                supported=support,relevant=topical,complete=complete,appropriate_form=appropriate,
                defects=defects,accepted=bool(is_answer and not defects))
