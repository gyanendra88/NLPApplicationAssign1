"""Audit the rendered answer even if the generator omitted its claims."""
import re
from ..schemas import Claim, QAResponse


def statements(text):
    boundary = r"(?<!Rev\.)(?<!Sec\.)(?<!e\.g\.)(?<!i\.e\.)(?<=[.!?])\s+|[;\n]+|,?\s+(?:but|and)\s+(?=[\w-]+\s+(?:is|are|must|requires?)\b)"
    for part in re.split(boundary, text, flags=re.I):
        part = re.sub(r"^\s*(?:[-•]|\d+[.)])\s+", "", part).strip()
        if part:
            yield part


def extract(response: QAResponse) -> list[Claim]:
    if response.behavior != "answer" or response.status != "OK":
        return []
    ids = [c.chunk_id for c in response.citations]
    facts = {}
    for text in statements(response.answer):
        facts[text] = ids
    for claim in response.claims:
        for text in statements(claim.text):
            facts[text] = claim.citations or ids
    return [Claim(text=text, citations=refs) for text, refs in facts.items()]
