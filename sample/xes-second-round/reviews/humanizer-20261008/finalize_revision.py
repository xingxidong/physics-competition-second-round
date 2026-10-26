from pathlib import Path
import copy
import json
import re
import shutil
import sys
import fitz

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
WORKSPACE = BOOK.parents[1]
sys.path.insert(0, str(BOOK/'tools'))
from quality import artifact_errors, sha256, write_json

previous = json.loads((HERE/'previous_reviews.json').read_text())
pdf_checks = json.loads((HERE/'pdf_checks.json').read_text())
source = json.loads((HERE/'source_checks.json').read_text())
assert pdf_checks['status'] == source['status'] == 'passed'
status_path = BOOK/'chapter_status.json'
if not (HERE/'before_status.json').exists():
    shutil.copy2(status_path, HERE/'before_status.json')
before_status = json.loads((HERE/'before_status.json').read_text())
status = json.loads(status_path.read_text())
for item in source['files']:
    assert sha256(BOOK/item['file']) == item['after_sha256'], item['file']
assert all(x['han_after'] >= x['han_before'] for x in source['chapters'])

# Refresh the enlarged solution-page evidence after the final pagination change.
solution_pages = json.loads((HERE/'visual_solution_pages.json').read_text())
for entry in solution_pages:
    chapter = entry['chapter']
    tag = f'chapter-{chapter:02}-sample' if chapter < 8 else 'chapter-08-humanized-draft'
    with fitz.open(BOOK/'build'/tag/'main.pdf') as doc:
        prefix = re.sub(r'\s+', '', entry['paragraph'][:10])
        pages = [i for i,page in enumerate(doc) if prefix in re.sub(r'\s+', '', page.get_text())]
        assert len(pages) == 1, (tag,pages)
        page = pages[0]
        entry['pdf_page'] = page+1
        entry['file'] = f'reviews/humanizer-20261008/render/{tag}-revised-solution-page-{page+1}.png'
        doc[page].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(BOOK/entry['file'])
write_json(HERE/'visual_solution_pages.json', solution_pages)

