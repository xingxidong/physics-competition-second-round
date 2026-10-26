from pathlib import Path
import json,sys,shutil
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors,sha256
checks=json.loads((HERE/'pdf_checks.json').read_text())
for name in ['pdf_checks','content_checks','physics_checks']:assert json.loads((HERE/f'{name}.json').read_text())['status']=='passed'
out=ROOT/'output/pdf/二轮/审阅样章';out.mkdir(exist_ok=True)
names={'chapter-03-sample':'高中物理竞赛二轮讲义_第03章_静力学_含详解.pdf','chapter-03-training-sample':'高中物理竞赛二轮训练_第03章_静力学_无解答.pdf'}
artifacts={}
for tag,name in names.items():
 work=BOOK/'build'/tag;assert not artifact_errors(work)
 assert sha256(work/'main.pdf')==checks['artifacts'][tag]['pdf_sha256']
 target=out/name;shutil.copy2(work/'main.pdf',target)
 artifacts[tag]=dict(path=str(target.relative_to(ROOT)),sha256=sha256(target),pages=checks['artifacts'][tag]['pages'])
old=BOOK/'reviews/chapter-03.json'
if not (HERE/'previous_review.json').exists():shutil.copy2(old,HERE/'previous_review.json')
statefile=BOOK/'chapter_status.json';state=json.loads(statefile.read_text());previous=state['chapters']['3']
if previous.get('status')!='sample_reviewed':state.setdefault('sample_revision_history',[]).append(dict(chapter=3,superseded_on='2026-10-04',reason='理论扩写、原图重绘、详解纠错与模型审查',previous_state=previous))
state['chapters']['3']=dict(status='sample_reviewed',examples=5,practices=18,solutions=23,figures=40,pages=52,verified_on='2026-10-04',notes='52页讲义审阅稿，8页无解答版；五理论模块文字量均达到原资料，40幅矢量图。23份解答包含模型辨析。练3.3条件不足无唯一数值，练3.6/3.7/3.9等解答的模型范围已明确，不能视为任意分支全部求解。当前证据见reviews/chapter-03-sample.json与reviews/ch03-expanded-20261004/；旧chapter-03.json仅作历史记录。全书未发布。')
statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
inputs=json.loads((BOOK/'build/chapter-03-sample/artifact.json').read_text())['inputs']
evidence={str(p.relative_to(BOOK)):sha256(p) for p in sorted(HERE.glob('*')) if p.is_file()}
evidence.update({str(p.relative_to(BOOK)):sha256(p) for p in sorted((HERE/'render').glob('*contact*.jpg'))})
evidence['tests/test_ch03_physics.py']=sha256(BOOK/'tests/test_ch03_physics.py')
limits=json.loads((HERE/'physics_checks.json').read_text())['limits']
report=dict(status='sample_reviewed',completed_on='2026-10-04',revision='expanded-statics-with-redrawn-figures-and-model-audit',scope='第3章审阅稿；非全书发布',artifacts=artifacts,inputs=inputs,evidence_sha256=evidence,visual_review=dict(pages='52页讲义与8页训练版联系表检查',figures=40,zoomed_figure_numbers=[11,30,31,33],notes='图与图注固定为整体，题干与图保持同页；修订运动方向、初始位形与标签位置。'),pedagogical_review=dict(solutions_and_model_discussions=23,examples=5,training=18,record=str((HERE/'README.md').relative_to(BOOK))),source_review_scope='学生资料物理47—72页、习题物理22—35页；132项既有落点保留，五理论模块排除新增例题后的文字量均达到原资料。',compile_note='现有项目XeLaTeX导出成功，内置编辑器受多文件/系统字体读取限制，未验证原生预览成功。',model_limits=limits,unresolved_findings=['练3.3的唯一最小摩擦数值需要明确铰轴与粗糙接触模型；现稿已给出不充分性证明。','练3.6离地与再碰撞、练3.9松弛段不在当前所给公式分支内，已在正文明确范围。'])
(BOOK/'reviews/chapter-03-sample.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
p=out/'README.md';s=p.read_text().replace('# 第1、2章审阅样章','# 第1—3章审阅样章')
if '## 第3章静力学' not in s:s+='''\n## 第3章静力学\n\n2026-10-04扩写审阅稿。\n\n- `高中物理竞赛二轮讲义_第03章_静力学_含详解.pdf`：52页，5例、18练、23份解答或模型辨析，40幅矢量图。\n- `高中物理竞赛二轮训练_第03章_静力学_无解答.pdf`：8页，相同18道训练与15幅题图。\n\n五个理论模块分别补足文字与推导。桁架、倒锥稳定性等结论重新核算；个别原题条件不足及解答分支限制已在正文明确。详见 `sample/xes-second-round/reviews/ch03-expanded-20261004/README.md`。\n'''
p.write_text(s)
p=BOOK/'README.md';s=p.read_text()
if '## 第3章当前样章' not in s:s+='''\n## 第3章当前样章\n\n2026-10-04完成静力学扩写审阅稿：52页、5例、18练、23份解答或模型辨析、40幅矢量图；同源无解答版8页。五模块理论文字量逐项达到原资料，原图重绘并补入例题/解答图。条件不充分及仅适用于特定分支的题目已明示，详见[第3章扩写核验](reviews/ch03-expanded-20261004/README.md)。当前输出和哈希见 `reviews/chapter-03-sample.json`；旧 `reviews/chapter-03.json` 不代表现稿。\n'''
p.write_text(s)
p=ROOT/'README.md';s=p.read_text().replace('第2章样章含6例21练，均有详解及同源无解答版','第2章样章含6例21练，第3章审阅稿含5例18练，均有详解及同源无解答版');p.write_text(s)
for a in artifacts.values():print(a)
