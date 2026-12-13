import re
import unicodedata
from collections import Counter


def margins(texts):
    counts = Counter()
    for t in texts:
        lines = t.strip().splitlines()
        counts.update({x.strip() for x in lines[:2] + lines[-2:]})
    return {
        x for x, n in counts.items() if n >= max(3, len(texts) * 0.4) and len(x) < 100
    }


def clean(text, repeated):
    lines = unicodedata.normalize("NFC", text).strip().splitlines()
    kept = []
    for i, x in enumerate(lines):
        x = " ".join(x.split())
        if (i < 2 or i >= len(lines) - 2) and (
            x in repeated or re.fullmatch(r"(?:Page )?\d+", x)
        ):
            continue
        kept.append(x)
    return re.sub(r"(?<=[a-z])\u00ad\n(?=[a-z])", "", "\n".join(kept)).strip()
