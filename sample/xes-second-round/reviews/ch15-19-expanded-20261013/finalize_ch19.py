from pathlib import Path
import json,sys,shutil,re
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/"tools"))
from quality import sha256,fingerprints,write_json,artifact_errors
from release import pdf_errors
content=json.loads((HERE/"ch19_content_checks.json").read_text())
physics=json.loads((HERE/"ch19_physics_checks.json").read_text())
pdf=json.loads((HERE/"ch19_pdf_checks.json").read_text())
visual=json.loads((HERE/"ch19_visual_review.json").read_text())
assert all(x["status"]=="passed" for x in [content,physics,pdf,visual])
for name,digest in content["source_tex_sha256"].items():
    assert sha256(BOOK/"chapters"/name)==digest,name
items=[dict(number=19,title="麦克斯韦方程与电磁波",volume="electromagnetism")]
artifacts={}
out=ROOT/"output/pdf/二轮/审阅样章"
for mode,name in [("sample","高中物理竞赛二轮讲义_第19章_麦克斯韦方程与电磁波_含详解.pdf"),
                  ("training-sample","高中物理竞赛二轮训练_第19章_麦克斯韦方程与电磁波_无解答.pdf")]:
    tag=f"chapter-19-{mode}";work=BOOK/"build"/tag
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
              counts=dict(examples=8,practices=14,solutions=22,figures=15),
              independent_physics_checks=physics["count"],inputs=fingerprints(items),
              artifacts=artifacts,source_review_scope=content,
              visual_review=visual,unresolved_findings=[],
              evidence_sha256={p.relative_to(BOOK).as_posix():sha256(p)
                               for p in HERE.glob("ch19_*.json")},
              compiler="Existing multi-file XeLaTeX project; two successful passes per edition.",
              limits="Chapter 19 samples only; full-book release remains not_ready.")
write_json(BOOK/"reviews/chapter-19-sample.json",manifest)
state=json.loads((BOOK/"chapter_status.json").read_text())
state["chapters"]["19"]=dict(status="sample_reviewed",examples=8,practices=14,
    solutions=22,figures=15,pages=artifacts["chapter-19-sample"]["pages"],
    training_pages=artifacts["chapter-19-training-sample"]["pages"],verified_on="2026-10-13",
    notes="第二次接管完成；14理论页、原跨接面图与7道原题保留，补回激光题186页后续；49项独立复算，两版33页与15图审阅。")
assert state["release_status"]=="not_ready"
write_json(BOOK/"chapter_status.json",state)

print(json.dumps(artifacts,ensure_ascii=False,indent=2))
