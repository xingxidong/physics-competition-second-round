from pathlib import Path
import json,sys,shutil
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];ROOT=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors,sha256
checks=json.loads((HERE/'pdf_checks.json').read_text())
for name in ['pdf_checks','content_checks','physics_checks']:assert json.loads((HERE/f'{name}.json').read_text())['status']=='passed'
out=ROOT/'output/pdf/二轮/审阅样章';out.mkdir(exist_ok=True)
names={'chapter-04-sample':'高中物理竞赛二轮讲义_第04章_简谐振动_含详解.pdf','chapter-04-training-sample':'高中物理竞赛二轮训练_第04章_简谐振动_无解答.pdf'}
artifacts={}
for tag,name in names.items():
 work=BOOK/'build'/tag;assert not artifact_errors(work)
 assert sha256(work/'main.pdf')==checks['artifacts'][tag]['pdf_sha256']
 target=out/name;shutil.copy2(work/'main.pdf',target)
 artifacts[tag]=dict(path=str(target.relative_to(ROOT)),sha256=sha256(target),pages=checks['artifacts'][tag]['pages'])
# Preserve the exact existing published samples from earlier chapters.
prior={'高中物理竞赛二轮讲义_第03章_静力学_含详解.pdf':'06a2adc682008746214696e5590672a9e7af88daf1692bc86b28b0adf0f9f01b','高中物理竞赛二轮训练_第03章_静力学_无解答.pdf':'fae6291cfe6e96e6c34dd7fae0760441979fb58dae0826e20552b41879080283'}
for name,sha in prior.items():assert sha256(out/name)==sha
statefile=BOOK/'chapter_status.json';state=json.loads(statefile.read_text());previous=state['chapters']['4']
if previous.get('status')!='sample_reviewed':state.setdefault('sample_revision_history',[]).append(dict(chapter=4,superseded_on='2026-10-04',reason='五模块扩写、精确图形及19份详解',previous_state=previous))
state['chapters']['4']=dict(status='sample_reviewed',examples=5,practices=14,solutions=19,figures=33,pages=49,verified_on='2026-10-04',notes='49页讲义与6页无解答版；五理论模块汉字数量逐项达到原资料，33幅矢量图，苯分子30模式逐模重绘。斜劈极值时序等重新核算，10组独立物理检查通过。软链理想质量流模型、斜劈落地前范围及非线性小参数限制详见正文。现证据为reviews/chapter-04-sample.json，全书未发布。')
statefile.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
inputs=json.loads((BOOK/'build/chapter-04-sample/artifact.json').read_text())['inputs']
evidence={str(p.relative_to(BOOK)):sha256(p) for p in sorted(HERE.glob('*')) if p.is_file()}
evidence.update({str(p.relative_to(BOOK)):sha256(p) for p in sorted((HERE/'render').glob('*contact*.jpg'))})
limits=json.loads((HERE/'physics_checks.json').read_text())['limits']
report=dict(status='sample_reviewed',completed_on='2026-10-04',revision='expanded-oscillations-with-verified-figures',scope='第4章审阅稿；非全书发布',artifacts=artifacts,inputs=inputs,evidence_sha256=evidence,visual_review=dict(pages='49页讲义与6页训练版逐页联系表核查',figures=33,zoomed_figure_numbers=[13,20,24,30],notes='保留19幅原资料题图/理论图，另有底稿补充的2幅图；新增12幅图。苯分子图30模式转为逐模矢量轮廓，曲线用解析式绘制。'),pedagogical_review=dict(solutions=19,examples=5,training=14,record=str((HERE/'README.md').relative_to(BOOK))),source_review_scope='学生资料物理73—98页、习题物理36—39页；原六题保留，五理论模块排除例题后的汉字量均达到原资料。',compile_note='项目既有XeLaTeX导出成功；内置编辑器受多文件及系统字体读取限制，原生预览未验证成功。',model_limits=limits,unresolved_findings=[])
(BOOK/'reviews/chapter-04-sample.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
for p,title,body in [(out/'README.md','## 第4章简谐振动','49页含详解讲义，6页无解答训练版；5道例题、14道训练、19份解答、33幅矢量图。两个文件名分别为 `高中物理竞赛二轮讲义_第04章_简谐振动_含详解.pdf` 与 `高中物理竞赛二轮训练_第04章_简谐振动_无解答.pdf`。'),(BOOK/'README.md','## 第4章当前样章','2026-10-04完成简谐振动扩写审阅稿：49页讲义、6页训练版，5例14练、19份详解、33幅矢量图。详见[第四章核验记录](reviews/ch04-expanded-20261004/README.md)，输出指纹见 `reviews/chapter-04-sample.json`。'),(ROOT/'README.md','## 二轮第4章当前进度','第4章《简谐振动》已形成49页含详解审阅稿和6页训练版，位于 `output/pdf/二轮/审阅样章/`。第1—3章输出保持原状，第3章的模型限制继续保留。')]:
 s=p.read_text()
 if title not in s:s+='\n'+title+'\n\n'+body+'\n'
 if p==out/'README.md':s=s.replace('# 第1—3章审阅样章','# 第1—4章审阅样章')
 p.write_text(s)
for a in artifacts.values():print(a)
