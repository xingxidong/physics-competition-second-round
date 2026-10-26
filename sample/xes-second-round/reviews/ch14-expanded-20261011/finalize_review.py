"""Deliver only the inspected Chapter 14 samples, with matching evidence."""
from pathlib import Path
import json
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
WS = BOOK.parents[1]
sys.path.insert(0, str(BOOK/'tools'))
from quality import sha256, fingerprints, artifact_errors, write_json
from release import pdf_errors

content = json.loads((HERE/'content_checks.json').read_text())
physics = json.loads((HERE/'physics_checks.json').read_text())
pdf = json.loads((HERE/'pdf_checks.json').read_text())
visual = json.loads((HERE/'visual_review.json').read_text())
assert content['status'] == physics['status'] == pdf['status'] == visual['status'] == 'passed'
assert content['counts'] == dict(examples=10, practices=25, solutions=35)
assert len(content['page_checks']) == 22 and len(content['source_figures']) == 21
assert physics['count'] == 89
for name, digest in content['source_tex_sha256'].items():
    assert sha256(BOOK/'chapters'/name) == digest
for relative, digest in content['source_scan_sha256'].items():
    assert sha256(HERE/relative) == digest
for relative, digest in visual['evidence_sha256'].items():
    assert sha256(BOOK/relative) == digest

# Preserve the preceding completed chapter and check its existing delivery.
prior_path = BOOK/'reviews/chapter-13-sample.json'
prior_digest = sha256(prior_path)
prior = json.loads(prior_path.read_text())
for relative, digest in prior['inputs'].items():
    assert sha256(BOOK/relative) == digest, relative
for entry in prior['artifacts'].values():
    assert sha256(WS/entry['path']) == entry['sha256']

artifacts = {}
out = WS/'output/pdf/二轮/审阅样章'
out.mkdir(parents=True, exist_ok=True)
for tag, name, pages, figures in [
    ('chapter-14-sample', '高中物理竞赛二轮讲义_第14章_静电场_含详解.pdf', 48, 41),
    ('chapter-14-training-sample', '高中物理竞赛二轮训练_第14章_静电场_无解答.pdf', 6, 8),
]:
    work = BOOK/'build'/tag
    assert not artifact_errors(work)
    assert not pdf_errors(work/'main.pdf', tag == 'chapter-14-sample')
    checked = pdf['artifacts'][tag]
    assert checked['pages'] == pages and checked['figures'] == figures
    digest = sha256(work/'main.pdf')
    assert digest == checked['pdf_sha256'] == visual['artifact_sha256'][tag]
    assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',
                         (work/'main.log').read_text())
    target = out/name
    shutil.copy2(work/'main.pdf', target)
    assert sha256(target) == digest
    artifacts[tag] = dict(path=target.relative_to(WS).as_posix(), sha256=digest,
                          pages=pages, figures=figures, status='sample_reviewed')

inputs = fingerprints([dict(number=14, title='静电场', volume='electromagnetism')])
manifest = dict(
    status='sample_reviewed', completed_on='2026-10-12',
    scope='第14章原22理论页、21组原图、原配套题1—7及新增例练核对，两版PDF目视检查；非全书正式发布。',
    artifacts=artifacts, inputs=inputs,
    counts=dict(examples=10, practices=25, solutions=35, figures=41),
    source_review_scope=dict(source_id='spring_second_stage',
        teaching_physical_pages=list(range(9,31)), practice_physical_pages=list(range(145,150)),
        original_figure_groups=21, source_practice_questions=7,
        record='reviews/ch14-expanded-20261011/content_checks.json', limits=content['limits']),
    independent_physics_checks=89, visual_review=visual, unresolved_findings=[],
    language_style='沿用humanizer-zh技术讲义语气，不声明AI检测率。',
    compiler='既有多文件工程XeLaTeX，各两遍成功构建；交付PDF另经结构、字体、引用与渲染检查。')
manifest['evidence_sha256'] = {
    p.relative_to(BOOK).as_posix():sha256(p) for p in sorted(HERE.iterdir())
    if p.is_file() and p.name != 'delivery_checks.json'}
write_json(BOOK/'reviews/chapter-14-sample.json', manifest)

