"""Deliver only the eight revised samples after mathematical and visual preflight."""
from pathlib import Path
import json,re,shutil,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];WS=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256,fingerprints,artifact_errors,write_json
from release import pdf_errors
before=json.loads((HERE/'before.json').read_text());pdf=json.loads((HERE/'pdf_checks.json').read_text());math=json.loads((HERE/'math_checks.json').read_text());content=json.loads((HERE/'content_checks.json').read_text());visual=json.loads((HERE/'visual_review.json').read_text())
assert pdf['status']==math['status']==content['status']==visual['status']=='passed'
assert math['existing_checks']==377 and math['new_targeted_checks']==55
assert all(f['status']=='closed' for f in content['findings'])
assert sum(v['pages'] for v in pdf['artifacts'].values())==163
state=json.loads((BOOK/'chapter_status.json').read_text());old_state=json.loads((HERE/'previous/chapter_status.json').read_text())
other=lambda st:{k:v for k,v in st['chapters'].items() if k not in ['11','12','13','14']}
assert other(state)==other(old_state)
assert state['release_status']=='not_ready'
assert sha256(BOOK/'style.tex')==before['style_sha256']
for n,v in before['unaffected_09_10'].items():
    assert sha256(BOOK/f'reviews/chapter-{int(n):02d}-sample.json')==v['manifest_sha256']
    for rel,h in v['inputs'].items():assert sha256(BOOK/rel)==h
    for a in v['artifacts'].values():assert sha256(WS/a['path'])==a['sha256']
plans=[]
for n in range(11,15):
    previous=json.loads((HERE/f'previous/chapter-{n:02d}-sample.json').read_text())
    for tag,a in previous['artifacts'].items():
        work=BOOK/'build'/tag;v=pdf['artifacts'][tag]
        assert not artifact_errors(work)
        assert not pdf_errors(work/'main.pdf','training' not in tag)
        assert sha256(work/'main.pdf')==v['pdf_sha256']==visual['artifact_sha256'][tag]
        assert v['input_sha256']==json.loads((work/'artifact.json').read_text())['inputs']
        assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',(work/'main.log').read_text())
        plans.append((n,tag,work/'main.pdf',WS/a['path'],v))
for rel,h in visual['evidence_sha256'].items():assert sha256(BOOK/rel)==h
for name,h in content['source_tex_sha256'].items():assert sha256(BOOK/'chapters'/name)==h
# Preflight is complete. Copy all reviewed outputs and bind updated manifests.
artifacts={}
for n,tag,source,target,v in plans:
    shutil.copy2(source,target);assert sha256(target)==v['pdf_sha256']
    artifacts[tag]=dict(path=target.relative_to(WS).as_posix(),sha256=v['pdf_sha256'],pages=v['pages'],figures=v['figures'],status='sample_reviewed')
new_counts={11:3,12:0,13:22,14:30}
notes={11:'练11.17修正速度求导符号并补邻位移与周期平均。',12:'明确潜热随升温降低、随降温增大的适用条件。',13:'补Γ/erfc背景及高斯矩，展开涨落、尾部概率、三次势与有限和推导。',14:'补场能及多极、稳定性、球面边界积分的步骤，重绘散度/旋度、极化三阶段、旋转主轴图。'}
rel=lambda p:p.relative_to(BOOK).as_posix()
shared=['README.md','before.json','content_checks.json','math_checks.json','pdf_checks.json','visual_review.json','check_math.py','inspect_pdfs.py','finalize_revision.py']
for n in range(11,15):
    prev_path=HERE/f'previous/chapter-{n:02d}-sample.json';m=json.loads(prev_path.read_text())
    tags=[f'chapter-{n:02d}-sample',f'chapter-{n:02d}-training-sample'];v=pdf['artifacts'][tags[0]];tr=pdf['artifacts'][tags[1]]
    m.update(status='sample_reviewed',completed_on='2026-10-12',revision='quality-restoration-20261012',scope='在既有审阅样章上定点回修；本次核对修改推导、原图关系及两版版面，非重新穷尽审查所有原件，非全书正式发布。',artifacts={tag:artifacts[tag] for tag in tags},inputs=v['input_sha256'],independent_physics_checks=math['existing_check_counts'][str(n)]+new_counts[n],unresolved_findings=[])
    m['previous_review']=dict(path=rel(prev_path),sha256=sha256(prev_path),role='保留修改前的原资料审查范围与证据')
    m['source_review_scope']['historical_record']=m['source_review_scope']['record']
    m['source_review_scope']['record']=rel(HERE/'content_checks.json')
    m['source_review_scope']['revision_limits']='本次逐项复核所修改内容；完整原资料范围沿用修改前审阅，不能据此宣称本次逐页重新核对全部原件。'
    selected={p:h for p,h in visual['evidence_sha256'].items() if f'/ch{n:02d}/' in p}
    m['visual_review']=dict(status='passed',reviewed_on='2026-10-12',artifact_sha256={tag:artifacts[tag]['sha256'] for tag in tags},pages_checked=dict(lecture=v['pages'],training=tr['pages']),figures_checked=v['figures'],method='两版全部页面图集查看，修改处公式及三幅重绘图另作放大；其余图形沿用历史细查并核对当前页面布局。',detail_pages=v['detail_pages'],evidence_sha256=selected,unresolved_findings=[])
    m['evidence_sha256']={rel(HERE/name):sha256(HERE/name) for name in shared}
    write_json(BOOK/f'reviews/chapter-{n:02d}-sample.json',m)
    entry=state['chapters'][str(n)]
    entry.update(status='sample_reviewed',pages=v['pages'],training_pages=tr['pages'],verified_on='2026-10-12',notes=notes[n]+f' 本轮{math["existing_check_counts"][str(n)]}项原有复算及{new_counts[n]}项新增定点核验通过，两版版面复查。见reviews/ch11-14-quality-revision-20261012。')
write_json(BOOK/'chapter_status.json',state)
assert other(state)==other(old_state)
write_json(HERE/'delivery_checks.json',dict(status='passed',artifacts=artifacts,review_sha256={str(n):sha256(BOOK/f'reviews/chapter-{n:02d}-sample.json') for n in range(11,15)},original_issue_groups_closed=5,existing_checks=377,new_targeted_checks=55,unaffected_09_10_preserved=True,other_chapter_states_preserved=True,style_preserved=True,formal_release_status=state['release_status']))
print(json.dumps({tag:{'pages':a['pages'],'sha256':a['sha256']} for tag,a in artifacts.items()},ensure_ascii=False,indent=2))
