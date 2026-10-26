from pathlib import Path
import json,re,shutil,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256,artifact_errors
checks=json.loads((HERE/'pdf_checks.json').read_text());assert checks['status']=='passed'
for f in ['addition_checks.json','physics_checks.json','coverage_checks.json']:
 d=json.loads((HERE/f).read_text())
 if 'status' in d:assert d['status']=='passed'
names={'chapter-01-sample':'高中物理竞赛二轮讲义_第01章_运动学_含详解.pdf','chapter-01-training-sample':'高中物理竞赛二轮训练_第01章_运动学_无解答.pdf'}
dest=ROOT/'output/pdf/二轮/审阅样章';outputs={}
for tag,name in names.items():
 work=BOOK/'build'/tag
 assert not artifact_errors(work),artifact_errors(work)
 assert sha256(work/'main.pdf')==checks['artifacts'][tag]['pdf_sha256']
 shutil.copy2(work/'main.pdf',dest/name)
 outputs[tag]={'path':str((dest/name).relative_to(ROOT)),'sha256':sha256(dest/name),'pages':checks['artifacts'][tag]['pages']}
lecture=checks['artifacts']['chapter-01-sample']
aux=(BOOK/'build/chapter-01-sample/main.aux').read_text()
example_order=dict(re.findall(r'\\newlabel\{(r2ch01:ex:[^}]+)\}\{\{([^}]+)\}',aux))
(HERE/'example_numbering.json').write_text(json.dumps(example_order,ensure_ascii=False,indent=2)+'\n')
evidence=[p for p in HERE.iterdir() if p.suffix in ['.md','.json','.py'] and p.name!='before.json']
evidence+=sorted((HERE/'render').glob('chapter-01-*-contact-*.jpg'))+sorted((HERE/'render').glob('final-focus-*.png'))
report={'status':'sample_reviewed','completed_on':'2026-10-04','revision':'source-restoration-and-expanded-prose','scope':'第1章原资料还原、扩写与重绘；非全书发布许可','artifacts':outputs,'inputs':json.loads((BOOK/'build/chapter-01-sample/artifact.json').read_text())['inputs'],'evidence_sha256':{str(p.relative_to(BOOK)):sha256(p) for p in evidence},'visual_review':{'pages':f"讲义{lecture['pages']}页及训练版9页联系表已检查；新增/调整图在整页放大复核。",'figures':lecture['figures'],'zoomed_pdf_pages':[9,24,29,36,39],'notes':'复合偏振图按整页检查；空间标架的Q标签移开法向标注。无公式越界、缺失引用或图注拆离。最后一页承接上页题解结尾，未删减内容压缩页数。'},'source_review_scope':'原学生讲义物理7—25页；26页无教学正文。306项来源对象落点及10幅正文源图对照，按五模块保留并扩写讲解，文字量检查独立列明口径。','unresolved_findings':[]}
(BOOK/'reviews/chapter-01-sample.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
p=BOOK/'chapter_status.json';state=json.loads(p.read_text());state.setdefault('sample_revision_history',[]).append({'chapter':1,'superseded_on':'2026-10-04','reason':'按用户要求还原原资料并扩写','previous_state':state['chapters']['1']})
state['chapters']['1']={'status':'sample_reviewed','examples':10,'practices':24,'solutions':34,'figures':lecture['figures'],'pages':lecture['pages'],'verified_on':'2026-10-04','notes':'按原资料还原和扩写的第1章样章：恢复四条理论主线与原正文图信息；五模块汉字数均不低于原稿。原有题目保留，同源训练版9页。新增22项、既有50项数值检查及5项实际编译图形检查通过。证据见 reviews/chapter-01-sample.json 及 reviews/ch01-restoration-20261004/。全书尚未发布。'}
p.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
(dest/'README.md').write_text(f'''# 第1章审阅样章

2026-10-04按原资料还原与扩写版本。

- `{names['chapter-01-sample']}`：{lecture['pages']}页，10道例题、24道训练、34个解答块、{lecture['figures']}幅编号图。
- `{names['chapter-01-training-sample']}`：9页，相同24道训练及13幅题图，不含解答。

恢复时空与物质、运动描述、参考系变换、运动牵连与约束的主线；补足原复合图和空间标架信息，展开推导与解释。原有题目保留，例题随正文重排重新编号，训练题号不变。

源稿：`sample/xes-second-round/chapters/ch01.tex`。当前修订与核验记录：`sample/xes-second-round/reviews/ch01-restoration-20261004/`。本目录是阶段审阅样章，其他章节及全书正式PDF未覆盖。
''')
print(json.dumps(outputs,ensure_ascii=False,indent=2))
