import json
import re

import numpy as np
from rank_bm25 import BM25Okapi

from ..config import CH, P, check, digest, read, rows, save
from .base import metadata, ranked, validate


def tokenize(text):
    return re.findall(r"[\w]+(?:[.-]\w+)*", text.casefold())


def build_sparse_index(chunks):
    path = P["sparse_index"]
    tokens = [tokenize(c["text"]) for c in chunks]
    save(path / "tokens.json", tokens)
    save(path / "index_metadata.json", metadata(chunks) | {"hash": digest(tokens)})


class Sparse:
    def __init__(self, chunks, tokens):
        self.chunks = chunks
        self.index = BM25Okapi(tokens)

    def search(self, query, top_k=5, filters=None):
        scores = self.index.get_scores(tokenize(query))
        return ranked(
            self.chunks,
            (
                (i, scores[i])
                for i in np.argsort(-scores, kind="stable")
                if scores[i] > 0
            ),
            "sparse",
            top_k,
            filters,
        )


def load_sparse_index(index_path=P["sparse_index"]):
    meta = validate(index_path)
    tokens = json.loads(read(index_path / "tokens.json"))
    check(digest(tokens) == meta["hash"], "Sparse index mismatch")
    return Sparse(rows(CH), tokens)


def sparse_search(query, top_k=5, filters=None):
    return load_sparse_index().search(query, top_k, filters)
