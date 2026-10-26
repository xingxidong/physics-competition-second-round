from pathlib import Path
import json,shutil,sys,re
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256,artifact_errors
checks=json.loads((HERE/'pdf_checks.json').read_text());assert checks['status']=='passed'
for filename in ['physics_checks.json','expansion_checks.json']:assert json.loads((HERE/filename).read_text())['status']=='passed'
oldpath=BOOK/'reviews/chapter-01-sample.json'
prior=json.loads(oldpath.read_text())
(HERE/'previous_review.json').write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n')
outputs={};dest=ROOT/'output/pdf/二轮/审阅样章'
for tag,name in [('chapter-01-sample','高中物理竞赛二轮讲义_第01章_运动学_含详解.pdf'),('chapter-01-training-sample','高中物理竞赛二轮训练_第01章_运动学_无解答.pdf')]:
 w=BOOK/'build'/tag
 assert not artifact_errors(w),artifact_errors(w)
 assert sha256(w/'main.pdf')==checks['artifacts'][tag]['pdf_sha256']
 shutil.copy2(w/'main.pdf',dest/name)
 outputs[tag]={'path':str((dest/name).relative_to(ROOT)),'sha256':sha256(dest/name),'pages':checks['artifacts'][tag]['pages']}
aux=(BOOK/'build/chapter-01-sample/main.aux').read_text()
assert len(re.findall(r'\\newlabel\{r2ch01:ex:',aux))==10
solution_count=sum((BOOK/'chapters'/f).read_text().count(r'\begin{solution}') for f in ['ch01-solutions.tex','ch01-sample-examples.tex','ch01-theory.tex'])
assert solution_count==34,solution_count
before=json.loads((HERE/'before.json').read_text())
for f,data in before.items():
 data['after_characters']=len((BOOK/'chapters'/f).read_text());data['after_sha256']=sha256(BOOK/'chapters'/f)
 assert data['after_characters']>data['characters']
(HERE/'source_changes.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n')
evidence=[p for p in HERE.iterdir() if p.suffix in ['.md','.json','.py']]
evidence+=sorted((HERE/'render').glob('*contact-*.jpg'))
evidence+=[HERE/'render'/f'figure-{n:02d}.png' for n in [9,44,45,46]]
report={'status':'sample_reviewed','completed_on':'2026-10-04','revision':'expanded-step-by-step-solutions','scope':'第1章解答扩写与解答分析图补充；非全书发布','artifacts':outputs,'inputs':json.loads((BOOK/'build/chapter-01-sample/artifact.json').read_text())['inputs'],'evidence_sha256':{str(p.relative_to(BOOK)):sha256(p) for p in evidence},'visual_review':{'pages':'讲义69页及训练版9页联系表已检查','figures':48,'zoomed_figure_numbers':[9,44,45,46],'notes':'新增四图放大复核；无公式越界、引用缺失或可见图文遮挡。'},'pedagogical_review':{'solutions_reviewed':34,'examples_expanded':8,'training_solutions_expanded':13,'record':str((HERE/'README.md').relative_to(BOOK))},'source_review_scope':prior['source_review_scope'],'prior_restoration_evidence':'reviews/ch01-restoration-20261004/README.md','unresolved_findings':[]}
oldpath.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
p=BOOK/'chapter_status.json';state=json.loads(p.read_text())
state.setdefault('sample_revision_history',[]).append({'chapter':1,'superseded_on':'2026-10-04','reason':'按用户要求补全解答中的关键跳步','previous_state':state['chapters']['1']})
state['chapters']['1'].update({'figures':48,'pages':69,'notes':'第1章样章：在还原原资料并扩写的版本上复核34题解答，扩写8例及13练，新增4幅分析图。69页48图，10例24练；同源无解答版9页。35项新增与50项既有数值检查及5项编译图形检查通过。当前证据见reviews/chapter-01-sample.json及reviews/ch01-solutions-expanded-20261004/。全书尚未发布。'})
p.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
p=BOOK/'README.md';s=p.read_text();s=s.replace('完成原资料还原与扩写：65页、44幅图，保留10道例题和24道训练。','完成原资料还原与扩写，并继续补全解答：69页、48幅图，保留10道例题和24道训练；扩写8道例题与13道训练，新增4幅分析图。').replace('本次对照和核验记录见 [还原修订记录]', '本次解答核验见 [解答扩写记录](reviews/ch01-solutions-expanded-20261004/README.md)，前序原资料对照见 [还原修订记录]');p.write_text(s)
(dest/'README.md').write_text('''# 第1章审阅样章

2026-10-04解答扩写版本，在原资料还原版本上补全关键推导与分析图。

- `高中物理竞赛二轮讲义_第01章_运动学_含详解.pdf`：69页，10道例题、24道训练、34个解答块、48幅编号图。
- `高中物理竞赛二轮训练_第01章_运动学_无解答.pdf`：9页，相同24道训练及13幅题图，不含解答。

本轮扩写8道例题和13道训练的几何建模、中间运算、积分初值和分支条件，新增4幅解答分析图。原有讲解与题目保留。

源稿：`sample/xes-second-round/chapters/ch01.tex`。当前核验：`sample/xes-second-round/reviews/ch01-solutions-expanded-20261004/`。本目录为阶段样章，其他章节及全书正式PDF未覆盖。
''')
print(json.dumps(outputs,ensure_ascii=False,indent=2))
