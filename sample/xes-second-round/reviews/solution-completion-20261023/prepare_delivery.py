"""Prepare review metadata and delivery prose; emit edits for apply_patch."""
from pathlib import Path
import copy
import hashlib
import json
import re
import shutil
import sys

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dump = lambda d: json.dumps(d, ensure_ascii=False, indent=2) + '\n'
c = read(R / 'content_checks.json')
p = read(R / 'pdf_checks.json')
z = read(R / 'package_checks.json')
physics = read(R / 'physics_checks.json')
bundle = read(R / 'bundle_checks.json')
assert all(d['status'] == 'passed' for d in [c, p, z, physics, bundle])
assert p['current_source_sha256'] == c['current_source_sha256'] == physics['current_source_sha256'] == z['current_source_sha256']
for name, digest in c['current_source_sha256'].items():
    assert sha(W / name) == digest, name
assert bundle['zip_sha256'] == z['packages'][0]['sha256']
chapters = c['changed_chapters']
items = {d['number']: d for d in read(B / 'book.json')['chapters']}
edits = {}

def edit(path, new):
    old = path.read_text() if path.exists() else None
    if old == new:
        return
    if old is not None:
        backup = R / 'previous-metadata' / path.relative_to(W)
        if not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup)
    edits[str(path)] = dict(old=old, new=new)

link = lambda label, path: f'[{label}]({path})'
review_link = link('本轮修订记录', R / 'README.md')
list_link = link('解答修订交付清单', O / '解答修订交付清单.md')
source_link = link('第1—26章 TeX 与 TikZ 源码', O / z['packages'][0]['name'])
scope = '全26章704题完成结构与保留检查；本轮实质补写20章104份解答。人工复核范围为修订内容、35幅新增解图及159个修订与相邻页面，不将此记录解释为704题逐行重审。'

# These images were inspected with view_image across this revision, including
# the final enlarged cavity image after moving theta away from its radius.
manual_images = p['atlases'] + [
    'render/ch16-page-007.png',
    'render/ch17-figure-17-30.png',
    'render/ch26-page-034.png',
]
visual = dict(
    status='passed', completed_on='2026-10-23', scope=scope,
    reviewed_atlas_count=len(p['atlases']),
    revised_and_adjacent_page_count=sum(len(d.get('rendered_solution_and_adjacent_pages', [])) for d in p['artifacts'].values()),
    newly_labelled_solution_figures=sum(len(d.get('figures_to_review', [])) for d in p['artifacts'].values()),
    manually_viewed_images={name: sha(R / name) for name in manual_images},
    reviewed_pdf_sha256={tag: d['pdf_sha256'] for tag, d in p['artifacts'].items()},
    current_source_sha256=c['current_source_sha256'],
    resolved_findings=['第15章内法线短标签与旁注分开。', '第17章腔内场改用短标记h，角度theta移离径向线。', '第17章同轴线解答使用专门的场横截面图。', '第18章脉冲图注改为练18.14的交叉引用。'],
    intentional_white_text='第16章第7个PDF页面的原有周期表在深色类金属格内使用白字，已与基线逐字比对并目视确认清晰；解答正文无异常白字。',
    unresolved_findings=[])
edit(R / 'visual_review.json', dump(visual))
findings = read(R / 'visual_findings.json')
findings['status'] = 'resolved'
for d in findings['findings']:
    d['status'] = 'resolved'
findings['verified_against'] = 'visual_review.json'
edit(R / 'visual_findings.json', dump(findings))

status = read(B / 'chapter_status.json')
prior_chapters = copy.deepcopy(status['chapters'])
status['sample_revision_history'].append(dict(
    revision='solution-completion-20261023', completed_on='2026-10-23',
    reason='补齐题目解答的建模、推导、边界条件、图文对应与结果检验。',
    chapters=chapters, changed_solutions=104,
    previous_states={str(n): prior_chapters[str(n)] for n in chapters},
    evidence='reviews/solution-completion-20261023/README.md'))

