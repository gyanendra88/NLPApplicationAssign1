from nist_qa.retrieval.hybrid import fuse


def test_rrf(hit):
    out = fuse([hit, hit], [hit], 5)
    assert len(out) == 1 and out[0].score == 2 / 61
