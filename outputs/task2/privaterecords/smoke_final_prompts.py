from ..config import ROOT, read


def messages(question, context=None):
    name = "direct" if context is None else "rag"
    return [
        {"role": "system", "content": read(ROOT / f"prompts/{name}_qa.txt")},
        {
            "role": "user",
            "content": question
            if context is None
            else f"Retrieved Evidence:\n{context}\nQuestion: {question}\n"
            "Return only JSON. Use exact chunk IDs as strings in citations.",
        },
    ]
