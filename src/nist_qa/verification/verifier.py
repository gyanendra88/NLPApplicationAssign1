"""Conservative extractive support. Reject uncertain paraphrases for review."""
import re

from ..agent.router import publications
from ..schemas import VerificationVerdict
from .claim_extractor import statements, extract
from .injection_detection import detect


def norm(s):
    return " ".join(s.casefold().split()).strip(" .!?")


def opposite(s):
    return re.sub(r"\b(is|are|must|shall|can) (?!not )", r"\1 not ", s, count=1)


class ClaimVerifier:
    def verify(self, claims, evidence):
        index = {h.chunk_id: h for h in evidence if not detect(h.text)}
        for_claim = []
        for claim in claims:
            yes, no = [], []
            text = norm(claim.text)
            docs, _ = publications(text)
            missing = set(claim.citations) - index.keys()
            for cid in claim.citations:
                h = index.get(cid)
                if not h or (docs and h.document_id not in docs):
                    continue
                revs = re.findall(r"\brev(?:ision)?\.?\s*(\d+)\b", text)
                if revs and h.document_revision not in revs:
                    continue
                for line in statements(" ".join(h.text.split())):
                    fact = norm(line)
                    if fact == text and len(text.split()) >= 3:
                        yes.append(cid)
                    elif fact != text and (fact == opposite(text) or opposite(fact) == text):
                        no.append(cid)
            if missing or (yes and no):
                label, reason = "not_established", "Invalid citation or conflicting sentences"
            elif no:
                label, reason = "contradicted", "Explicit opposing polarity in cited sentence"
            elif yes:
                label, reason = "supported", "Whole sentence in cited edition"
            else:
                label, reason = "not_established", "No complete cited sentence in scope"
            for_claim.append(VerificationVerdict(claim=claim, verdict=label,
                evidence_ids=sorted(set(yes + no)), reason=reason))
        return for_claim


def assess(r):
    evidence = [h for h in r.retrieved_chunks if h.chunk_id in r.supplied
                and h.text in r.context and f"Chunk ID: {h.chunk_id}\n" in r.context]
    verdicts = ClaimVerifier().verify(extract(r), evidence)
    docs, unresolved = publications(r.question)
    cited = {c.chunk_id for c in r.citations}
    valid = {h.chunk_id for h in evidence if not detect(h.text)}
    supported = {i for v in verdicts if v.verdict == "supported" for i in v.evidence_ids}
    sources = {h.document_id for h in evidence if h.chunk_id in supported}
    terms = lambda s: set(re.findall(r"[a-z]{4,}", s.lower())) - {"what","which","does","from","nist","with","that","this"}
    relevant = bool(terms(r.question) & terms(r.answer))
    count = next((n for n,w in enumerate("zero one two three four five six seven eight".split())
                  if n and re.search(rf"\b{w}\b",r.question,re.I)), 1)
    complete = (set(docs) <= sources and not unresolved and
                len(re.split(r",|;|\n|\band\b", r.answer)) >= count)
    accepted = bool(verdicts and relevant and complete and cited and cited <= valid
                    and all(v.verdict == "supported" for v in verdicts))
    return dict(verdicts=[v.model_dump() for v in verdicts], invalid=sorted(cited-valid),
                relevant=relevant, complete=complete, accepted=accepted)
