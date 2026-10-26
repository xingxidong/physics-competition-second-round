from pathlib import Path
import json,sys,shutil,re
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/"tools"))
from quality import sha256,fingerprints,write_json,artifact_errors
from release import pdf_errors
content=json.loads((HERE/"ch16_content_checks.json").read_text())
physics=json.loads((HERE/"ch16_physics_checks.json").read_text())
pdf=json.loads((HERE/"ch16_pdf_checks.json").read_text())
visual=json.loads((HERE/"ch16_visual_review.json").read_text())
assert all(x["status"]=="passed" for x in [content,physics,pdf,visual])
for name,digest in content["source_tex_sha256"].items():
    assert sha256(BOOK/"chapters"/name)==digest,name
items=[dict(number=16,title="稳恒电流",volume="electromagnetism")]
artifacts={}
out=ROOT/"output/pdf/二轮/审阅样章"
for mode,name in [("sample","高中物理竞赛二轮讲义_第16章_稳恒电流_含详解.pdf"),
                  ("training-sample","高中物理竞赛二轮训练_第16章_稳恒电流_无解答.pdf")]:
    tag=f"chapter-16-{mode}";work=BOOK/"build"/tag
    assert not artifact_errors(work)
    assert not pdf_errors(work/"main.pdf",mode=="sample")
    assert not re.search(r"Warning:|Overfull|Underfull|Missing character|undefined|multiply defined",(work/"main.log").read_text())
    digest=sha256(work/"main.pdf")
    assert digest==pdf["artifacts"][tag]["pdf_sha256"]==visual["artifact_sha256"][tag]
    target=out/name;shutil.copy2(work/"main.pdf",target)
    v=pdf["artifacts"][tag]
    artifacts[tag]=dict(path=target.relative_to(ROOT).as_posix(),sha256=digest,
                        pages=v["pages"],figures=v["figures"],status="sample_reviewed")
manifest=dict(status="sample_reviewed",completed_on="2026-10-13",
              counts=dict(examples=9,practices=20,solutions=29,figures=37),
              independent_physics_checks=physics["count"],inputs=fingerprints(items),
              artifacts=artifacts,source_review_scope=content,
              visual_review=visual,unresolved_findings=[],
              evidence_sha256={p.relative_to(BOOK).as_posix():sha256(p)
                               for p in HERE.glob("ch16_*.json")},
              compiler="Existing multi-file XeLaTeX project; two successful passes per edition.",
              limits="Chapter 16 samples only; full-book release remains not_ready.")
write_json(BOOK/"reviews/chapter-16-sample.json",manifest)
state=json.loads((BOOK/"chapter_status.json").read_text())
state["chapters"]["16"]=dict(status="sample_reviewed",examples=9,practices=20,
    solutions=29,figures=37,pages=artifacts["chapter-16-sample"]["pages"],
    training_pages=artifacts["chapter-16-training-sample"]["pages"],verified_on="2026-10-13",
    notes="第二次接管完成；18理论页、18组原图、14道原题保留；58项独立复算，两版45页与37图审阅。")
assert state["release_status"]=="not_ready"
write_json(BOOK/"chapter_status.json",state)

print(json.dumps(artifacts,ensure_ascii=False,indent=2))
