"""Build and check the separate group5 submission without touching archived work."""
import base64
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path
import nbformat
import pymupdf as pdf
from PIL import Image
from nist_qa.config import ROOT,T5,guard,check,digest,read

guard()
run=sys.argv[1]
check(re.fullmatch(r"\d{8}T\d{6}Z",run),"Run ID")
upstream=json.loads(read(T5/run/"manifest.json"))["verification"]
dest=ROOT/"submission"/run
book="NLP_Assignment1_PS1.ipynb"
files={name:dest/name for name in [book,"group5.pdf"]}
patterns=[
    "src/nist_qa/**/*.py","requirements.txt","configs/*.yaml","prompts/*.txt",
    "scripts/run_task[45].py","scripts/show_final.py","data/adversarial/verification_cases.json",
    "data/raw/nist/*.pdf","data/metadata/manifest.csv","data/processed/chunks/chunks.jsonl",
    "data/processed/preparation.json","data/benchmark/*json","data/structured/controls/nist_controls.csv",
    "artifacts/indexes/**/*","outputs/task1/corpus_statistics.json","outputs/task1/retrieval_metrics.csv",
    "outputs/task2/privaterecords/*_results.jsonl","outputs/task2/privaterecords/*_review_template.csv",
    "outputs/task2/privaterecords/run_manifest.json","outputs/task2/privaterecords/metrics_summary.json",
    "outputs/task3/*.json*","outputs/task3/*.csv",f"outputs/task4/{upstream}/*",f"outputs/task5/{run}/*",
    "docs/recovery/proposed_reviews.csv","docs/recovery/replay.md","evidence/task*/*.png"]
if (T5/run/"changes.csv").exists():
    patterns=[p for p in patterns if not p.startswith(("docs/recovery/","scripts/","outputs/task3/"))]
    patterns.extend([f"outputs/task3/{run}/*","outputs/task3/20261220T150103Z/supplement*.json",
                     "docs/revision/answer_proposals.csv","docs/revision/regression_summary.txt",
                     "docs/revision/replay.md","outputs/task4/20261220T141705Z/stress.jsonl",
                     "outputs/task3/agent_results.jsonl","outputs/task5/20261220T142254Z/systems.csv",
                     "scripts/review_views.py","docs/revision/captures.md","scripts/measure_revision.py","scripts/revise_agent.py","scripts/revise_verification.py",
                     "scripts/compare_revision.py","scripts/related_example.py"])
for pattern in patterns:
    for p in ROOT.glob(pattern):
        if p.is_file() and not p.name.startswith("."):
            files[p.relative_to(ROOT).as_posix()]=p
manifest={}
archive=dest/"group5.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
    for name,p in sorted(files.items()):
        b=p.read_bytes()
        if p.suffix not in (".png",".pdf",".faiss"):
            check(not re.search(rb"(?:hf_|ghp_|sk-)[A-Za-z0-9]{28,}|AKIA[A-Z0-9]{16}|BEGIN [A-Z ]*PRIVATE KEY",b),name)
        manifest[name]={"bytes":len(b),"sha256":digest(b)}
        z.writestr(name,b)
    z.writestr("manifest.json",json.dumps(manifest,indent=2))
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(archive) as z:
    check(z.testzip() is None,"Damaged ZIP")
    z.extractall(d)
    root=Path(d)
    for name,m in manifest.items():
        check(digest((root/name).read_bytes())==m["sha256"],name)
    n=nbformat.read(root/book,4)
    nbformat.validate(n)
    code=[c for c in n.cells if c.cell_type=="code"]
    check(all(c.execution_count and not any(o.output_type=="error" for o in c.outputs) for c in code),"Execution")
    images=[digest(base64.b64decode(o.data["image/png"])) for c in code for o in c.outputs
            if "image/png" in o.get("data",{})]
    shots=sorted(root.glob("evidence/task*/*.png"))
    check(len(shots)>=29 and images[1:]==[digest(p.read_bytes()) for p in shots],"Embedded image mismatch")
    for p in shots:
        with Image.open(p) as im:
            im.verify()
    with pdf.open(root/"group5.pdf") as doc:
        check(sum(bool(p.get_images()) for p in doc)==len(images),"Missing PDF image")
        check(all(all(b[2]<p.rect.width and b[3]<p.rect.height for b in p.get_text("blocks")) for p in doc),"Overflow")
        print(len(files)+1,"files",len(code),"executed cells",len(doc),"pages",len(shots),"screenshots")
print(archive.name,archive.stat().st_size,digest(archive.read_bytes()))
