import hashlib
import json
import logging
import os

import yaml

from .paths import ROOT


def read(p):
    return p.read_text(encoding="utf8")


def config(name):
    return yaml.safe_load(read(ROOT / f"configs/{name}.yaml"))


C = config("default")
for key, value in config(os.getenv("NIST_PROFILE", "cpu")).items():
    C[key].update(value)
P = {k: ROOT / v for k, v in C["paths"].items()}
T1 = P["outputs"] / "task1"
T2 = P["outputs"] / "task2"
T3 = P["outputs"] / "task3"
T4 = P["outputs"] / "task4"
T5 = P["outputs"] / "task5"
CH = P["processed_data"] / "chunks/chunks.jsonl"
CTRL = ROOT / "data/structured/controls/nist_controls.csv"
MAN = ROOT / "data/metadata/manifest.csv"


def digest(x):
    return hashlib.sha256(
        x
        if isinstance(x, bytes)
        else json.dumps(x, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def save(p, x, lines=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(
        "".join(json.dumps(v, allow_nan=False) + "\n" for v in x)
        if lines
        else json.dumps(x, indent=2, allow_nan=False),
        encoding="utf8",
    )
    tmp.replace(p)


def rows(p):
    return [json.loads(x) for x in read(p).splitlines()]


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def guard():
    logging.basicConfig(level=logging.INFO)
    check(
        os.getenv("NIST_REMOTE_LAB") == "1",
        "Confirm designated Remote Lab before execution",
    )


PREPARATION = P["processed_data"] / "preparation.json"


def preparation_stamp(documents):
    """Bind emitted chunks to source bytes, metadata and parser implementation."""
    return {
        "source": digest([d["sha256"] for d in documents]),
        "metadata": digest(config("corpus_sources")),
        "chunking": C["chunking"],
        "encoder": C["embedding"]["model_name"],
        "chunks": digest(CH.read_bytes()),
        "parsers": {
            p.name: digest(read(p)) for p in (ROOT / "src/nist_qa/corpus").glob("*.py")
        },
    }
