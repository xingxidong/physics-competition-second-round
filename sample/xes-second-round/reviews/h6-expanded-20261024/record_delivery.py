from pathlib import Path
import sys,json,hashlib,shutil
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mode=sys.argv[1]if len(sys.argv)>1 else'verify'
load=lambda n:json.loads((R/n).read_text())
sources={p.name:sha(p)for p in sorted((B/'advanced').glob('h6*.tex'))}
reports=['content_checks.json','physics_checks.json','source_audit.json','package_checks.json','editorial_review.json','visual_review.json']
for n in reports:
 d=load(n);assert d['status']=='passed',n
 assert d['source_tex_sha256']==sources,('stale source',n)
pdfs=load('pdf_checks.json');package=load('package_checks.json');bundle=load('bundle_compile_checks.json')
assert bundle['status']=='passed'and bundle['zip_sha256']==package['sha256']
names={'unit-h6-sample':'高中物理竞赛二轮讲义_H6_近代物理_含详解.pdf','unit-h6-training-sample':'高中物理竞赛二轮训练_H6_近代物理_无解答.pdf'}
for tag,d in pdfs.items():
 assert d['status']=='passed'and not artifact_errors(B/'build'/tag),tag
 assert d['pdf_sha256']==sha(B/'build'/tag/'main.pdf')
 e=bundle['entry_points']['training'if'training'in tag else'main']
 assert e['project_pdf_sha256']==d['pdf_sha256'],('stale bundle reference',tag)
evidence=reports+['pdf_checks.json','bundle_compile_checks.json']
counts={k:load('content_checks.json')[k]for k in ['examples','practices','solutions','figures','training_figures','levels']}
meta=dict(status='sample_reviewed',completed_on='2026-10-24',revision='h6-complete-20261024',
advanced_unit='H6',title='近代物理',scope='原高阶讲义物理页191–221，共31页，全部18道原题及分问编为11例7练，另补7练；Born刚性、入射能量、热约束与自伴定义域均明示。',
counts=counts,inputs=json.loads((B/'build/unit-h6-sample/artifact.json').read_text())['inputs'],
artifacts={tag:dict(path=str((O/names[tag]).relative_to(W)),sha256=d['pdf_sha256'],pages=d['pages'],figures=d['figure_count'],status='sample_reviewed')for tag,d in pdfs.items()},
editable_source=dict(path=str((O/package['path']).relative_to(W)),sha256=package['sha256'],files=package['files'],entry_points=package['entry_points']),
physics_checks=load('physics_checks.json')['count'],source_mapping=dict(path=str((R/'source_audit.json').relative_to(B)),problems=18,source_pages=31),
evidence_sha256={str((R/n).relative_to(B)):sha(R/n)for n in evidence},unresolved_findings=[],release_status='not_ready')
if mode=='prepare':
 (R/'prepared_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
 print('Prepared H6 metadata from final reports: 11 examples, 14 practices, 25 solutions, 65 figures.')
elif mode=='copy':
 initial=load('initial_state.json')
 targets=[(B/'build'/tag/'main.pdf',O/names[tag])for tag in names]+[(R/package['path'],O/package['path'])]
 for src,dst in targets:
  assert str(dst.relative_to(W))not in initial['outputs'],'refuse previous output overwrite'
  shutil.copy2(src,dst);assert sha(src)==sha(dst)
 print('Copied H6 PDFs and editable ZIP.')
elif mode=='verify':
 published=json.loads((B/'reviews/unit-h6-sample.json').read_text());assert published==meta
 initial=load('initial_state.json');errors=[]
 for rel,h in initial['protected'].items():
  if sha(W/rel)!=h:errors.append('protected source '+rel)
 for rel,h in initial['outputs'].items():
  if sha(W/rel)!=h:errors.append('prior output '+rel)
 for a in list(meta['artifacts'].values())+[meta['editable_source']]:
  if sha(W/a['path'])!=a['sha256']:errors.append('delivery '+a['path'])
 old=load('previous/chapter_status.json');new=json.loads((B/'chapter_status.json').read_text())
 for key in set(old)|set(new):
  if key=='advanced_units':continue
  if old.get(key)!=new.get(key):errors.append('unrelated status '+key)
 for key,val in old['advanced_units'].items():
  if key!='H6'and new['advanced_units'].get(key)!=val:errors.append('unrelated advanced status '+key)
 assert new['advanced_units']['H6']['status']=='sample_reviewed'and new['release_status']=='not_ready'
 result=dict(status='passed'if not errors else'failed',protected_sources=len(initial['protected']),unchanged_previous_outputs=len(initial['outputs']),
 sources=sources,delivered=meta['artifacts'],editable=meta['editable_source'],evidence_sha256=meta['evidence_sha256'],errors=errors)
 (R/'final_delivery_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('Final delivery:',result['status'],'protected sources',result['protected_sources'],'prior outputs',result['unchanged_previous_outputs'],errors)
 assert not errors
else:raise SystemExit('mode must be prepare, copy or verify')
