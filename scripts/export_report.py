import subprocess
import sys

import nbformat

from nist_qa.config import ROOT, check, config, guard

guard()
cfg = config("submission")
nb = ROOT / "notebooks/NLP_Assignment1_PS1.ipynb"
book = nbformat.read(nb, 4)
check(
    cfg["human_verified"]
    and all(
        c.execution_count is not None
        and not any(o.output_type == "error" for o in c.outputs)
        for c in book.cells
        if c.cell_type == "code"
    ),
    "Complete and verify notebook first",
)
subprocess.run(
    [
        sys.executable,
        "-m",
        "nbconvert",
        "--to",
        "pdf",
        "--output-dir",
        str(ROOT / "submission"),
        "--output",
        cfg["basename"],
        str(nb),
    ],
    check=True,
)
