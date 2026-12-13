from nist_qa.retrieval.sparse import Sparse, tokenize


def test_control(hit):
    records = [
        hit.model_dump(exclude={"score", "rank", "retrieval_method"})
        | {"chunk_id": str(i)}
        for i in range(3)
    ]
    engine = Sparse(records, [tokenize(x) for x in ["AC-2", "IA-2", "IR-4"]])
    assert engine.search("ac-2")[0].chunk_id == "0"
    assert not engine.search("AC-2", filters={"revision": "1"})
