import pytest

from nist_qa.corpus.clean import clean
from nist_qa.corpus.inventory import inspect_pdf


def test_invalid(tmp_path):
    path = tmp_path / "error.pdf"
    path.write_bytes(b"<html>")
    with pytest.raises(ValueError):
        inspect_pdf(path)


def test_clean():
    assert clean("head\nAC-2   not IA-2\n42", {"head"}) == "AC-2 not IA-2"