rows = []
for n in chapters:
    tag = f'chapter-{n:02d}-sample'
    training_tag = f'chapter-{n:02d}-training-sample'
    lecture = p['artifacts'][tag]
    training = p['artifacts'][training_tag]
    count = c['changed_solution_counts_by_chapter'][str(n)]
    work = B / 'build/solution-completion-20261023'
    a = read(work / tag / 'artifact.json')
    ta = read(work / training_tag / 'artifact.json')
    chapter = status['chapters'][str(n)]
    chapter.update(pages=lecture['pages'], training_pages=training['pages'],
                   figures=lecture['figure_count'], verified_on='2026-10-23',
                   status='sample_reviewed',
                   notes=f'本轮补写{count}份解答，讲义{lecture["pages"]}页、训练册{training["pages"]}页。保留题干、小问及原图；修订解答包含TikZ解图与引用。本批70项物理核验及40份PDF检查通过。既有审阅细节见修订历史与旧版记录，全书仍未正式发布。',
                   solution_revision=dict(revision='solution-completion-20261023',
                       changed_solutions=count, evidence='reviews/solution-completion-20261023/README.md'))
    old_path = B / f'reviews/chapter-{n:02d}-sample.json'
    old = read(old_path)
    counts = {k: chapter[k] for k in ['examples', 'practices', 'solutions', 'figures']}
    counts['training_figures'] = training['figure_count']
    package = next((d for d in z['packages'] if d['chapters'] == [n]), z['packages'][0])
    evidence_names = ['content_checks.json', 'physics_checks.json', 'pdf_checks.json', 'package_checks.json', 'bundle_checks.json']
    evidence = {f'reviews/solution-completion-20261023/{name}': sha(R / name) for name in evidence_names}
    # visual_review is staged in the same patch; hash its exact new contents.
    evidence['reviews/solution-completion-20261023/visual_review.json'] = hashlib.sha256(dump(visual).encode()).hexdigest()
    manifest = dict(status='sample_reviewed', completed_on='2026-10-23',
        revision='solution-completion-20261023', scope=scope,
        chapter=n, changed_solutions=count, counts=counts, inputs=a['inputs'],
        artifacts={key:dict(path=str((O / ar['output_name']).relative_to(W)),
            sha256=pdf['pdf_sha256'], pages=pdf['pages'], figures=pdf['figure_count'], status='sample_reviewed')
            for key, ar, pdf in [(tag, a, lecture), (training_tag, ta, training)]},
        editable_source=dict(path=str((O / package['name']).relative_to(W)),
                             sha256=package['sha256'], files=package['files']),
        physics_checks_this_revision=dict(count=70, scope='本批修订推导的独立符号及数值检查，非本章单独70项，也不替代历史来源审查。', evidence='reviews/solution-completion-20261023/physics_checks.json'),
        prior_review=str((R / 'previous-metadata' / old_path.relative_to(W)).relative_to(B)),
        visual_review='reviews/solution-completion-20261023/visual_review.json',
        evidence_sha256=evidence, unresolved_findings=[], release_status='not_ready')
    if 'source_mapping' in old:
        manifest['source_mapping'] = old['source_mapping']
        manifest['source_mapping_scope'] = '保留历史原件映射；本轮以题干、小问和原图源码保留检查核对改动。'
    edit(old_path, dump(manifest))
    rows.append(f'| 第{n}章 {items[n]["title"]} | {count} | {link(str(lecture["pages"])+"页", O / a["output_name"])} | {link(str(training["pages"])+"页", O / ta["output_name"])} | {lecture["figure_count"]} |')

edit(B / 'chapter_status.json', dump(status))
table = '\n'.join(['| 章节 | 补写解答数 | 含详解讲义 | 无解答训练册 | 讲义编号图 |', '|---|---:|---|---|---:|'] + rows)
changes = '''本轮重点补齐以下内容：

- 力学与热学：纯滚动约束和拉格朗日方程、从静止建立的受迫振动解、多方过程功与热量、布莱顿循环最优条件、液膜功及接触角关系。
- 电磁学：径向介质和非均匀导电的积分、近轴磁场展开、边界条件联立、RC与有限脉冲的分段解、趋肤场与平均功率、交流匹配与谐振求导。
- 光学：逐次成像的中间像与放大率、显微镜放大率、腔内多次往返振幅级数与峰宽、单缝和相位孔径的振幅积分、共振参数、谱积分和高斯脉冲展宽。

第26章练26.14明确给出传播后宽度公式，同时核对峰值下降、群延迟与包络积分守恒。第24章原有腔内路径图保留，并补充传播箭头、往返相位和相邻出射振幅因子，推导与新增解图逐项对应。'''

