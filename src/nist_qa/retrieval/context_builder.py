def build_context(retrieval_results, tokenizer, max_context_tokens):
    context = ""
    included = []
    dropped = []
    for c in retrieval_results:
        block = f"""[BEGIN EVIDENCE]
Chunk ID: {c.chunk_id}
Document ID: {c.document_id}
Publication: {c.title}
Revision: {c.document_revision}
Status: {c.document_status}
Section: {c.section_id} {c.section_title}
Pages: {c.page_start}-{c.page_end}
{c.text}
[END EVIDENCE]
"""
        if (
            c.chunk_id in included
            or len(tokenizer.encode(context + block, add_special_tokens=False))
            > max_context_tokens
        ):
            dropped.append(c.chunk_id)
        else:
            included.append(c.chunk_id)
            context += block
    return context, included, dropped
