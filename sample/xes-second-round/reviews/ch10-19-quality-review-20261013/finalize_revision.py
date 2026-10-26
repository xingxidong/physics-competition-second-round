"""Deliver the twenty reviewed PDFs after validating their current evidence."""
from pathlib import Path
import json, re, shutil, sys
import fitz

HERE=Path(__file__).resolve().parent
BOOK=HERE.parents[1]
WS=BOOK.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256, artifact_errors, write_json
from release import pdf_errors
read=lambda p:json.loads(p.read_text())
rel=lambda p:p.relative_to(BOOK).as_posix()
before=read(HERE/'before.json')
pdf=read(HERE/'pdf_checks.json')
math=read(HERE/'math_checks.json')
content=read(HERE/'content_checks.json')
visual=read(HERE/'visual_review.json')
assert pdf['status']==math['status']==content['status']==visual['status']=='passed'
assert math['regression_count']==719 and math['new_count']==68
assert sum(v['pages'] for v in pdf['artifacts'].values())==419
assert len(pdf['artifacts'])==20
assert content['totals']==dict(examples=91,practices=193,solutions=284)
state=read(BOOK/'chapter_status.json')
old_state=read(HERE/'previous/chapter_status.json')
assert state==old_state, 'Chapter states changed since preflight snapshot.'
assert state['release_status']=='not_ready'
for filename in ['style.tex','book.json','tools/build.py']:
    assert sha256(BOOK/filename)==before['10']['inputs'][filename]
for result,key in [(content,'source_tex_sha256'),(math,'source_sha256')]:
    for name,h in result[key].items():assert sha256(BOOK/'chapters'/name)==h,(key,name)
for name,h in visual['evidence_sha256'].items():assert sha256(BOOK/name)==h,name
assert len(read(HERE/'language_edits.json')['edits'])==14
plans=[]
for n in range(10,20):
    prev=HERE/f'previous/ch{n}/review.json'
    assert read(BOOK/f'reviews/chapter-{n}-sample.json')==read(prev)
    for tag,old in before[str(n)]['artifacts'].items():
        work=BOOK/'build'/tag
        v=pdf['artifacts'][tag]
        assert not artifact_errors(work),tag
        assert not pdf_errors(work/'main.pdf','training' not in tag),tag
        assert sha256(work/'main.pdf')==v['pdf_sha256']==visual['artifact_sha256'][tag],tag
        assert v['input_sha256']==read(work/'artifact.json')['inputs']
        assert v['input_sha256']=={name:sha256(BOOK/name) for name in v['input_sha256']}
        assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',(work/'main.log').read_text()),tag
        target=WS/old['path']
        assert sha256(target)==old['sha256'],'Delivery target changed: '+str(target)
        with fitz.open(work/'main.pdf') as d:
            text='\n'.join(p.get_text() for p in d)
            assert not re.search('[账帐帳]',text),tag
            assert len(d)==v['pages']
        plans.append((n,tag,work/'main.pdf',target,v))

# Everything above is read-only. Only this section updates the current outputs.
artifacts={}
for n,tag,source,target,v in plans:
    shutil.copy2(source,target)
    assert sha256(target)==v['pdf_sha256']
    artifacts[tag]=dict(path=target.relative_to(WS).as_posix(),sha256=v['pdf_sha256'],pages=v['pages'],figures=v['figures'],status='sample_reviewed')
