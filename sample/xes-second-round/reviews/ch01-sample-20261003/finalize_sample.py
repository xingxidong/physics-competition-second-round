"""Copy only the reviewed sample; do not invoke or relax the full-book release gate."""
from pathlib import Path
import json,shutil,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256,artifact_errors
checks=json.loads((HERE/'pdf_checks.json').read_text())
assert checks['status']=='passed'
outputs={
'chapter-01-sample':'高中物理竞赛二轮讲义_第01章_运动学_含详解.pdf',
'chapter-01-training-sample':'高中物理竞赛二轮训练_第01章_运动学_无解答.pdf'}
dest=ROOT/'output/pdf/二轮/审阅样章';dest.mkdir(parents=True,exist_ok=True)
artifacts={}
for tag,name in outputs.items():
 work=BOOK/'build'/tag
 assert not artifact_errors(work),artifact_errors(work)
 assert checks['artifacts'][tag]['pdf_sha256']==sha256(work/'main.pdf')
 target=dest/name;shutil.copy2(work/'main.pdf',target)
 assert sha256(target)==sha256(work/'main.pdf')
 artifacts[tag]=dict(path=str(target.relative_to(ROOT)),sha256=sha256(target),pages=checks['artifacts'][tag]['pages'])
 lecture=checks['artifacts']['chapter-01-sample']
p=BOOK/'chapter_status.json';data=json.loads(p.read_text())
if data['chapters']['1']['status']!='sample_reviewed':
 data.setdefault('sample_revision_history',[]).append(dict(chapter=1,superseded_on='2026-10-04',previous_state=data['chapters']['1']))
data['chapters']['1']=dict(status='sample_reviewed',examples=10,practices=24,solutions=34,figures=41,pages=lecture['pages'],verified_on='2026-10-04',notes='第1章第二阶段审阅样章：A7/B13/C4，来自既有底稿、大题典、程书及编写补题；同源无解答版9页。50项数值检查、5项既有图形检查、双遍构建及PDF/版面检查通过。证据见reviews/chapter-01-sample.json。旧reviews/chapter-01.json仅为历史记录，不适用于现稿。全书尚未发布。')
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
evidence=[HERE/'README.md',HERE/'selection_ledger.json',HERE/'label_preservation.json',HERE/'physics_checks.json',HERE/'pdf_checks.json',HERE/'check_physics.py',HERE/'check_sample.py',HERE/'build_sample.py']
evidence+=sorted((HERE/'render').glob('chapter-01-*-contact-*.jpg'))+sorted((HERE/'render').glob('figures-contact-*.jpg'))
report=dict(status='sample_reviewed',completed_on='2026-10-04',scope='第1章样章及同源训练版；不是全书发布许可',artifacts=artifacts,inputs=json.loads((BOOK/'build/chapter-01-sample/artifact.json').read_text())['inputs'],evidence_sha256={str(p.relative_to(BOOK)):sha256(p) for p in evidence},visual_review=dict(pages='63-page preliminary and final full-page contact sheets checked; final page count recorded in artifacts',figures=41,zoomed_figures=[3,11,17,23,31],notes='无裁切或溢出，题干与必需题图同页；正文与拓展衔接去掉不必要强制分页。'),source_review_scope='本章新增选材及既有题解；未更新全书547页来源清单的完成标记。',unresolved_findings=[])
report['visual_review']['pages']=f"初稿63页与最终{lecture['pages']}页逐页联系表已检查；训练版9页已检查。"
(BOOK/'reviews/chapter-01-sample.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(dest/'README.md').write_text(f'''# 第1章审阅样章

2026-10-04。二轮第二阶段交付。

- `{outputs['chapter-01-sample']}`：{lecture['pages']}页；10道例题、24道训练、34个解答块、41幅图。
- `{outputs['chapter-01-training-sample']}`：9页；相同24道训练，保留13幅题图，不含解答。

A层7题、B层13题、C层4题。两册题号对应，图号各自连续编号。
源稿位于 `sample/xes-second-round/chapters/ch01.tex`；内部记录见 `sample/xes-second-round/reviews/ch01-sample-20261003/`。

本目录为阶段审阅样章；此前正式PDF保留，全书尚未重新发布。
''')
p=ROOT/'README.md';s=p.read_text();needle='- `sample/xes-second-round/`：二轮讲义源稿。';replacement=needle+'当前第1章新样章含10道例题、24道训练及详解，另有同源无解答版，见 [审阅样章](output/pdf/二轮/审阅样章/README.md)；全书尚未重新发布。'
if needle in s and '当前第1章新样章' not in s:s=s.replace(needle,replacement)
p.write_text(s)
for v in artifacts.values():print(v)
