import re

from ..config import C, check, digest
from ..schemas import EvidenceChunk


def windows(text, tok, limit, overlap):
    capacity = limit - tok.num_special_tokens_to_add(pair=False)
    check(0 <= overlap < capacity, "Invalid overlap")
    offsets = tok(text, add_special_tokens=False, return_offsets_mapping=True)[
        "offset_mapping"
    ]
    i = 0
    while i < len(offsets):
        end = min(len(offsets), i + capacity)
        if end < len(offsets):
            for j in range(end, i + max(overlap, capacity * 2 // 3), -1):
                if re.search(
                    r"[.!?]\s|\n", text[offsets[j - 1][1] - 1 : offsets[j][0]]
                ):
                    end = j
                    break
        while end > i:
            part = text[offsets[i][0] : offsets[end - 1][1]]
            size = len(tok.encode(part))
            if size <= limit:
                break
            end -= 1
        check(end > i, "Cannot fit one token")
        yield part, size
        if end == len(offsets):
            break
        i = max(i + 1, end - overlap)


def chunks(parts, doc, tok):
    count = 0
    for s in parts:
        for text, size in windows(
            s["text"],
            tok,
            C["chunking"]["chunk_size_tokens"],
            C["chunking"]["overlap_tokens"],
        ):
            count += 1
            yield EvidenceChunk(
                **(
                    s
                    | dict(
                        chunk_id=f"{doc['document_id']}_P{s['page_start']:04}_C{count:03}",
                        text=text,
                        token_count=size,
                        content_hash=digest(text),
                        document_revision=doc["revision"],
                        **{
                            k: doc[k]
                            for k in [
                                "title",
                                "publication_id",
                                "document_status",
                                "source_url",
                            ]
                        },
                    )
                )
            ).model_dump()
