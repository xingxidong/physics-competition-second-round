"""Deliver the manually reviewed Chapter 12; never publishes the whole book."""
from pathlib import Path
import json, re, shutil, sys

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
WS = BOOK.parents[1]
sys.path.insert(0, str(BOOK / 'tools'))
from quality import sha256, fingerprints, artifact_errors, write_json
from release import pdf_errors

c = json.loads((HERE / 'content_checks.json').read_text())
p = json.loads((HERE / 'physics_checks.json').read_text())
d = json.loads((HERE / 'pdf_checks.json').read_text())
px = json.loads((HERE / 'final_page_pixel_comparison.json').read_text())
assert c['status'] == p['status'] == d['status'] == 'passed'
assert c['counts'] == dict(examples=8, practices=18, solutions=26)
assert len(c['source_objects']) == 21 and len(c['source_figures']) == 1
assert len(c['secondary_references']) == 8 and p['count'] == 104
assert px['status'] == 'changed_pages_visually_checked'
assert px['artifacts']['chapter-12-sample']['changed_pages'] == [3, 5, 6, 7, 8, 9, 14, 21]
assert px['artifacts']['chapter-12-training-sample']['changed_pages'] == [4]
items = [dict(number=12, title='相与相变', volume='thermal')]
current = fingerprints(items)
for name, digest in c['source_tex_sha256'].items():
    assert sha256(BOOK / 'chapters' / name) == digest

# Verify the immediately preceding chapter without repeating unrelated reviews.
previous = {}
for number in [11]:
    record = BOOK / 'reviews' / f'chapter-{number:02}-sample.json'
    prior = json.loads(record.read_text())
    for relative, digest in prior['inputs'].items():
        assert sha256(BOOK / relative) == digest, (number, relative)
    for entry in prior['artifacts'].values():
        assert sha256(WS / entry['path']) == entry['sha256'], (number, entry['path'])
    previous[str(number)] = sha256(record)

artifacts = {}
target_dir = WS / 'output/pdf/二轮/审阅样章'
target_dir.mkdir(parents=True, exist_ok=True)
deliveries = [
    ('chapter-12-sample', '高中物理竞赛二轮讲义_第12章_相与相变_含详解.pdf', 28, 26),
    ('chapter-12-training-sample', '高中物理竞赛二轮训练_第12章_相与相变_无解答.pdf', 5, 5),
]
for tag, name, pages, figures in deliveries:
    work = BOOK / 'build' / tag
    checked = d['artifacts'][tag]
    assert not artifact_errors(work)
    assert not pdf_errors(work / 'main.pdf', tag == 'chapter-12-sample')
    assert checked['pages'] == pages and checked['figures'] == figures
    digest = sha256(work / 'main.pdf')
    assert digest == checked['pdf_sha256'] == px['artifacts'][tag]['pdf_sha256']
    assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',
                         (work / 'main.log').read_text())
    target = target_dir / name
    shutil.copy2(work / 'main.pdf', target)
    assert sha256(target) == digest
    artifacts[tag] = dict(path=target.relative_to(WS).as_posix(), sha256=digest,
                          pages=pages, status='sample_reviewed')

evidence_paths = (sorted((HERE / 'render').glob('*contact*.jpg'))
                  + sorted((HERE / 'render').glob('figure-*.png'))
                  + sorted((HERE / 'render').glob('*-final.png')))
viewed_source_names = (
    [f'original-{n:03}.png' for n in [66, 67, 68]]
    + [f'cheng-{n:03}.png' for n in [70, 71, 72, 73, 74, 76, 77, 78, 79]]
    + [f'dati-{n:03}.png' for n in [167, 168, 169, 171, 172, 175, 180, 181, 190, 191]])
visual = dict(
    status='passed', artifact_sha256={k: v['sha256'] for k, v in artifacts.items()},
    pages_checked=dict(lecture=28, training=5), figures_checked=26,
    method='两版33页全页图集、26幅讲义图放大检查；最终9个变化页重新放大查看，其余24页像素一致。',
    evidence_sha256={q.relative_to(BOOK).as_posix(): sha256(q) for q in evidence_paths},
    source_evidence_sha256={
        (HERE / 'source' / name).relative_to(BOOK).as_posix(): sha256(HERE / 'source' / name)
        for name in viewed_source_names},
    page_pixel_comparison='reviews/ch12-expanded-20261010/final_page_pixel_comparison.json')
