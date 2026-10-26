"""Deliver only current, checked, visually reviewed chapter26 artifacts."""
from pathlib import Path
import hashlib,json,re,sys,zipfile
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import fingerprints,artifact_errors
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def deliver(src,dst):
 if dst.exists():assert sha(src)==sha(dst),f'Delivered version differs: {dst}'
 else:dst.write_bytes(src.read_bytes())
 assert sha(src)==sha(dst)
tex={p.name:sha(p) for p in sorted((B/'chapters').glob('ch26*.tex'))};assert len(tex)==9
assets={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch26').glob('*')) if p.is_file()};assert len(assets)==5
for name in ['content_checks.json','physics_checks.json','source_audit.json']:
 x=read(H/name);assert x['status'] in ['passed','reviewed']
 assert x['source_tex_sha256']==tex and x['assets_sha256']==assets,f'Stale {name}'
content=read(H/'content_checks.json');physics=read(H/'physics_checks.json');audit=read(H/'source_audit.json')
assert [content[k] for k in ['examples','practices','solutions','figures','training_figures']]==[8,18,26,70,18]
assert content['levels']==dict(A=5,B=10,C=3) and physics['count']==107
assert audit['original_questions']==len(audit['original_question_mapping'])==3
assert len(audit['original_figures'])==audit['original_figure_objects']==6
assert audit['primary']['theory_pages']==list(range(133,143)) and audit['primary']['practice_pages']==[215,216]
assert sha(W/audit['primary']['path'])==audit['primary']['sha256']
assert all(sha(W/x['path'])==x['sha256'] for x in audit['secondary']+audit['first_round_deduplication'])
initial=read(H/'initial_state.json');allowed={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json','output/pdf/二轮/审阅样章/README.md'}
unchanged={}
for name,digest in initial.items():
 assert sha(H/'previous'/name)==digest
 if name not in allowed:assert sha(W/name)==digest,f'Unrelated file changed: {name}';unchanged[name]=digest
previous_outputs=read(H/'previous_outputs.json');assert all(sha(W/n)==d for n,d in previous_outputs.items())
old=read(H/'previous/sample/xes-second-round/chapter_status.json');new=read(B/'chapter_status.json')
assert {k:v for k,v in old.items() if k!='chapters'}=={k:v for k,v in new.items() if k!='chapters'}
assert {k:v for k,v in old['chapters'].items() if k!='26'}=={k:v for k,v in new['chapters'].items() if k!='26'}
assert new['release_status']=='not_ready' and new['chapters']['26']['status']=='sample_reviewed'
write(H/'previous_chapters_check.json',dict(status='passed',unchanged_sources=unchanged,unchanged_outputs=previous_outputs,all_other_chapter_states_unchanged=True,release_status='not_ready'))
item=next(x for x in read(B/'book.json')['chapters'] if x['number']==26);inputs=fingerprints([item])
pdfs=read(H/'pdf_checks.json');visual=read(H/'visual_review.json');assert visual['status']=='reviewed' and visual['unresolved_findings']==[]
artifacts={}
for tag,figures,name in [('chapter-26-sample',70,'高中物理竞赛二轮讲义_第26章_物理光学_含详解.pdf'),('chapter-26-training-sample',18,'高中物理竞赛二轮训练_第26章_物理光学_无解答.pdf')]:
 work=B/'build'/tag;built=read(work/'artifact.json');result=pdfs[tag];pages=result['pages']
 assert not artifact_errors(work)
 assert built['successful_compile_passes']==2 and built['inputs']==inputs
 assert result['figure_count']==figures and not result['errors'] and not result['white_text']
 digest=sha(work/'main.pdf');v=visual['artifacts'][tag]
 assert digest==built['pdf_sha256']==result['pdf_sha256']==v['pdf_sha256']
 assert v['reviewed_page_range_inclusive']==[1,pages] and v['reviewed_figure_range_inclusive']==[1,figures]
 deliver(work/'main.pdf',O/name)
 artifacts[tag]=dict(path=str((O/name).relative_to(W)),sha256=digest,pages=pages,figures=figures,status='sample_reviewed')
assert new['chapters']['26']['pages']==artifacts['chapter-26-sample']['pages']
assert new['chapters']['26']['training_pages']==artifacts['chapter-26-training-sample']['pages']
package=read(H/'package_checks.json');archive=H/package['path'];bundle=read(H/'bundle_compile_checks.json')
assert package['status']==bundle['status']=='passed' and sha(archive)==package['sha256']==bundle['zip_sha256']
for entry,tag in [('main','chapter-26-sample'),('training','chapter-26-training-sample')]:
 assert bundle['entry_points'][entry]['pages']==artifacts[tag]['pages'] and bundle['entry_points'][entry]['same_text_as_reviewed']
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==package['files']==20
 manifest=package['source_manifest'];assert json.loads(z.read('source-manifest.json'))==manifest
 for name,digest in manifest.items():
  assert hashlib.sha256(z.read(name)).hexdigest()==digest
  if name.startswith(('chapters/','assets/')) or name in ['style.tex','book.json']:assert sha(B/name)==digest
deliver(archive,O/archive.name)
render_hashes={str(p.relative_to(H)):sha(p) for p in sorted((H/'render').iterdir()) if p.suffix in ['.png','.jpg']}
write(H/'visual_evidence_sha256.json',dict(status='bound',artifacts={k:v['sha256'] for k,v in artifacts.items()},render_sha256=render_hashes))
source_hashes={}
for prefix,pages in [('spring',list(range(133,143))+[215,216]),('dati-matter',[147,148]),('cui-matter',[272,273,274,275])]:
 for i in pages:
  for ext in ['png','txt']:
   p=H/'source'/f'{prefix}-{i:03d}.{ext}';source_hashes[str(p.relative_to(H))]=sha(p)
write(H/'source_evidence_sha256.json',dict(status='bound',primary_sha256=audit['primary']['sha256'],reviewed_sources=source_hashes))
names=['README.md','SOURCE-README.md','prepare_review.py','prepare_references.py','initial_state.json','previous_outputs.json','source_audit.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','source_evidence_sha256.json','visual_evidence_sha256.json','previous_chapters_check.json','package_checks.json','bundle_compile_checks.json','build_ch26.py','audit_sources.py','check_content.py','check_physics.py','check_pdf.py','package_sources.py','check_bundle.py','record_visual.py','record_delivery.py']
evidence={str((H/n).relative_to(B)):sha(H/n) for n in names}
record=dict(status='sample_reviewed',completed_on='2026-10-23',counts=dict(examples=8,practices=18,solutions=26,figures=70,training_figures=18),independent_physics_checks=107,inputs=inputs,artifacts=artifacts,editable_source=dict(path=str((O/archive.name).relative_to(W)),sha256=sha(archive),files=20),evidence_sha256=evidence,source_mapping=str((H/'source_audit.json').relative_to(B)),unresolved_findings=[],release_status='not_ready')
manifest_path=B/'reviews/chapter-26-sample.json';write(manifest_path,record)
checked=[]
for doc in [H/'README.md',O/'第26章交付清单.md',W/'README.md',B/'README.md',O/'README.md']:
 for target in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  if target.startswith(('http://','https://')):continue
  if '26' not in target and doc not in [H/'README.md',O/'第26章交付清单.md']:continue
  p=Path(target) if target.startswith('/') else doc.parent/target
  if p.resolve()!=H/'final_delivery_checks.json':assert p.exists(),f'Broken link: {doc} {target}'
  checked.append(str(p.resolve().relative_to(W)))
write(H/'final_delivery_checks.json',dict(status='passed',outputs=artifacts,editable_source=record['editable_source'],manifest=dict(path=str(manifest_path.relative_to(W)),sha256=sha(manifest_path)),evidence_sha256=evidence,chapter_status_sha256=sha(B/'chapter_status.json'),checked_links=checked,shared_style_unchanged=True,previous_chapters_unchanged=True,release_status='not_ready'))
assert all((W/n).exists() for n in checked)
print('Chapter 26 delivered; PDFs, ZIP, 107 physics checks, visual evidence, links and protected chapter states verified.')
