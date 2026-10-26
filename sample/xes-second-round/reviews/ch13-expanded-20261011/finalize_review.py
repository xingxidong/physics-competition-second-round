"""Deliver the manually reviewed Chapter 13; never publishes the whole book."""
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
assert c['counts'] == dict(examples=10, practices=20, solutions=30)
assert len(c['source_objects']) == 64 and len(c['source_figures']) == 0
assert len(c['secondary_references']) == 8 and p['count'] == 113
assert px['status'] == 'changed_pages_visually_checked'
assert px['artifacts']['chapter-13-sample']['changed_pages'] == [16, 18, 24, 28]
assert px['artifacts']['chapter-13-training-sample']['changed_pages'] == [3]
items = [dict(number=13, title='统计物理', volume='thermal')]
current = fingerprints(items)
for name, digest in c['source_tex_sha256'].items():
    assert sha256(BOOK / 'chapters' / name) == digest
for relative, digest in c['source_scan_sha256'].items():
    assert sha256(HERE / relative) == digest

# Verify the preceding chapter without repeating unrelated reviews.
previous = {}
for number in [12]:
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
    ('chapter-13-sample', '高中物理竞赛二轮讲义_第13章_统计物理_含详解.pdf', 31, 26),
    ('chapter-13-training-sample', '高中物理竞赛二轮训练_第13章_统计物理_无解答.pdf', 4, 3),
]
for tag, name, pages, figures in deliveries:
    work = BOOK / 'build' / tag
    checked = d['artifacts'][tag]
    assert not artifact_errors(work)
    assert not pdf_errors(work / 'main.pdf', tag == 'chapter-13-sample')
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
    [f'original-{n:03}.png' for n in range(68, 79)]
    + [f'cheng-{n:03}.png' for n in [37, 38, 39, 40, 41]]
    + [f'dati-{n:03}.png' for n in [227, 228, 231, 232, 236, 244, 246, 247, 248, 250, 251]])
visual = dict(
    status='passed', artifact_sha256={k: v['sha256'] for k, v in artifacts.items()},
    pages_checked=dict(lecture=31, training=4), figures_checked=26,
    method='两版35页全页图集、26幅讲义图放大检查；最终5个变化页重新放大查看，其余30页像素一致。',
    evidence_sha256={q.relative_to(BOOK).as_posix(): sha256(q) for q in evidence_paths},
    source_evidence_sha256={
        (HERE / 'source' / name).relative_to(BOOK).as_posix(): sha256(HERE / 'source' / name)
        for name in viewed_source_names},
    page_pixel_comparison='reviews/ch13-expanded-20261011/final_page_pixel_comparison.json')
write_json(HERE / 'visual_review.json', visual)
manifest = dict(
    status='sample_reviewed', completed_on='2026-10-11',
    revision='ch13-probability-entropy-and-statistical-mechanics',
    scope='第13章九原教学页逐页核对、新增矢量分析图、详细解答及两版PDF审查；不表示全书正式发布',
    artifacts=artifacts, inputs=current,
    counts=dict(examples=10, practices=20, solutions=30, figures=26),
    source_review_scope=dict(
        source_id='winter_second_stage', teaching_physical_pages=list(range(68, 77)),
        teaching_printed_pages=list(range(67, 76)), excluded_pages=c['excluded_pages'],
        original_figure_groups=0, source_objects=64, secondary_reference_uses=8,
        record='reviews/ch13-expanded-20261011/content_checks.json', limits=c['limits']),
    independent_physics_checks=113, visual_review=visual, unresolved_findings=[],
    native_editor_limit='内置编译器拒绝读取工程样式及系统字体；失败诊断保留，项目XeLaTeX生成的PDF已独立验证。',
    notes='训练题干同源，无出处及改编说明；沿用humanizer-zh技术讲义写法，未声明AI检测率。')
manifest['evidence_sha256'] = {
    q.relative_to(BOOK).as_posix(): sha256(q) for q in sorted(HERE.iterdir())
    if q.is_file() and q.name != 'delivery_checks.json'}
write_json(BOOK / 'reviews/chapter-13-sample.json', manifest)

sp = BOOK / 'chapter_status.json'
status = json.loads(sp.read_text())
other_fields = {k: v for k, v in status.items() if k != 'chapters'}
unchanged = {k: v for k, v in status['chapters'].items() if k != '13'}
assert status['release_status'] == 'not_ready'
status['chapters']['13'] = dict(
    status='sample_reviewed', examples=10, practices=20, solutions=30, figures=26,
    pages=31, training_pages=4, verified_on='2026-10-11',
    language_style='沿用humanizer-zh技术讲义语气',
    notes='逐页核对九原教学页、64对象；原章无图，新增26幅矢量分析图，原理论表述量未缩减。10例20练、30详解；使用大题典与程书8项已核对参考模型。113项物理复算、双遍编译、字体/引用及35页图文检查通过；见reviews/ch13-expanded-20261011。')
assert {k: v for k, v in status['chapters'].items() if k != '13'} == unchanged
assert {k: v for k, v in status.items() if k != 'chapters'} == other_fields
write_json(sp, status)

rp = BOOK / 'README.md'
t = rp.read_text()
row = '| 第13章 统计物理 | 31 | 4 | 审阅样章 |'
if row not in t:
    anchor = '| 第12章 相与相变 | 28 | 5 | 审阅样章 |'
    assert anchor in t
    t = t.replace(anchor, anchor + '\n' + row)
t = t.replace('第1—12章现已完成审阅样章，第13—28章尚未编写。',
              '第1—13章现已完成审阅样章，第14—28章尚未编写。')
if '## 第13章内容审查记录' not in t:
    t += ('\n## 第13章内容审查记录\n\n'
          '2026-10-11：31页讲义、4页无解答训练，10例20练、30详解、26图。逐页核对原九教学页和64对象，五个原理论模块表述量未缩减；原章没有插图，新增矢量分析图。展开概率与变量变换、信息熵与系综、Maxwell分布及逸流、能均分和统计功热熵，使用《物理学大题典》及程书8项已核对模型。113项复算、双遍编译、字体/引用及35页图文检查通过。见[本轮审查记录](reviews/ch13-expanded-20261011/README.md)，当前指纹见 `reviews/chapter-13-sample.json`。\n')
rp.write_text(t)
for number, digest in previous.items():
    assert sha256(BOOK / 'reviews' / f'chapter-{int(number):02}-sample.json') == digest
write_json(HERE / 'delivery_checks.json', dict(
    status='passed', artifacts=artifacts, inputs=current,
    review_sha256=sha256(BOOK / 'reviews/chapter-13-sample.json'),
    formal_release_status=status['release_status'], other_chapter_states_unchanged=True,
    previous_chapter_records_sha256=previous,
    previous_chapter_inputs_and_deliveries_still_match=True))
print(json.dumps(artifacts, ensure_ascii=False, indent=2))