outputs = {}
log_checks = []
for tag, check in pdf_checks['artifacts'].items():
    work = BOOK/'build'/tag
    assert not artifact_errors(work), tag
    assert sha256(work/'main.pdf') == check['pdf_sha256'], tag
    build = json.loads((work/'artifact.json').read_text())
    assert check['inputs'] == build['inputs'], tag
    warnings = [line for line in (work/'main.log').read_text().splitlines()
                if re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',line)]
    assert not warnings, (tag,warnings)
    log_checks.append(dict(artifact=tag, log_sha256=sha256(work/'main.log'),warnings=warnings))
    chapter = check['chapter']
    if chapter < 8:
        previous_output = previous[str(chapter)]['artifacts'][tag]
        relative = previous_output['path']
        target = WORKSPACE/relative
        if target.exists():
            assert sha256(target) in (previous_output['sha256'],check['pdf_sha256']), (tag,'output edited independently')
    else:
        relative = 'output/pdf/二轮/审阅样章/第08章_流体_文字修订底稿_待审阅.pdf'
        target = WORKSPACE/relative
        if target.exists():
            assert sha256(target) == check['pdf_sha256'], (tag,'draft edited independently')
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(work/'main.pdf',target)
    assert sha256(target) == check['pdf_sha256']
    outputs[tag] = dict(path=relative,sha256=check['pdf_sha256'],pages=check['pages'],
                        status='sample_reviewed' if chapter < 8 else 'review_pending')
write_json(HERE/'log_checks.json', log_checks)

visual = dict(completed_on='2026-10-08',scope='37张联系表覆盖全部15份PDF的363页；8章开篇、每章一处修改后的详解页及第3章分页处放大检查。联系表用于版面检查，不替代逐字物理复算。',
              findings=['第3章例3.5结尾曾单独占页，取消后续练习前的一处强制换页后解决。',
                        '所查看页面未见新增图文重叠、裁切或题号断裂。练习部分沿用原有作答留白。'],
              enlarged_solution_pages=solution_pages,artifacts={})
for tag,check in pdf_checks['artifacts'].items():
    paths = list(check['contact_sheets'])
    if 'training' not in tag:
        paths += [f'reviews/humanizer-20261008/render/{tag}-opening.png']
    paths += [x['file'] for x in solution_pages if x['chapter'] == check['chapter'] and 'training' not in tag]
    if tag == 'chapter-03-sample':
        paths += ['reviews/humanizer-20261008/render/ch03-after-page-32.png']
    visual['artifacts'][tag] = dict(pdf_sha256=check['pdf_sha256'],
                                  evidence_sha256={path:sha256(BOOK/path) for path in paths})
write_json(HERE/'visual_review.json', visual)

titles = {1:'运动学',2:'动力学',3:'静力学',4:'简谐振动',5:'万有引力',6:'刚体',7:'弹性体与机械波',8:'流体'}
prose_count = sum(x['edits'] for x in source['chapters'])
file_count = sum(x['files_changed'] for x in source['chapters'])
before_han = sum(x['han_before'] for x in source['chapters'])
after_han = sum(x['han_after'] for x in source['chapters'])
lines = ['# 二轮已编章节文字修订记录（2026-10-08）','',
         '本次调用 [humanizer](/Users/dongxingxi/.codex/skills/humanizer/SKILL.md) 和 [humanizer-zh](/Users/dongxingxi/.codex/skills/humanizer-zh/SKILL.md)，按中文物理讲义的语境改写套话、反复强调、模板过渡和编写安排的旁白。保留教学所需的概念区分，用具体的变量关系、适用条件和计算理由解释结论。','',
         f'范围为已编写的第1—8章，共修改{prose_count}处文字、{file_count}份源文件；另取消第3章练习前的一处强制换页。第1—7章更新审阅样章，第8章仅修订已有流体底稿，继续保持待内容审阅状态。','',
         '| 章节 | 文字修改处数 | 修订前/后汉字数 | 当前讲义或底稿 | 无解答训练版 |','|---|---:|---:|---|---|']
for entry in source['chapters']:
    n = entry['chapter'];tag = f'chapter-{n:02}-sample' if n < 8 else 'chapter-08-humanized-draft'
    lecture = outputs[tag]
    label = f"{lecture['pages']}页" + ('（待审阅底稿）' if n == 8 else '')
    lecture_link = f"[{label}]({(WORKSPACE/lecture['path']).as_posix()})"
    if n < 8:
        training = outputs[f'chapter-{n:02}-training-sample']
        training_link = f"[{training['pages']}页]({(WORKSPACE/training['path']).as_posix()})"
    else:
        training_link = '—'
    lines.append(f"| 第{n}章 {titles[n]} | {entry['edits']} | {entry['han_before']}/{entry['han_after']} | {lecture_link} | {training_link} |")
lines += ['',f'汉字数按各章已有TeX源文件的同一口径统计，由{before_han}增至{after_han}；各章均未减少。该计数包含原有图中文字，只用于检查文字量，不证明内容完整性，也不作为AI检测评分。','',
          '公式表达式、题号、交叉引用、插图调用均通过修订前后比对；绘图源码和独立排版文件未改动。第1—7章保留43例、105练、148份解答及206幅编号图，第8章保留6练及10图。解答步骤和原有适用条件均保留。','',
          '15份PDF均双遍编译成功，并通过结构、字体、引用、编号和日志检查；无溢出版面、缺字或未定义引用警告。7份训练版的可提取文本与原版一致。第5—7章沿用既有原资料模块范围复查文字量，均未低于原资料；本轮未重新进行逐源页内容验收或全量物理复算。','',
          '已查看全部PDF的联系表，并放大查看各章开篇、修改涉及的详解样页及第3章分页处。第2、6章各比修订前增加1页；第3章取消强制换页后仍为54页。','',
          'PDF使用工程现有XeLaTeX构建，同时调用[LaTeX编译技能](/Users/dongxingxi/.codex/plugins/cache/openai-bundled/latex/0.2.8/skills/latex-compile/SKILL.md)完成第8章构建核验。内置编辑器编译因多文件工程路径与系统字体读取权限未通过；这不影响已成功生成并检查的上述PDF。','',
          '最新输出位于 `output/pdf/二轮/审阅样章/`。上级二轮目录中的早期版本仍为历史文件；本次未进行全书发布。','',
          '- [逐处修改对照](文字修改对照.md)',
          '- [源文件与公式比对](source_checks.json)',
          '- [PDF检查](pdf_checks.json)',
          '- [版面审阅记录](visual_review.json)',
          '- [第5—7章模块文字量检查](module_volume_checks.json)',
          '- [修订前的章节审阅记录](previous_reviews.json)','']
(HERE/'README.md').write_text('\n'.join(lines))

common_evidence = ['README.md','文字修改对照.md','source_checks.json','changes.json','pdf_checks.json',
                   'visual_review.json','module_volume_checks.json','log_checks.json','native_editor_compile.json',
                   'latex_skill_compile.json','previous_reviews.json','before_status.json']
evidence = {f'reviews/humanizer-20261008/{name}':sha256(HERE/name) for name in common_evidence}
for chapter in range(1,8):
    old = previous[str(chapter)]
    tag = f'chapter-{chapter:02}-sample'
    train = f'chapter-{chapter:02}-training-sample'
    counts = {k:before_status['chapters'][str(chapter)][k] for k in ['examples','practices','solutions','figures']}
    chapter_change = source['chapters'][chapter-1]
    record = dict(status='sample_reviewed',completed_on='2026-10-08',revision='humanizer-20261008',
                  scope='既有内容审阅基础上的文字修订、公式与图源比对及本版PDF检查；未重新开展全量逐源页审阅。',
                  artifacts={tag:outputs[tag],train:outputs[train]},inputs=pdf_checks['artifacts'][tag]['inputs'],counts=counts,
                  prose_edits=chapter_change['edits'],layout_adjustments=chapter_change['layout_adjustments'],
                  previous_review='reviews/humanizer-20261008/previous_reviews.json',
                  prior_content_review=dict(completed_on=old['completed_on'],revision=old['revision'],
                                            source_review_scope=old.get('source_review_scope'),
                                            independent_physics_check_groups=old.get('independent_physics_check_groups'),
                                            evidence_sha256=old.get('evidence_sha256'),
                                            limits='这些证据绑定修订前版本；本版以不变量比对保留其公式、题目和图源，未重新运行历史物理复算。'),
                  visual_review=visual['artifacts'][tag],
                  model_limits=old.get('model_limits',[]),unresolved_findings_in_this_revision=[],
                  native_editor_compile='内置编辑器受多文件工程路径和系统字体权限限制；工程现有XeLaTeX双遍编译及PDF检查通过。',
                  evidence_sha256=evidence)
    write_json(BOOK/'reviews'/f'{tag}.json',record)
    current = status['chapters'][str(chapter)]
    if current.get('language_revision') != 'humanizer-20261008':
        status.setdefault('sample_revision_history',[]).append(dict(chapter=chapter,superseded_on='2026-10-08',
            reason='调用humanizer技能润色已有章节，保持物理表达与图源并更新当前PDF',previous_state=copy.deepcopy(current)))
    current.update(status='sample_reviewed',pages=outputs[tag]['pages'],verified_on='2026-10-08',language_revision='humanizer-20261008',
                   prior_content_review_on=old['completed_on'],
                   notes=f"文字修订{chapter_change['edits']}处，讲义{outputs[tag]['pages']}页、训练版{outputs[train]['pages']}页；例、练、解答及图数不变。源公式与绘图源码比对、双遍编译和本版PDF检查通过。既有内容审查保留为历史证据，本轮未重做全量物理复算或逐源页验收。见reviews/humanizer-20261008及对应样章记录。")

draft = outputs['chapter-08-humanized-draft']
status['chapters']['8'].update(status='review_pending',language_revision='humanizer-20261008',
    prose_revision_on='2026-10-08',draft_pages=draft['pages'],draft_artifact=draft['path'],
    notes='已有流体底稿完成6处文字修订，公式与图源未变，11页待审阅PDF编译及版面检查通过；逐源页与逐图内容验收仍待完成。')
write_json(status_path,status)
write_json(BOOK/'reviews/chapter-08-humanized-draft.json',dict(status='review_pending',completed_on='2026-10-08',
    scope='只完成既有底稿文字修订及本版PDF检查；内容验收未完成。',artifact=draft,
    inputs=pdf_checks['artifacts']['chapter-08-humanized-draft']['inputs'],prose_edits=6,evidence_sha256=evidence))

readme_path = BOOK/'README.md'
if not (HERE/'previous_book_README.md').exists():
    shutil.copy2(readme_path,HERE/'previous_book_README.md')
readme = (HERE/'previous_book_README.md').read_text()
for n in range(1,8):
    readme = readme.replace(f'## 第{n}章当前样章',f'## 第{n}章既有内容审查记录')
section = ['## 2026-10-08：已编章节文字修订','',
           '调用humanizer及humanizer-zh技能润色第1—8章已有文字，共135处文字修改；公式与图源保留，解答步骤未压缩。第1—7章最新审阅版PDF已更新，第8章继续为待内容审阅底稿。详见[本次文字修订记录](reviews/humanizer-20261008/README.md)。','',
           '| 章节 | 最新讲义页数 | 无解答版页数 | 状态 |','|---|---:|---:|---|']
for n in range(1,9):
    tag = f'chapter-{n:02}-sample' if n < 8 else 'chapter-08-humanized-draft'
    training_pages = outputs[f'chapter-{n:02}-training-sample']['pages'] if n < 8 else '—'
    section.append(f"| 第{n}章 {titles[n]} | {outputs[tag]['pages']} | {training_pages} | {'审阅样章' if n < 8 else '待内容审阅底稿'} |")
section += ['', '请使用 `output/pdf/二轮/审阅样章/` 内的当前PDF。下列较早的内容审查记录保留其当时的版本信息，本次输出与指纹由 `reviews/chapter-0N-sample.json` 绑定。','']
position = readme.index('构建命令：')
readme_path.write_text(readme[:position]+'\n'.join(section)+'\n'+readme[position:])

manifest = dict(completed_on='2026-10-08',revision='humanizer-20261008',prose_edits=prose_count,
                source_files_changed=file_count,layout_adjustments=1,
                artifacts=outputs,review_record=str((HERE/'README.md').relative_to(WORKSPACE)),
                ai_detector_score=None,formal_full_book_release=False)
write_json(WORKSPACE/'output/pdf/二轮/审阅样章/文字修订清单_20261008.json',manifest)
write_json(HERE/'delivery_checks.json',dict(status='passed',outputs=outputs,source_files_current=True,
    review_records_current=True,training_text_unchanged=True,chapter8_status='review_pending'))
print(json.dumps(dict(status='completed',prose_edits=prose_count,files_changed=file_count,
                      pdfs=len(outputs),pages=sum(x['pages'] for x in outputs.values()),
                      audit=str(HERE/'README.md')),ensure_ascii=False,indent=2))