write_json(HERE / 'visual_review.json', visual)
manifest = dict(
    status='sample_reviewed', completed_on='2026-10-10',
    revision='ch12-phase-equilibrium-vapor-and-coexistence',
    scope='第12章两原教学页逐页核对、图形重绘、详细解答及两版PDF审查；不表示全书正式发布',
    artifacts=artifacts, inputs=current,
    counts=dict(examples=8, practices=18, solutions=26, figures=26),
    source_review_scope=dict(
        source_id='winter_second_stage', teaching_physical_pages=[66, 67],
        teaching_printed_pages=[65, 66], excluded_pages=c['excluded_pages'],
        original_figure_groups=1, source_objects=21, secondary_reference_uses=8,
        record='reviews/ch12-expanded-20261010/content_checks.json', limits=c['limits']),
    independent_physics_checks=104, visual_review=visual, unresolved_findings=[],
    native_editor_limit='内置编译器拒绝读取工程样式及系统字体；失败诊断保留，项目XeLaTeX生成的PDF已独立验证。',
    notes='训练题干同源，无出处及改编说明；沿用humanizer-zh技术讲义写法，未声明AI检测率。')
manifest['evidence_sha256'] = {
    q.relative_to(BOOK).as_posix(): sha256(q) for q in sorted(HERE.iterdir())
    if q.is_file() and q.name != 'delivery_checks.json'}
write_json(BOOK / 'reviews/chapter-12-sample.json', manifest)

sp = BOOK / 'chapter_status.json'
status = json.loads(sp.read_text())
other_fields = {k: v for k, v in status.items() if k != 'chapters'}
unchanged = {k: v for k, v in status['chapters'].items() if k != '12'}
assert status['release_status'] == 'not_ready'
status['chapters']['12'] = dict(
    status='sample_reviewed', examples=8, practices=18, solutions=26, figures=26,
    pages=28, training_pages=5, verified_on='2026-10-10',
    language_style='沿用humanizer-zh技术讲义语气',
    notes='逐页核对两原教学页、21对象、1原图；原理论表述量未缩减。8例18练、26详解、26图；使用大题典与程书8项已核对参考模型。104项物理复算、双遍编译、字体/引用及33页图文检查通过；见reviews/ch12-expanded-20261010。')
assert {k: v for k, v in status['chapters'].items() if k != '12'} == unchanged
assert {k: v for k, v in status.items() if k != 'chapters'} == other_fields
write_json(sp, status)

rp = BOOK / 'README.md'
t = rp.read_text()
row = '| 第12章 相与相变 | 28 | 5 | 审阅样章 |'
if row not in t:
    t = t.replace('| 第11章 液体与固体的性质 | 32 | 5 | 审阅样章 |',
                  '| 第11章 液体与固体的性质 | 32 | 5 | 审阅样章 |\n' + row)
t = t.replace('第1—11章现已完成审阅样章，第12—28章尚未编写。',
              '第1—12章现已完成审阅样章，第13—28章尚未编写。')
if '## 第12章内容审查记录' not in t:
    t += ('\n## 第12章内容审查记录\n\n'
          '2026-10-10：28页讲义、5页无解答训练，8例18练、26详解、26图。逐页核对原两教学页和21对象，理论表述量未缩减，原势能图重绘并纠正图注；补相图、两种露点路径、共存线、临界条件、等面积与公切线、曲率和成核，使用《物理学大题典》及程书8项已核对参考模型。104项复算、双遍编译、字体/引用及33页图文检查通过。见[本轮审查记录](reviews/ch12-expanded-20261010/README.md)，当前指纹见 `reviews/chapter-12-sample.json`。\n')
rp.write_text(t)
for number, digest in previous.items():
    assert sha256(BOOK / 'reviews' / f'chapter-{int(number):02}-sample.json') == digest
write_json(HERE / 'delivery_checks.json', dict(
    status='passed', artifacts=artifacts, inputs=current,
    review_sha256=sha256(BOOK / 'reviews/chapter-12-sample.json'),
    formal_release_status=status['release_status'], other_chapter_states_unchanged=True,
    previous_chapter_records_sha256=previous,
    previous_chapter_inputs_and_deliveries_still_match=True))
print(json.dumps(artifacts, ensure_ascii=False, indent=2))