notes={
10:'修正总熵/摩尔量因子及范德瓦耳斯计算，补近似适用条件。',
11:'补零频平移解、端板导向约束和热容计量对象。',
12:'区分干球与露点符号，展开等面积法的稳定外根与迭代。',
13:'按逸流条件修订压力并重算，补平均自由程验证。',
14:'明确偶极转动约束，补远场余项的量纲因子。',
15:'统一电容记号，明确切向力和力矩方向并检验抵消。',
16:'区分电源效率适用条件和霍尔边界，补低温积分推导。',
17:'补磁化长柱外场与远处边界，复核相对论运动稳定性。',
18:'补感应加速的实际电场边界，展开阻尼暂态实解。',
19:'修复角坐标编码，补贝塞尔递推及积分核验。'}
shared=['README.md','before.json','findings.md','content_checks.json','math_checks.json','pdf_checks.json','visual_review.json','language_edits.json','learning_routes.json','check_math.py','check_content.py','inspect_pdfs.py','prepare_delivery_records.py','finalize_revision.py']
for n in range(10,20):
    prev=HERE/f'previous/ch{n}/review.json'
    m=read(prev)
    tags=[f'chapter-{n}-sample',f'chapter-{n}-training-sample']
    v=pdf['artifacts'][tags[0]];tr=pdf['artifacts'][tags[1]]
    count=math['regression'][str(n)]['count']+math['new_by_chapter'][str(n)]
    m.update(status='sample_reviewed',completed_on='2026-10-13',revision='quality-review-20261013',scope='第10—19章当前源稿通读、定点修正、复算及两版版面复核；原始资料范围沿用前次记录，非全书正式发布。',artifacts={tag:artifacts[tag] for tag in tags},inputs=v['input_sha256'],independent_physics_checks=count,unresolved_findings=[])
    m['previous_review']=dict(path=rel(prev),sha256=sha256(prev),role='本轮修订前的源资料审查范围、原文落点与历史证据')
    m['source_review_scope']=dict(historical_review=m['previous_review'],current_revision=dict(record=rel(HERE/'content_checks.json'),source_tex_sha256={p:h for p,h in content['source_tex_sha256'].items() if p.startswith(f'ch{n}')}),limits='当前十章源稿全部审读；原始扫描资料完整性范围详见历史审阅，未宣称本轮逐页重审全部原件。')
    selected={p:h for p,h in visual['evidence_sha256'].items() if f'/ch{n}/' in p}
    m['visual_review']=dict(status='passed',reviewed_on='2026-10-13',artifact_sha256={tag:artifacts[tag]['sha256'] for tag in tags},pages_checked=dict(lecture=v['pages'],training=tr['pages']),figures_checked=v['figures'],method=visual['method'],high_resolution_pages=visual['chapters'][str(n)]['high_resolution_pages'],high_resolution_figures=visual['chapters'][str(n)]['high_resolution_figures'],evidence_sha256=selected,unresolved_findings=[])
    m['notes']=notes[n]+' 补学习和训练路线，按用户要求统一使用规范物理术语。'
    m['evidence_sha256']={rel(HERE/name):sha256(HERE/name) for name in shared}
    write_json(BOOK/f'reviews/chapter-{n}-sample.json',m)
    state['chapters'][str(n)].update(status='sample_reviewed',pages=v['pages'],training_pages=tr['pages'],verified_on='2026-10-13',language_style='规范、直接的物理术语；不用记账类比喻',notes=notes[n]+f' 本轮{count}项复算与定点核验通过，两版页面及全部图示检查。见reviews/ch10-19-quality-review-20261013。')

other=lambda s:{k:v for k,v in s['chapters'].items() if k not in map(str,range(10,20))}
assert other(state)==other(old_state)
assert {k:v for k,v in state.items() if k!='chapters'}=={k:v for k,v in old_state.items() if k!='chapters'}
write_json(BOOK/'chapter_status.json',state)
for n,tag,source,target,v in plans:
    m=read(BOOK/f'reviews/chapter-{n}-sample.json')
    assert sha256(source)==sha256(target)==m['artifacts'][tag]['sha256']
    assert m['inputs']=={name:sha256(BOOK/name) for name in m['inputs']}
    for name,h in m['evidence_sha256'].items():assert sha256(BOOK/name)==h
write_json(HERE/'delivery_checks.json',dict(status='passed',completed_on='2026-10-13',artifacts=artifacts,total_pages=419,total_figures=276,counts=content['totals'],regression_checks=719,new_targeted_checks=68,ledger_metaphors_removed_in_source_and_pdf=True,language_edits=14,review_sha256={str(n):sha256(BOOK/f'reviews/chapter-{n}-sample.json') for n in range(10,20)},chapter_status_sha256=sha256(BOOK/'chapter_status.json'),other_chapter_states_preserved=True,shared_style_and_build_preserved=True,formal_release_status=state['release_status'],evidence_sha256={rel(HERE/name):sha256(HERE/name) for name in shared}))
print(json.dumps(dict(status='passed',pdf_count=len(artifacts),pages=419,figures=276,checks=787,formal_release_status=state['release_status']),ensure_ascii=False))
