from ..config import ROOT, read


def messages(question, context=None):
    name = "direct" if context is None else "rag"
    template = read(ROOT / f"prompts/{name}_qa.txt").strip()
    return [
        {"role": "system", "content": template},
        {
            "role": "user",
            "content": question
            if context is None
            else f"Retrieved Evidence:\n{context}\nQuestion: {question}\n"
            "Use exact Chunk IDs from the evidence. Return only this JSON format:\n"
            + template.splitlines()[-1],
        },
    ]
