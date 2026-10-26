from pathlib import Path
import json, re, shutil, sys

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
WS = BOOK.parents[1]
sys.path.insert(0, str(BOOK / 'tools'))
from quality import sha256, fingerprints, artifact_errors, write_json
from release import pdf_errors

content = json.loads((HERE / 'content_checks.json').read_text())
physics = json.loads((HERE / 'physics_checks.json').read_text())
pdf = json.loads((HERE / 'pdf_checks.json').read_text())
assert content['status'] == physics['status'] == pdf['status'] == 'passed'
assert len(content['source_objects']) == 47 and len(content['source_figures']) == 12
assert content['counts'] == dict(examples=8, practices=16, solutions=24)
assert physics['count'] == 56
items = [{'number': 9, 'title': '热力学第一定律', 'volume': 'thermal'}]
current = fingerprints(items)
for name, digest in content['source_tex_sha256'].items():
    assert sha256(BOOK / 'chapters' / name) == digest

artifacts = {}
target_dir = WS / 'output/pdf/二轮/审阅样章'
target_dir.mkdir(parents=True, exist_ok=True)
for tag, filename, pages in [
    ('chapter-09-sample', '高中物理竞赛二轮讲义_第09章_热力学第一定律_含详解.pdf', 38),
    ('chapter-09-training-sample', '高中物理竞赛二轮训练_第09章_热力学第一定律_无解答.pdf', 6),
]:
    work = BOOK / 'build' / tag
    assert not artifact_errors(work)
    assert not pdf_errors(work / 'main.pdf', tag == 'chapter-09-sample')
    checked = pdf['artifacts'][tag]
    assert checked['pages'] == pages
    assert sha256(work / 'main.pdf') == checked['pdf_sha256']
    assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined', (work / 'main.log').read_text())
    target = target_dir / filename
    shutil.copy2(work / 'main.pdf', target)
    assert sha256(target) == checked['pdf_sha256']
    artifacts[tag] = dict(path=target.relative_to(WS).as_posix(), sha256=sha256(target), pages=pages, status='sample_reviewed')

evidence_paths = sorted((HERE / 'render').glob('*contact*.jpg')) + sorted((HERE / 'render').glob('page-*-detail.png'))
evidence = {p.relative_to(BOOK).as_posix(): sha256(p) for p in evidence_paths}
source_evidence = {p.relative_to(BOOK).as_posix(): sha256(p) for p in (HERE / 'source').glob('*.png')}
visual = dict(
    status='passed', artifact_sha256={tag: v['sha256'] for tag, v in artifacts.items()},
    pages_checked=dict(lecture=38, training=6), figures_checked=30,
    method='两版44页全页图集、30幅图裁图图集及6页放大；末轮角度弧线调整后复看当前44页图集和速度方向所在页。其余29图与上一轮逐图核对版本相同。',
    evidence_sha256=evidence, source_evidence_sha256=source_evidence)
write_json(HERE / 'visual_review.json', visual)
manifest = dict(
    status='sample_reviewed', completed_on='2026-10-08', revision='ch09-first-law-restoration-and-open-system',
    scope='第9章逐原页内容覆盖、矢量重绘、详解复算及两版PDF验收；不代表全书正式发布',
    artifacts=artifacts, inputs=current, counts=dict(examples=8, practices=16, solutions=24, figures=30),
    source_review_scope=dict(source_id='winter_second_stage', teaching_physical_pages=list(range(6, 23)),
        teaching_printed_pages=list(range(5, 22)), excluded_pages=content['excluded_pages'],
        original_figure_groups=12, source_objects=47, secondary_reference_uses=8,
        record='reviews/ch09-expanded-20261008/content_checks.json',
        limits='OCR字数及自动落点仅为辅助证据；原件逐页目视核对。原照片以机制/形态示意重绘。'),
    independent_physics_checks=physics['count'], visual_review=visual, unresolved_findings=[],
    native_editor_limit='内置编译器无法读取多文件工程及系统字体；现有XeLaTeX输出已成功编译验证。',
    notes='两版题干同源；训练版不含例题、提示及详解。未运行AI检测或声明检测百分比。')
manifest['evidence_sha256'] = {
    p.relative_to(BOOK).as_posix(): sha256(p) for p in HERE.iterdir()
    if p.is_file() and p.name not in {'finalize_review.py', 'delivery_checks.json'}
}
write_json(BOOK / 'reviews/chapter-09-sample.json', manifest)

status_path = BOOK / 'chapter_status.json'
status = json.loads(status_path.read_text())
unchanged = {k: v for k, v in status['chapters'].items() if k != '9'}
assert status['release_status'] == 'not_ready'
status['chapters']['9'] = dict(
    status='sample_reviewed', examples=8, practices=16, solutions=24, figures=30,
    pages=38, training_pages=6, verified_on='2026-10-08',
    language_style='沿用humanizer及humanizer-zh的技术讲义语气',
    notes='逐页核对17个原教学页、47个对象及12组原图；四个理论模块表述量未减少，补8例16练和24份详解，共30图。56项物理复算、双遍编译、字体/引用及全页图文检查通过。证据见reviews/ch09-expanded-20261008。')
assert {k: v for k, v in status['chapters'].items() if k != '9'} == unchanged
write_json(status_path, status)

p = BOOK / 'README.md'
s = p.read_text()
row = '| 第9章 热力学第一定律 | 38 | 6 | 审阅样章 |'
if row not in s:
    s = s.replace('| 第8章 流体 | 29 | 7 | 审阅样章 |', '| 第8章 流体 | 29 | 7 | 审阅样章 |\n' + row)
s = s.replace('第1—8章现已完成审阅样章，第9—28章尚未编写。', '第1—9章现已完成审阅样章，第10—28章尚未编写。')
if '## 第9章内容审查记录' not in s:
    s += '\n## 第9章内容审查记录\n\n2026-10-08：38页讲义、30幅编号图，8例16练、24份详解；训练版6页。核对原章17个教学页和47个对象，四个理论模块表述量未减少，原12组图重绘；补《物理学大题典》相关模型，完整展开能量记账、混合气体、充罐、大气与可压缩流动。56项物理复算、双遍编译、字体/引用及全页图文检查通过。详见[本次核验记录](reviews/ch09-expanded-20261008/README.md)，当前输出与指纹见 `reviews/chapter-09-sample.json`。\n'
p.write_text(s)
write_json(HERE / 'delivery_checks.json', dict(
    status='passed', artifacts=artifacts, inputs=current,
    review_sha256=sha256(BOOK / 'reviews/chapter-09-sample.json'),
    formal_release_status=status['release_status'], other_chapter_states_unchanged=True))
print(json.dumps(artifacts, ensure_ascii=False, indent=2))
