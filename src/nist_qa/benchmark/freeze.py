import json

from ..config import P, check, digest, read, save
from ..retrieval.base import fingerprint
from .loader import sheet
from .validation import validate

FILE = P["benchmark"].with_name("benchmark_manifest.json")


def frozen(create=False):
    data = validate()
    expected = {
        "version": "1.0",
        "benchmark": digest(data),
        "corpus": fingerprint(),
        "status": "FROZEN",
    }
    current = json.loads(read(FILE))
    if create and current["status"] == "NOT_RUN":
        sheet(data)
        save(FILE, expected)
    else:
        check(current == expected, "Unfrozen or changed benchmark/corpus")
    return data, expected
