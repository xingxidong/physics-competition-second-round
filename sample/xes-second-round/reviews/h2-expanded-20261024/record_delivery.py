from pathlib import Path
import sys,json,hashlib,shutil
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors,fingerprints
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mode=sys.argv[1]if len(sys.argv)>1 else'verify'
load=lambda n:json.loads((R/n).read_text())
sources={p.name:sha(p)for p in sorted((B/'advanced').glob('h2*.tex'))}
reports=['content_checks.json','physics_checks.json','source_audit.json','package_checks.json','editorial_review.json','visual_review.json']
for n in reports:
    d=load(n);assert d['status']=='passed',n
    assert d['source_tex_sha256']==sources,('stale source',n)
pdfs=load('pdf_checks.json');package=load('package_checks.json');bundle=load('bundle_compile_checks.json')
assert bundle['status']=='passed'and bundle['zip_sha256']==package['sha256']
names={'unit-h2-sample':'高中物理竞赛二轮讲义_H2_热学_含详解.pdf','unit-h2-training-sample':'高中物理竞赛二轮训练_H2_热学_无解答.pdf'}
for tag,d in pdfs.items():
    assert d['status']=='passed'and not artifact_errors(B/'build'/tag),tag
    assert d['pdf_sha256']==sha(B/'build'/tag/'main.pdf')
    e=bundle['entry_points']['main'if tag.endswith('-sample')and'training'not in tag else'training']
    assert e['project_pdf_sha256']==d['pdf_sha256']
evidence=reports+['pdf_checks.json','bundle_compile_checks.json','visual_baseline.json']
counts={k:load('content_checks.json')[k]for k in ['examples','practices','solutions','figures','training_figures','levels']}
meta=dict(status='sample_reviewed',completed_on='2026-10-24',revision='h2-complete-20261024',
advanced_unit='H2',title='热学',scope='原高阶讲义物理页67–86，全部知识、27道编号题与全部分问。',
counts=counts,inputs=json.loads((B/'build/unit-h2-sample/artifact.json').read_text())['inputs'],
artifacts={tag:dict(path=str((O/names[tag]).relative_to(W)),sha256=d['pdf_sha256'],pages=d['pages'],figures=d['figure_count'],status='sample_reviewed')for tag,d in pdfs.items()},
editable_source=dict(path=str((O/package['path']).relative_to(W)),sha256=package['sha256'],files=package['files'],entry_points=package['entry_points']),
physics_checks=load('physics_checks.json')['count'],source_mapping=dict(path=str((R/'source_audit.json').relative_to(B)),problems=27,source_pages=20),
evidence_sha256={str((R/n).relative_to(B)):sha(R/n)for n in evidence},unresolved_findings=[],release_status='not_ready')
if mode=='prepare':
    (R/'prepared_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    print('Prepared metadata: 31/6 pages, 12 examples, 15 practices, 27 solutions, 62 lecture figures.')
elif mode=='copy':
    initial=load('initial_state.json')
    targets=[(B/'build'/tag/'main.pdf',O/names[tag])for tag in names]+[(R/package['path'],O/package['path'])]
    for src,dst in targets:
        assert str(dst.relative_to(W))not in initial['outputs'],'refuse previous output overwrite'
        shutil.copy2(src,dst);assert sha(src)==sha(dst)
    print('Copied two PDFs and editable ZIP to review delivery folder.')
elif mode=='verify':
    published=json.loads((B/'reviews/unit-h2-sample.json').read_text());assert published==meta
    initial=load('initial_state.json');errors=[]
    for rel,h in initial['protected'].items():
        if sha(W/rel)!=h:errors.append('protected source '+rel)
    for rel,h in initial['outputs'].items():
        if sha(W/rel)!=h:errors.append('prior output '+rel)
    for x in list(meta['artifacts'].values())+[meta['editable_source']]:
        if sha(W/x['path'])!=x['sha256']:errors.append('delivery '+x['path'])
    old=load('previous/chapter_status.json');new=json.loads((B/'chapter_status.json').read_text())
    for key in ['chapters','historical_chapters','release_status','formal_outputs_unchanged']:
        if old.get(key)!=new.get(key):errors.append('unrelated status '+key)
    assert new['advanced_units']['H1']==old['advanced_units']['H1']
    assert new['advanced_units']['H2']['status']=='sample_reviewed'
    assert new['release_status']=='not_ready'
    result=dict(status='passed'if not errors else'failed',protected_sources=len(initial['protected']),unchanged_previous_outputs=len(initial['outputs']),
    sources=sources,delivered=meta['artifacts'],editable=meta['editable_source'],evidence_sha256=meta['evidence_sha256'],errors=errors)
    (R/'final_delivery_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Final delivery:',result['status'],'protected sources',result['protected_sources'],'prior outputs',result['unchanged_previous_outputs'],errors)
    assert not errors
else:raise SystemExit('mode must be prepare, copy or verify')

