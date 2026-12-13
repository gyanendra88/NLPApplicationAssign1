from nist_qa.config import CH, guard, rows
from nist_qa.retrieval.dense import build_dense_index
from nist_qa.retrieval.sparse import build_sparse_index

guard()
chunks = rows(CH)
build_sparse_index(chunks)
build_dense_index(chunks)