sources = '\n'.join(f'- {link(d["name"], O / d["name"])}：{d["files"]}个文件。' for d in z['packages'])
delivery = f'''# 题目解答修订交付清单

2026-10-23：已补写第3、4、9—26章共20章的104份解答。上次深度检查列出的19处具体缺项均已补齐。40份PDF（讲义813页、训练册152页）及8份源码包已更新。

补写以建模理由、计算过程、条件与结果检验为重点；每份修订解答含可编辑TikZ解图，并明确引用图号、点、方向或区域。原704题的题干和小问全部保留，617段原TikZ源码保留。

{table}

## 修订内容

{changes}

## 可编辑源码

{sources}

汇总包提供26章各自的讲义和训练入口；单章包提供main.tex和training.tex。源码包保留TeX、TikZ及编译所需数据、图片，编审历史另存工程reviews目录。

## 检查记录

70项独立符号与数值检查通过；40份PDF完成双遍编译、引用、图号、缺字、越页和结构检查。51张图集对应159个修订及相邻页面、35幅新增解图，已作目视复核。完整源码包解压后独立编译第24章讲义、第26章讲义和训练册，正文与当前成品一致。

{scope}

{review_link} · {link('104题修订索引', R / '修订题目清单.tsv')}。第1、2、5—8章本轮未改写，全书仍为审阅样章。
'''
edit(O / '解答修订交付清单.md', delivery)

report = f'''# 题目解答补写与复核记录

2026-10-23。用户要求检查、修改和完善题目解答。本轮落实上次审计的19处具体缺项，并扩大到20章104份解答；修改后的成品见{list_link}。

{changes}

## 范围与保留

{scope}

216道例题、488道练习和704份解答的对应结构不变，所有题干、标题和小问保留；617段原TikZ源码保留。共享style.tex与book.json未改动。第1、2、5—8章保持本轮前版本。

{table}

## 验证

- [内容与保留检查](content_checks.json)：104份修订解答均包含解图与明确引用，19个既有问题编号全部落实；逐题见[修订索引](修订题目清单.tsv)。
- [物理核验](physics_checks.json)：70项独立符号和数值检查，覆盖约束、积分、ODE、边界条件、极值、功率与谱宽；不将历史版本的107项等检查数移作本轮结论。
- [PDF检查](pdf_checks.json)：40份、965页；全部两次成功编译，qpdf结构正常，无未定义引用、缺字、异常白色解答文字、越页或过宽公式。训练版正文与旧版一致。
- [目视复核](visual_review.json)：51张图集、159个修订及相邻页面、35幅新增解图；放大核对第17章球腔标记、第26章脉冲展宽公式等。第16章旧有周期表的深色格白字单独与基线比对并确认。
- [源码包检查](package_checks.json)：8份ZIP均通过CRC及源码哈希检查。[解包编译](bundle_checks.json)核对汇总包第24章讲义、第26章讲义和训练入口，页数与正文一致；未声称52个入口全部重新解包编译。

## 修复的图文问题

第15章内法线改短标签并将公式移至旁注；第17章球腔场标记改用h，角度theta移离半径线，同轴线使用专门的场横截面解图；第18章脉冲图注改为明确的练18.14。见[关闭记录](visual_findings.json)。

## 交付与历史

{source_link}；既有第20—26章单章源码包同步更新。原版源文件和交付文件保存于previous/，指纹见baseline.json；原审阅清单和元数据保存于previous-metadata/。历史来源逐页映射不删除，本轮不重新宣称完成原件全量审查。正式总册尚未发布。

最终成品与证据一致性见[交付核验](final_delivery_checks.json)。
'''
edit(R / 'README.md', report)

