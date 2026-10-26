"""Check the exact reviewed inputs, evidence and ten copied PDFs."""
from pathlib import Path
import json, sys
import fitz

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
ROOT = BOOK.parents[1]
sys.path.insert(0, str(BOOK / "tools"))
from quality import sha256, artifact_errors, fingerprints, write_json

rows = []
totals = dict(pages=0, lecture_pages=0, training_pages=0,
              examples=0, practices=0, solutions=0, figures=0,
              independent_physics_checks=0)
for n in range(15, 20):
    manifest_path = BOOK / "reviews" / f"chapter-{n:02}-sample.json"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["status"] == "sample_reviewed"
    assert manifest["unresolved_findings"] == []
    assert manifest["inputs"] == fingerprints([dict(number=n)])
    for relative, digest in manifest["evidence_sha256"].items():
        assert sha256(BOOK / relative) == digest, relative
    for field in ("content_checks", "physics_checks", "pdf_checks", "visual_review"):
        evidence = json.loads((HERE / f"ch{n}_{field}.json").read_text())
        assert evidence["status"] == "passed", (n, field)
    for key in ("examples", "practices", "solutions", "figures"):
        totals[key] += manifest["counts"][key]
    totals["independent_physics_checks"] += manifest["independent_physics_checks"]
    for tag, artifact in manifest["artifacts"].items():
        work = BOOK / "build" / tag
        assert not artifact_errors(work), tag
        target = ROOT / artifact["path"]
        assert sha256(target) == sha256(work / "main.pdf") == artifact["sha256"]
        with fitz.open(target) as pdf:
            assert len(pdf) == artifact["pages"]
        kind = "training_pages" if "training" in tag else "lecture_pages"
        totals[kind] += artifact["pages"]
        totals["pages"] += artifact["pages"]
        rows.append(dict(chapter=n, **artifact))
state = json.loads((BOOK / "chapter_status.json").read_text())
assert all(state["chapters"][str(n)]["status"] == "sample_reviewed" for n in range(15, 20))
assert state["release_status"] == "not_ready"
assert len(rows) == 10
write_json(HERE / "delivery_checks.json",
           dict(status="passed", reviewed_on="2026-10-13",
                totals=totals, artifacts=rows,
                scope="Chapters 15–19 reviewed samples; not a full-book release."))
print(json.dumps(dict(status="passed", files=len(rows), totals=totals),
                 ensure_ascii=False, indent=2))
