from pathlib import Path
import json,re,shutil,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];WS=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256,fingerprints,artifact_errors,write_json
from release import pdf_errors
c=json.loads((HERE/'content_checks.json').read_text());p=json.loads((HERE/'physics_checks.json').read_text());d=json.loads((HERE/'pdf_checks.json').read_text());px=json.loads((HERE/'final_page_pixel_comparison.json').read_text())
assert c['status']==p['status']==d['status']=='passed'
assert c['counts']==dict(examples=10,practices=20,solutions=30)
assert len(c['source_objects'])==74 and len(c['source_figures'])==21 and len(c['secondary_references'])==9
assert p['count']==120 and d['artifacts']['chapter-10-sample']['figures']==37
assert px['status']=='changed_pages_visually_checked'
items=[dict(number=10,title='热力学第二定律',volume='thermal')];current=fingerprints(items)
for name,digest in c['source_tex_sha256'].items():assert sha256(BOOK/'chapters'/name)==digest
# The previously delivered Chapter 9 remains valid and unchanged.
assert not artifact_errors(BOOK/'build/chapter-09-sample')
assert not artifact_errors(BOOK/'build/chapter-09-training-sample')
artifacts={};target_dir=WS/'output/pdf/二轮/审阅样章';target_dir.mkdir(parents=True,exist_ok=True)
for tag,name,pages in [('chapter-10-sample','高中物理竞赛二轮讲义_第10章_热力学第二定律_含详解.pdf',49),('chapter-10-training-sample','高中物理竞赛二轮训练_第10章_热力学第二定律_无解答.pdf',6)]:
 work=BOOK/'build'/tag;checked=d['artifacts'][tag]
 assert not artifact_errors(work) and not pdf_errors(work/'main.pdf',tag=='chapter-10-sample')
 assert checked['pages']==pages and sha256(work/'main.pdf')==checked['pdf_sha256']
 assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',(work/'main.log').read_text())
 target=target_dir/name;shutil.copy2(work/'main.pdf',target);assert sha256(target)==checked['pdf_sha256']
 artifacts[tag]=dict(path=target.relative_to(WS).as_posix(),sha256=sha256(target),pages=pages,status='sample_reviewed')
evidence={q.relative_to(BOOK).as_posix():sha256(q)for q in sorted((HERE/'render').glob('*contact*.jpg'))+sorted((HERE/'render').glob('page-*-detail.png'))}
source_evidence={q.relative_to(BOOK).as_posix():sha256(q)for q in (HERE/'source').glob('*.png')}
visual=dict(status='passed',artifact_sha256={k:v['sha256']for k,v in artifacts.items()},pages_checked=dict(lecture=49,training=6),figures_checked=37,method='本轮两版55页全页图集、37图裁图图集及放大检查；最后局部标注和电压表端子调整用前后逐页像素摘要比对，仅变化页重新放大，其余页像素一致。',evidence_sha256=evidence,source_evidence_sha256=source_evidence,page_pixel_comparison='reviews/ch10-expanded-20261008/final_page_pixel_comparison.json')
write_json(HERE/'visual_review.json',visual)
manifest=dict(status='sample_reviewed',completed_on='2026-10-08',revision='ch10-second-law-restoration-and-transport',scope='第10章27原教学页逐页还原、图形重绘、详细解答与两版PDF审查；不表示全书正式发布',artifacts=artifacts,inputs=current,counts=dict(examples=10,practices=20,solutions=30,figures=37),source_review_scope=dict(source_id='winter_second_stage',teaching_physical_pages=list(range(24,51)),teaching_printed_pages=list(range(23,50)),excluded_pages=c['excluded_pages'],original_figure_groups=21,source_objects=74,secondary_reference_uses=9,record='reviews/ch10-expanded-20261008/content_checks.json',limits='字数与自动落点仅辅助；原扫描逐页目视。汽轮机照片按结构功能重绘，苯曲线27点为扫描图近似读数。'),independent_physics_checks=120,visual_review=visual,unresolved_findings=[],native_editor_limit='内置编译器不能读取多文件工程样式及系统字体；其失败诊断保留，项目XeLaTeX生成的PDF已独立验证。',notes='训练题干同源，无出处及改编说明；沿用humanizer技术讲义写法，未声明AI检测率。')
manifest['evidence_sha256']={q.relative_to(BOOK).as_posix():sha256(q)for q in HERE.iterdir()if q.is_file()and q.name not in ['finalize_review.py','delivery_checks.json']}
write_json(BOOK/'reviews/chapter-10-sample.json',manifest)
sp=BOOK/'chapter_status.json';status=json.loads(sp.read_text());unchanged={k:v for k,v in status['chapters'].items()if k!='10'};assert status['release_status']=='not_ready'
status['chapters']['10']=dict(status='sample_reviewed',examples=10,practices=20,solutions=30,figures=37,pages=49,training_pages=6,verified_on='2026-10-08',language_style='沿用humanizer及humanizer-zh技术讲义语气',notes='逐页核对27原教学页、74对象、21原图组；六理论模块文字量均未缩减。10例20练、30详解、37图，苯图27点读图重绘。120项物理复算、双遍编译、字体/引用及55页图文检查通过；见reviews/ch10-expanded-20261008。')
assert {k:v for k,v in status['chapters'].items()if k!='10'}==unchanged;write_json(sp,status)
rp=BOOK/'README.md';t=rp.read_text();row='| 第10章 热力学第二定律 | 49 | 6 | 审阅样章 |'
if row not in t:t=t.replace('| 第9章 热力学第一定律 | 38 | 6 | 审阅样章 |','| 第9章 热力学第一定律 | 38 | 6 | 审阅样章 |\n'+row)
t=t.replace('第1—9章现已完成审阅样章，第10—28章尚未编写。','第1—10章现已完成审阅样章，第11—28章尚未编写。')
if '## 第10章内容审查记录'not in t:t+='\n## 第10章内容审查记录\n\n2026-10-08：49页讲义、6页无解答训练，10例20练、30详解、37图。逐页核对原27教学页和74对象，六个理论模块文字量均不减，原21组图重绘；苯曲线保留27个近似点及刻度，汽轮机补叶片机制。完整展开循环、熵、热力学势与化学势、近平衡输运和热电效应，并使用《物理学大题典》9项已核对模型。120项复算、双遍编译、字体/引用和55页图文检查通过。见[本轮审查记录](reviews/ch10-expanded-20261008/README.md)，当前指纹见 `reviews/chapter-10-sample.json`。\n'
rp.write_text(t)
write_json(HERE/'delivery_checks.json',dict(status='passed',artifacts=artifacts,inputs=current,review_sha256=sha256(BOOK/'reviews/chapter-10-sample.json'),formal_release_status=status['release_status'],other_chapter_states_unchanged=True,chapter09_inputs_still_match=True))
print(json.dumps(artifacts,ensure_ascii=False,indent=2))
