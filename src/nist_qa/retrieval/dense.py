import json
from functools import lru_cache
from time import perf_counter

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from ..config import CH, ROOT, T1, C, P, check, digest, read, rows, save
from .base import metadata, ranked, validate


@lru_cache
def encoder():
    e = C["embedding"]
    return SentenceTransformer(
        e["model_name"], cache_folder=str(P["model_cache"]), device=e["device"]
    )


def revision():
    return getattr(encoder()[0].auto_model.config, "_commit_hash", None)


def build_dense_index(chunks):
    path = P["dense_index"]
    meta = metadata(chunks)
    model = encoder()
    check(
        max(c["token_count"] for c in chunks) <= model.max_seq_length,
        "Encoder truncation",
    )
    t = perf_counter()
    vectors = model.encode(
        [c["text"] for c in chunks],
        batch_size=C["embedding"]["batch_size"],
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype("float32")
    mid = perf_counter()
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    end = perf_counter()
    np.save(ROOT / "artifacts/embeddings/chunk_embeddings.npy", vectors)
    file = path / "index.faiss"
    faiss.write_index(index, str(file))
    save(path / "chunk_mapping.json", [c["chunk_id"] for c in chunks])
    meta.update(
        dimension=index.d,
        revision=revision(),
        embedding_seconds=mid - t,
        index_seconds=end - mid,
        bytes=file.stat().st_size,
        index_hash=digest(file.read_bytes()),
    )
    save(path / "index_metadata.json", meta)
    save(T1 / "index_statistics.json", meta)
    print(meta)


def encode_query(query):
    return (
        encoder()
        .encode([query], normalize_embeddings=True, convert_to_numpy=True)
        .astype("float32")
    )


class Dense:
    def __init__(self, index, chunks):
        self.index, self.chunks = index, chunks

    def search(self, query, top_k=5, filters=None):
        self.vector = encode_query(query)
        scores, ids = self.index.search(self.vector, self.index.ntotal)
        return ranked(self.chunks, zip(ids[0], scores[0]), "dense", top_k, filters)


def load_dense_index(index_path=P["dense_index"]):
    meta = validate(index_path)
    chunks = rows(CH)
    file = index_path / "index.faiss"
    check(
        meta["index_hash"] == digest(file.read_bytes())
        and meta["revision"] == revision(),
        "Index or model mismatch",
    )
    check(
        json.loads(read(index_path / "chunk_mapping.json"))
        == [c["chunk_id"] for c in chunks],
        "Mapping changed",
    )
    idx = faiss.read_index(str(file))
    check(
        idx.ntotal == len(chunks) and idx.d == meta["dimension"], "Invalid dimensions"
    )
    return Dense(idx, chunks)


def dense_search(query, top_k=5, filters=None):
    return load_dense_index().search(query, top_k, filters)
