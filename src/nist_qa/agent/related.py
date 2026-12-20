"""Supplemental, deterministic two-hop query over related control references."""
import re
from time import perf_counter
from .router import CONTROL


def related(question,tools):
    start=perf_counter()
    ids=CONTROL.findall(question)
    if len(ids)!=1 or not re.search("first related control",question,re.I):
        raise ValueError("Expected one control and a first related control request")
    source=ids[0]
    hits,first=tools.call("control_lookup",source,None,30)
    calls=[first]
    if first["outputs"]["error"]:
        # Unreviewed catalog row. Search only original indexed publication text.
        from ..schemas import EvidenceChunk
        from .revised import suspicious
        hits=[EvidenceChunk(**h) for h in tools.chunks if h["document_id"]=="DOC05"
              and h["section_id"]==source and not suspicious(h["text"])]
        probe=dict(tool="exact section scan",inputs={"section_id":source},
                   outputs={"hits":[h.chunk_id for h in hits],"score":"exact section","error":""})
        calls.append(probe)
    trace=dict(question=question,classification="related control",reason="one identifier and ordered relation",
               plan=["Read the first related identifier","Look up its heading"],calls=calls,
               answer="No verified connection.",citations=[],stop="missing relation")
    for h in hits:
        m=re.search(r"Related Controls:\s*([A-Z]{2}-\d+)\b",h.text)
        if h.section_id!=source or not m:
            continue
        target=m[1]
        trace["intermediate"]=dict(reference=m[0],id=h.chunk_id)
        linked,second=tools.call("control_lookup",target,None,30)
        trace["calls"].append(second)
        if second["outputs"]["error"] and len(calls)<3:
            linked,probe=tools.call("sparse_search",target,"DOC05",100)
            trace["calls"].append(probe)
        for other in linked:
            heading=re.search(r"^"+re.escape(target)+r"\s+([A-Z][A-Z -]+)$",other.text,re.M)
            if other.section_id==target and heading:
                trace.update(answer=f"{source} lists {target} first. Its heading is {heading[1].strip()}.",
                             citations=[h.chunk_id,other.chunk_id],evidence=[m[0],heading[0]],stop="joined on identifier")
                break
        break
    trace.update(cycles=len(trace["calls"]),backend_calls=len(trace["calls"]),latency_ms=(perf_counter()-start)*1000)
    return trace
