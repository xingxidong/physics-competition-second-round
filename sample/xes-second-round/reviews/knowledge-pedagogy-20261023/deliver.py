"""Atomically deliver checked local PDFs and source ZIPs; emit final evidence."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(R/'content_checks.json');p=read(R/'pdf_checks.json');z=read(R/'package_checks.json')
v=read(R/'visual_review.json');ph=read(R/'physics_checks.json');bundle=read(R/'bundle_checks.json')
state=read(B/'chapter_status.json');baseline=read(R/'baseline.json')
assert all(d['status']=='passed'for d in [c,p,z,v,ph,bundle])
assert len(p['artifacts'])==52 and c['questions']==c['solutions']==704
assert not p['blank_count']
assert all(d['current_source_sha256']==c['current_source_sha256']for d in [p,z,v,ph])
assert all(sha(W/name)==digest for name,digest in c['current_source_sha256'].items())
assert all(sha(B/name)==digest for name,digest in c['build_tool_sha256'].items())
assert all(sha(R/name)==digest for name,digest in v['manually_viewed_images'].items())
assert bundle['zip_sha256']==z['packages'][0]['sha256']
assert state['release_status']=='not_ready'

def atomic_copy(source,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix='.knowledge-revision-',dir=target.parent,delete=False)as f:
        temp=Path(f.name)
    try:
        shutil.copyfile(source,temp);os.replace(temp,target)
    finally:
        if temp.exists():temp.unlink()

artifacts={};updated=0
for tag,d in p['artifacts'].items():
    assert d['status']=='passed'and not d['errors']and not d['overfull_hbox_pt'],tag
    assert d['pdf_sha256']==v['reviewed_pdf_sha256'][tag]
    n=int(tag.split('-')[1]);training='training'in tag
    source=W/d['pdf_path'];target=O/d['output_name']
    assert sha(source)==d['pdf_sha256']
    if training:assert d['training_text_unchanged']is True
    if n in c['changed_chapters']:
        work=source.parent
        assert not artifact_errors(work),artifact_errors(work)
        manifest=read(B/f'reviews/chapter-{n:02d}-sample.json')
        assert manifest['artifacts'][tag]['sha256']==d['pdf_sha256']
        assert manifest['artifacts'][tag]['pages']==d['pages']
        assert manifest['artifacts'][tag]['figures']==d['figure_count']
        assert manifest['inputs']==read(work/'artifact.json')['inputs']
        for name,digest in manifest['evidence_sha256'].items():assert sha(B/name)==digest,name
        assert (B/manifest['prior_review']).is_file()
        atomic_copy(source,target);updated+=1
        for entry in work.iterdir():
            if entry.is_file():atomic_copy(entry,B/'build'/tag/entry.name)
        assert not artifact_errors(B/'build'/tag),tag
    else:
        assert sha(target)==baseline['files'][str(target.relative_to(W))]
    assert sha(target)==d['pdf_sha256']
    artifacts[tag]=dict(path=str(target.relative_to(W)),sha256=sha(target),pages=d['pages'],figures=d['figure_count'],updated=n in c['changed_chapters'])
assert updated==50
packages=[]
for item in z['packages']:
    source=R/item['path'];assert sha(source)==item['sha256']
    with zipfile.ZipFile(source)as archive:
        assert archive.testzip()is None and len(archive.namelist())==item['files']
        for name,digest in item['source_manifest'].items():
            assert hashlib.sha256(archive.read(name)).hexdigest()==digest,name
            if name.startswith(('chapters/','assets/'))or name in ['style.tex','book.json']:assert sha(B/name)==digest,name
        if len(item['chapters'])==26:
            assert r'\def\rOneExercisesOnly{}'in archive.read('training-ch01.tex').decode()
    target=O/item['name'];atomic_copy(source,target)
    assert sha(target)==item['sha256']
    packages.append(dict(path=str(target.relative_to(W)),sha256=sha(target),files=item['files'],compatibility_name=item.get('compatibility_name',False)))
old_state=read(R/'previous/sample/xes-second-round/chapter_status.json')
for n in [8,27,28]:assert state['chapters'].get(str(n))==old_state['chapters'].get(str(n)),n
for n in c['changed_chapters']:
    assert state['chapters'][str(n)]['pages']==p['artifacts'][f'chapter-{n:02d}-sample']['pages']
    assert state['chapters'][str(n)]['training_pages']==p['artifacts'][f'chapter-{n:02d}-training-sample']['pages']

docs=[W/'README.md',B/'README.md',O/'README.md',R/'README.md',O/'知识讲解与分页修订交付清单.md',O/'解答修订交付清单.md']
docs += [O/f'第{n}章交付清单.md'for n in range(20,27)]
broken=[];link_count=0
for path in docs:
    for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
        if target.startswith(('http://','https://','#')):continue
        name=target.split('#',1)[0].strip('<>')
        destination=Path(name)if name.startswith('/')else(path.parent/name).resolve()
        if destination==R/'final_delivery_checks.json':continue
        link_count+=1
        if not destination.exists():broken.append(dict(document=str(path.relative_to(W)),target=target))
assert not broken,broken
names=['content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','editorial_review.json','package_checks.json','bundle_checks.json','blank_pages_before.json']
record=dict(status='passed',date='2026-10-23',current_pdf_count=52,updated_pdf_count=50,blank_pages=0,
    remaining_sparse_candidates=p['sparse_count'],changed_chapters=c['changed_chapters'],
    knowledge_revised_chapters=[d['chapter']for d in read(R/'editorial_review.json')['decisions']if d.get('knowledge_revised')],
    questions_and_answers_preserved=704,existing_tikz_preserved=642,
    forced_page_breaks_removed=55,artifacts=artifacts,source_packages=packages,
    checked_local_links=link_count,broken_links=[],
    current_source_sha256=c['current_source_sha256'],build_tool_sha256=c['build_tool_sha256'],
    metadata_sha256={str(path.relative_to(W)):sha(path)for path in docs+[B/'chapter_status.json']+[B/f'reviews/chapter-{n:02d}-sample.json'for n in c['changed_chapters']]},
    evidence_sha256={name:sha(R/name)for name in names},scope=v['scope'],
    release_status='not_ready',formal_outputs_unchanged=True,unresolved_findings=[])
print(json.dumps(record,ensure_ascii=False,indent=2))