status_path = BOOK/'chapter_status.json'
state = json.loads(status_path.read_text())
unchanged = {k:v for k,v in state['chapters'].items() if k != '14'}
assert state['release_status'] == 'not_ready'
state['chapters']['14'] = dict(status='sample_reviewed', examples=10, practices=25,
    solutions=35, figures=41, pages=48, training_pages=6, verified_on='2026-10-12',
    language_style='沿用humanizer-zh技术讲义语气',
    notes='接管后完成原22理论页、21组图及七配套题核对；修正偶极零点展开，补库仑散射与弱辐射。89项复算及两版54页版面检查通过。见reviews/ch14-expanded-20261011。')
assert {k:v for k,v in state['chapters'].items() if k != '14'} == unchanged
write_json(status_path,state)

p = BOOK/'README.md'
text = p.read_text()
row='| 第14章 静电场 | 48 | 6 | 审阅样章 |'
if row not in text:
    anchor='| 第13章 统计物理 | 31 | 4 | 审阅样章 |'
    assert anchor in text
    text=text.replace(anchor,anchor+'\n'+row)
text=text.replace('第1—13章现已完成审阅样章，第14—28章尚未编写。',
                  '第1—14章现已完成审阅样章，第15—28章尚未编写。')
if '## 第14章内容审查记录' not in text:
    text+='\n## 第14章内容审查记录\n\n2026-10-12接管续编完成：48页讲义、6页无解答训练，10例25练、35份详解、41幅编号矢量图。核对原22理论页、21组原图及七配套题，四个原理论模块表述量均未缩减；修正负y偶极的电势展开与稳定方向，补回库仑散射、Larmor弱辐射估计和中性导体球诱导作用。89项独立复算、双遍编译、字体/引用及54页版面检查通过。详见[本轮核验记录](reviews/ch14-expanded-20261011/README.md)，当前指纹见 `reviews/chapter-14-sample.json`。下一章为第15章《导体与介质》。\n'
p.write_text(text)
p = WS/'README.md';text=p.read_text().replace('当前第1—6章已有审阅稿','当前第1—14章已有审阅稿')
if '## 二轮接管进度（2026-10-12）' not in text:
    text+='\n## 二轮接管进度（2026-10-12）\n\n原报错对话的第14章《静电场》已完成，含详解讲义48页、训练册6页。第1—14章已有审阅样章，下一章为导体与介质。交付文件见 `output/pdf/二轮/审阅样章/`，接管记录见 `audit/二轮对话接管记录_20261012.md`。二轮全书仍未正式发布。\n'
p.write_text(text)
p=out/'README.md';text=p.read_text().replace('# 第1—6章当前审阅稿','# 二轮审阅样章')
text=text.replace('2026-10-04：第1—4章质量修订版及第5—6章扩写版。以下12份PDF为当前阶段审阅稿。',
    '当前已完成第1—14章审阅样章，各章最新进度见项目 `sample/xes-second-round/README.md`。下表及第1—6章说明保留2026-10-04修订时的页数；其后修订以各章最新核验记录为准。')
if '## 第14章 静电场（2026-10-12）' not in text:
    text+='\n## 第14章 静电场（2026-10-12）\n\n10道例题、25道练习、35份详解，41幅编号矢量图。讲义48页，训练册6页；89项独立复算与两版54页图文检查通过。\n\n- [含详解讲义](高中物理竞赛二轮讲义_第14章_静电场_含详解.pdf)\n- [无解答训练册](高中物理竞赛二轮训练_第14章_静电场_无解答.pdf)\n\n核验记录：`sample/xes-second-round/reviews/ch14-expanded-20261011/`。\n'
p.write_text(text)

assert sha256(prior_path) == prior_digest
write_json(HERE/'delivery_checks.json',dict(status='passed',artifacts=artifacts,
    review_sha256=sha256(BOOK/'reviews/chapter-14-sample.json'),inputs=inputs,
    previous_chapter_review_sha256=prior_digest,previous_chapter_inputs_and_deliveries_still_match=True,
    other_chapter_states_unchanged=True,formal_release_status=state['release_status']))
print(json.dumps(artifacts,ensure_ascii=False,indent=2))
