from pathlib import Path

import nbformat as nb
from nbformat.v4 import new_markdown_cell as md

root = Path(__file__).resolve().parents[1]
folder = root / "notebooks"
dest = folder / "NLP_Assignment1_PS1.ipynb"
if dest.exists() and any(
    c.get("execution_count") is not None for c in nb.read(dest, 4).cells
):
    raise SystemExit("Archive executed notebook before rebuilding")
cells = [
    md(
        "# Evidence-grounded NIST QA - Assignment 1 PS1\nGroup and students pending private entry. Compare direct, retrieval and verified QA on eight publications."
    ),
    md((root / "docs/architecture.md").read_text(encoding="utf8")),
]
for i in range(6):
    (source,) = folder.glob(f"0{i}_*.ipynb")
    for c in nb.read(source, 4).cells:
        if c.cell_type == "code":
            c.outputs = []
            c.execution_count = None
        cells.append(c)
cells.append(
    md(
        "## Comparative findings, limitations and conclusion\nPending all five tasks. Add confirmed contribution table and review embedded Remote Lab evidence before export.\n\n"
        + (root / "docs/references.md").read_text(encoding="utf8")
    )
)
book = nb.v4.new_notebook(cells=cells)
nb.validate(book)
nb.write(book, dest)
