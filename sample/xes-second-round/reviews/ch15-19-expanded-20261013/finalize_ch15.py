from pathlib import Path
import json,sys,shutil,re
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/"tools"))
from quality import sha256,fingerprints,write_json,artifact_errors
from release import pdf_errors
content=json.loads((HERE/"ch15_content_checks.json").read_text())
physics=json.loads((HERE/"ch15_physics_checks.json").read_text())
pdf=json.loads((HERE/"ch15_pdf_checks.json").read_text())
visual=json.loads((HERE/"ch15_visual_review.json").read_text())
assert all(x["status"]=="passed" for x in [content,physics,pdf,visual])
for name,digest in content["source_tex_sha256"].items():
    assert sha256(BOOK/"chapters"/name)==digest,name
items=[dict(number=15,title="导体与介质",volume="electromagnetism")]
artifacts={}
out=ROOT/"output/pdf/二轮/审阅样章"
for mode,name in [("sample","高中物理竞赛二轮讲义_第15章_导体与介质_含详解.pdf"),
                  ("training-sample","高中物理竞赛二轮训练_第15章_导体与介质_无解答.pdf")]:
    tag=f"chapter-15-{mode}";work=BOOK/"build"/tag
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
              counts=dict(examples=12,practices=30,solutions=42,figures=28),
              independent_physics_checks=physics["count"],inputs=fingerprints(items),
              artifacts=artifacts,source_review_scope=content,
              visual_review=visual,unresolved_findings=[],
              evidence_sha256={p.relative_to(BOOK).as_posix():sha256(p)
                               for p in HERE.glob("ch15_*.json")},
              compiler="Existing multi-file XeLaTeX project; two successful passes per edition.",
              limits="Chapter 15 samples only; the source RC transient exercise belongs to Chapter 18 and remains pending there.")
write_json(BOOK/"reviews/chapter-15-sample.json",manifest)
state=json.loads((BOOK/"chapter_status.json").read_text())
state["chapters"]["15"]=dict(status="sample_reviewed",examples=12,practices=30,
    solutions=42,figures=28,pages=artifacts["chapter-15-sample"]["pages"],
    training_pages=artifacts["chapter-15-training-sample"]["pages"],verified_on="2026-10-13",
    notes="第二次接管完成；26理论页、15组原图、13道原静电与介质题映射核对；39项独立复算，两版55页与28图审阅。RC题安排第18章。")
assert state["release_status"]=="not_ready"
write_json(BOOK/"chapter_status.json",state)
(HERE/"README.md").write_text("""# 第15—19章接管续编

2026-10-13接管报错对话，从已落盘的第15章恢复。

第15章《导体与介质》已完成：48页讲义、7页训练册，12例30练、42份详解、28幅编号图。原26理论页、15组图、13道静电与介质题已对照；四个模块的中文表述量未减少。39项独立符号与数值核验通过，两版各完成两次成功工程编译，结构、字体、题号、引用、来源名称清理及55页图文检查通过。原电介质第7道RC暂态题按分工留在第18章，尚未完成。

接管中补齐原对话缺失的30份训练详解与13个题图宏，展开偏心圆柱、永久偶极子与中性导体球、介质球腔、液面束缚电荷和多阶段开关推导。修正极化定义中的漏反斜线、曲线计算溢出、数学环境中文缺字、场线采样和图注跨页，调整训练开关题及末例分页。

证据文件：ch15_content_checks.json、ch15_physics_checks.json、ch15_pdf_checks.json、ch15_visual_review.json。当前交付指纹见上一级chapter-15-sample.json。独立复算并不取代来源和版面检查；全书状态仍为not_ready。

后续：继续第16章，再依次完成第17—19章。第16—19章尚未交付，不得把五章任务标为完成。
""")
for path,append in [(ROOT/"README.md",
    "\n## 二轮第二次接管（2026-10-13）\n\n第15章《导体与介质》已完成48页讲义与7页训练册，12例30练、42份详解、28图。39项独立复算与两版图文检查通过。第16—19章续编待完成。当前记录见sample/xes-second-round/reviews/ch15-19-expanded-20261013/README.md。\n"),
    (BOOK/"README.md",
    "\n## 第15章接管完成（2026-10-13）\n\n48页讲义、7页无解答训练，12例30练、42份详解、28幅图。39项独立复算与两版55页图文检查通过，记录见[本轮接管记录](reviews/ch15-19-expanded-20261013/README.md)。第16—19章待继续，全书未发布。\n"),
    (out/"README.md",
    "\n## 第15章 导体与介质（2026-10-13）\n\n48页讲义、7页训练册，12例30练、42份详解、28图。\n\n- [含详解讲义](高中物理竞赛二轮讲义_第15章_导体与介质_含详解.pdf)\n- [无解答训练册](高中物理竞赛二轮训练_第15章_导体与介质_无解答.pdf)\n")]:
    text=path.read_text()
    if append.splitlines()[1] not in text:path.write_text(text+append)
audit=ROOT/"audit/二轮对话接管记录_20261013.md"
text=audit.read_text()
text=text.replace("进度：正在恢复第15章。","进度：第15章已完成48页讲义、7页训练、12例30练与42份详解。39项独立核验通过，后续继续第16—19章。详见sample/xes-second-round/reviews/ch15-19-expanded-20261013/README.md。")
audit.write_text(text)
print(json.dumps(artifacts,ensure_ascii=False,indent=2))
