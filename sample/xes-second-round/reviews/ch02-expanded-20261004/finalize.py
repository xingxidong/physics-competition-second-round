from pathlib import Path
import json,shutil,hashlib,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors,sha256
checks=json.loads((HERE/'pdf_checks.json').read_text());assert checks['status']=='passed'
assert json.loads((HERE/'content_checks.json').read_text())['status']=='passed'
assert json.loads((HERE/'physics_checks.json').read_text())['status']=='passed'
out=ROOT/'output/pdf/二轮/审阅样章';out.mkdir(exist_ok=True)
names={'chapter-02-sample':'高中物理竞赛二轮讲义_第02章_动力学_含详解.pdf','chapter-02-training-sample':'高中物理竞赛二轮训练_第02章_动力学_无解答.pdf'}
artifacts={}
for tag,name in names.items():
 work=BOOK/'build'/tag;assert not artifact_errors(work)
 assert sha256(work/'main.pdf')==checks['artifacts'][tag]['pdf_sha256']
 target=out/name;shutil.copy2(work/'main.pdf',target)
 artifacts[tag]=dict(path=str(target.relative_to(ROOT)),sha256=sha256(target),pages=checks['artifacts'][tag]['pages'])
old=BOOK/'reviews/chapter-02.json'
if not (HERE/'previous_review.json').exists():shutil.copy2(old,HERE/'previous_review.json')
statefile=BOOK/'chapter_status.json';state=json.loads(statefile.read_text());previous=state['chapters']['2']
if previous.get('status')!='sample_reviewed':
 state.setdefault('sample_revision_history',[]).append(dict(chapter=2,superseded_on='2026-10-04',reason='按第一章标准扩写理论、补全解答并重绘插图',previous_state=previous))
state['chapters']['2']=dict(status='sample_reviewed',examples=6,practices=21,solutions=27,figures=24,pages=54,verified_on='2026-10-04',notes='第2章54页样章；六理论模块文字量均达到原资料，原21题保留并扩充解答，新增6例，24图全部矢量绘制。无解答训练版7页。当前证据见reviews/chapter-02-sample.json与reviews/ch02-expanded-20261004/。旧chapter-02.json仅为历史记录，不适用于现稿。全书尚未发布。')
statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
# Preserve the historical review unchanged; current status explicitly points to this sample report.
inputs=json.loads((BOOK/'build/chapter-02-sample/artifact.json').read_text())['inputs']
evidence={str(p.relative_to(BOOK)):sha256(p) for p in sorted(HERE.glob('*')) if p.is_file()}
evidence.update({str(p.relative_to(BOOK)):sha256(p) for p in sorted((HERE/'render').glob('*contact*.jpg'))})
report=dict(status='sample_reviewed',completed_on='2026-10-04',revision='expanded-dynamics-with-detailed-solutions',scope='第2章扩写、例题和训练详解；非全书发布',artifacts=artifacts,inputs=inputs,evidence_sha256=evidence,visual_review=dict(pages='54页讲义和7页训练版联系表已检查',figures=24,zoomed_figure_numbers=[5],notes='四次势阱图已修正并放大确认，题干与图保持同页；无可见图文重叠。'),pedagogical_review=dict(solutions=27,added_examples=6,training=21,record=str((HERE/'README.md').relative_to(BOOK))),source_review_scope='原学生资料物理27—46页、习题物理9—21页；344项既有对象落点保留，110个原理论段落及21道题干保留；各模块文字量排除新增例题计数。',compile_note='项目XeLaTeX编译成功；内置预览受多文件读取限制。',unresolved_findings=[])
(BOOK/'reviews/chapter-02-sample.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
p=out/'README.md';s=p.read_text().replace('# 第1章审阅样章','# 第1、2章审阅样章')
if '## 第2章动力学' not in s:s+='''\n## 第2章动力学\n\n2026-10-04扩写版本。\n\n- `高中物理竞赛二轮讲义_第02章_动力学_含详解.pdf`：54页，6道例题、21道训练及27份解答，24幅矢量图。\n- `高中物理竞赛二轮训练_第02章_动力学_无解答.pdf`：7页，相同21道训练及7幅题图。\n\n六个理论模块分别补足文字讲解；新增例题单独计算。解答补充中间推导、近似前提与解答图。当前核验见 `sample/xes-second-round/reviews/ch02-expanded-20261004/`。\n'''
p.write_text(s)
p=BOOK/'README.md';s=p.read_text()
if '## 第2章当前样章' not in s:s+='''\n## 第2章当前样章\n\n2026-10-04完成动力学扩写样章：54页、6例、21练、27份解答及24幅矢量图；同源无解答版7页。保留既有理论和题干，按六个理论模块补足讲解，另加6例并补强难题解答。详见[第2章扩写核验](reviews/ch02-expanded-20261004/README.md)，当前哈希见 `reviews/chapter-02-sample.json`。旧 `reviews/chapter-02.json` 是历史版本记录，不代表现稿状态。\n'''
p.write_text(s)
p=ROOT/'README.md';s=p.read_text();s=s.replace('当前第1章新样章含10道例题、24道训练及详解，另有同源无解答版','当前第1章样章含10例24练，第2章样章含6例21练，均有详解及同源无解答版');p.write_text(s)
for a in artifacts.values():print(a)