# Current progress tables are updated; dated historical narratives retain their
# original figures and are explicitly marked as historical by the new notice.
project = (B / 'README.md').read_text()
notice = f'''## 2026-10-23：题目解答补写完成

20章104份解答已补充建模、推导、边界条件、图文引用和检验，19处既有缺项全部落实。讲义与训练共40份PDF、965页，源码包同步更新。见{list_link}及{review_link}。下方按日期保留此前续编与审阅记录，当时页数和检查次数属于历史版本；当前页数以本页进度表和本轮清单为准。

'''
project = project.replace('## 2026-10-23：第26章', notice + '## 2026-10-23：第26章', 1)
for n in chapters:
    lecture = p['artifacts'][f'chapter-{n:02d}-sample']
    training = p['artifacts'][f'chapter-{n:02d}-training-sample']
    project = re.sub(rf'^\| 第{n}章 [^|]+\| \d+ \| \d+ \| 审阅样章 \|$', f'| 第{n}章 {items[n]["title"]} | {lecture["pages"]} | {training["pages"]} | 审阅样章 |', project, flags=re.M)
edit(B / 'README.md', project)
top = (W / 'README.md').read_text()
top = top.replace('- [第26章', f'- {list_link}：20章104份解答补写，PDF与源码已更新。\n- [第26章', 1)
edit(W / 'README.md', top)
output = (O / 'README.md').read_text()
output = output.replace('最新续编：', f'最新解答修订：{list_link}。20章104份解答、40份PDF及8份源码包已更新；以下“此前”条目保留对应历史版本的检查范围。\n\n此前续编：', 1)
output = output.replace('最新检查：', '此前图文检查：', 1)
output = output.replace('《物理光学》，35页讲义', '《物理光学》，36页讲义')
for n in chapters:
    lecture = p['artifacts'][f'chapter-{n:02d}-sample']
    training = p['artifacts'][f'chapter-{n:02d}-training-sample']
    def replace_row(m):
        cells = m.group(0).split('|')
        if len(cells) >= 7 and '[' in cells[2]:
            cells[2] = re.sub(r'\[\d+页\]', f'[{lecture["pages"]}页]', cells[2])
            cells[3] = re.sub(r'\[\d+页\]', f'[{training["pages"]}页]', cells[3])
            cells[5] = f' {lecture["figure_count"]} '
        return '|'.join(cells)
    output = re.sub(rf'^\| 第{n}章 [^\n]+$', replace_row, output, flags=re.M)
edit(O / 'README.md', output)
for n in range(20, 27):
    path = O / f'第{n}章交付清单.md'
    text = path.read_text()
    head, rest = text.split('\n', 1)
    count = c['changed_solution_counts_by_chapter'][str(n)]
    pages = p['artifacts'][f'chapter-{n:02d}-sample']['pages']
    train = p['artifacts'][f'chapter-{n:02d}-training-sample']['pages']
    current_notice = f'\n2026-10-23最新解答修订：本章补写{count}份解答，当前讲义{pages}页、训练册{train}页，PDF和源码包均已更新。见{list_link}与{review_link}。以下保留上次审阅的范围、页数和核验次数，作为历史记录。\n'
    edit(path, head + '\n' + current_notice + rest)
for name in ['第20—24章图文与解答检查清单.md', '第10—19章修订交付清单.md', '第20—21章检查交付清单.md']:
    path = O / name
    text = path.read_text(); head, rest = text.split('\n', 1)
    edit(path, head + f'\n\n后续版本已更新：{list_link}。本页为此前图文检查的历史记录，当前PDF页数与源码以新清单为准。\n' + rest)

edit(R / 'WORKING.md', '# 本轮解答修订已完成\n\n104份解答、40份PDF和8份源码包已更新；本轮19个具体缺项全部落实。\n\n交付状态与最终哈希见README.md、final_delivery_checks.json；人工复核范围见visual_review.json。旧源与成品见previous/，旧元数据见previous-metadata/。\n')
if '--chunk' in sys.argv:
    chunk = int(sys.argv[sys.argv.index('--chunk') + 1])
    print(json.dumps(dict(list(edits.items())[4 * chunk:4 * chunk + 4]), ensure_ascii=False))
elif '--summary' in sys.argv:
    print(json.dumps({name: dict(old_chars=len(d['old'] or ''), new_chars=len(d['new'])) for name, d in edits.items()}, ensure_ascii=False))
elif '--pick' in sys.argv:
    selected = sys.argv[sys.argv.index('--pick') + 1]
    print(json.dumps({name: d for name, d in edits.items() if name == selected}, ensure_ascii=False))
else:
    print(json.dumps(edits, ensure_ascii=False))
