"""Bind all chapter25 evidence and deliver only the reviewed sample."""
from pathlib import Path
import hashlib,json,re,sys,zipfile
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import fingerprints,artifact_errors
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def deliver(src,dst):
    if dst.exists():assert sha(src)==sha(dst),f'Delivered file differs: {dst}'
    else:dst.write_bytes(src.read_bytes())
    assert sha(src)==sha(dst)
tex={p.name:sha(p) for p in sorted((B/'chapters').glob('ch25*.tex'))};assert len(tex)==9
assets={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch25').glob('*')) if p.is_file()}
assert len(assets)==6
for name in ['content_checks.json','physics_checks.json','source_audit.json']:
    x=read(H/name);assert x['status'] in ['passed','reviewed']
    assert x['source_tex_sha256']==tex and x['assets_sha256']==assets,f'Stale {name}'
content=read(H/'content_checks.json');physics=read(H/'physics_checks.json');audit=read(H/'source_audit.json')
assert [content[k] for k in ['examples','practices','solutions','figures','training_figures']]==[10,24,34,91,24]
assert content['levels']==dict(A=7,B=13,C=4) and physics['count']==203
assert audit['original_questions']==len(audit['original_question_mapping'])==3
assert len(audit['original_figures'])==audit['original_subfigures']==11
assert sha(W/audit['primary']['path'])==audit['primary']['sha256']
assert audit['primary']['theory_pages']==[131,132] and audit['primary']['practice_pages']==[213,214]
initial=read(H/'initial_state.json');allowed={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json','output/pdf/二轮/审阅样章/README.md'}
unchanged={}
for name,digest in initial.items():
    assert sha(H/'previous'/name)==digest
    if name not in allowed:
        assert sha(W/name)==digest,f'Unrelated source changed: {name}'
        unchanged[name]=digest
previous_outputs=read(H/'previous_outputs.json')
assert all(sha(W/n)==d for n,d in previous_outputs.items())
old=read(H/'previous/sample/xes-second-round/chapter_status.json');new=read(B/'chapter_status.json')
assert {k:v for k,v in old.items() if k!='chapters'}=={k:v for k,v in new.items() if k!='chapters'}
assert {k:v for k,v in old['chapters'].items() if k!='25'}=={k:v for k,v in new['chapters'].items() if k!='25'}
assert new['release_status']=='not_ready' and new['chapters']['25']['status']=='sample_reviewed'
write(H/'previous_chapters_check.json',dict(status='passed',unchanged_sources=unchanged,unchanged_outputs=previous_outputs,all_other_chapter_states_unchanged=True,release_status='not_ready'))
item=next(x for x in read(B/'book.json')['chapters'] if x['number']==25);inputs=fingerprints([item])
pdfs=read(H/'pdf_checks.json');visual=read(H/'visual_review.json')
assert visual['status']=='reviewed' and visual['unresolved_findings']==[]
artifacts={}
for tag,pages,figures,name in [
 ('chapter-25-sample',40,91,'高中物理竞赛二轮讲义_第25章_光的衍射_含详解.pdf'),
 ('chapter-25-training-sample',10,24,'高中物理竞赛二轮训练_第25章_光的衍射_无解答.pdf')]:
    work=B/'build'/tag;built=read(work/'artifact.json');result=pdfs[tag]
    assert not artifact_errors(work)
    assert built['successful_compile_passes']==2 and built['inputs']==inputs
    assert result['pages']==pages and result['figure_count']==figures and not result['errors'] and not result['white_text']
    digest=sha(work/'main.pdf')
    assert digest==built['pdf_sha256']==result['pdf_sha256']==visual['artifacts'][tag]['pdf_sha256']
    assert visual['artifacts'][tag]['reviewed_page_range_inclusive']==[1,pages]
    assert visual['artifacts'][tag]['reviewed_figure_range_inclusive']==[1,figures]
    deliver(work/'main.pdf',O/name)
    artifacts[tag]=dict(path=str((O/name).relative_to(W)),sha256=digest,pages=pages,figures=figures,status='sample_reviewed')
package=read(H/'package_checks.json');archive=H/package['path'];bundle=read(H/'bundle_compile_checks.json')
assert package['status']==bundle['status']=='passed' and sha(archive)==package['sha256']==bundle['zip_sha256']
assert [bundle['entry_points'][k]['pages'] for k in ['main','training']]==[40,10]
assert all(x['same_text_as_reviewed'] for x in bundle['entry_points'].values())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and len(z.namelist())==package['files']==21
    manifest=package['source_manifest'];assert json.loads(z.read('source-manifest.json'))==manifest
    for name,digest in manifest.items():
        assert hashlib.sha256(z.read(name)).hexdigest()==digest
        if name.startswith(('chapters/','assets/')) or name in ['style.tex','book.json']:assert sha(B/name)==digest
deliver(archive,O/archive.name)
render_hashes={str(p.relative_to(H)):sha(p) for p in sorted((H/'render').iterdir()) if p.suffix in ['.png','.jpg']}
write(H/'visual_evidence_sha256.json',dict(status='bound',artifacts={k:v['sha256'] for k,v in artifacts.items()},render_sha256=render_hashes))
source_hashes={}
for i in [131,132,213,214]:
    for ext in ['png','txt']:
        p=H/'source'/f'spring-{i}.{ext}';source_hashes[str(p.relative_to(H))]=sha(p)
for name in ['spring-213-six-masks.png','spring-213-mask-F-detail.png']:
    p=H/'source'/name;source_hashes[str(p.relative_to(H))]=sha(p)
write(H/'source_evidence_sha256.json',dict(status='bound',primary_sha256=audit['primary']['sha256'],reviewed_sources=source_hashes))
names=['README.md','SOURCE-README.md','prepare_review.py','prepare_references.py','inspect_mask.py','initial_state.json','previous_outputs.json',
 'source_audit.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json',
 'source_evidence_sha256.json','visual_evidence_sha256.json','previous_chapters_check.json','package_checks.json',
 'bundle_compile_checks.json','build_ch25.py','audit_sources.py','check_content.py','check_physics.py','check_pdf.py','package_sources.py','check_bundle.py','record_visual.py','record_delivery.py']
evidence={str((H/n).relative_to(B)):sha(H/n) for n in names}
record=dict(status='sample_reviewed',completed_on='2026-10-23',counts=dict(examples=10,practices=24,solutions=34,figures=91,training_figures=24),
 independent_physics_checks=203,inputs=inputs,artifacts=artifacts,editable_source=dict(path=str((O/archive.name).relative_to(W)),sha256=sha(archive),files=21),
 evidence_sha256=evidence,source_mapping=str((H/'source_audit.json').relative_to(B)),unresolved_findings=[],release_status='not_ready')
manifest_path=B/'reviews/chapter-25-sample.json';write(manifest_path,record)
checked=[]
for doc in [H/'README.md',O/'第25章交付清单.md',W/'README.md',B/'README.md',O/'README.md']:
    for target in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if target.startswith(('http://','https://')):continue
        if '25' not in target and doc not in [H/'README.md',O/'第25章交付清单.md']:continue
        p=Path(target) if target.startswith('/') else doc.parent/target
        if p.resolve()!=H/'final_delivery_checks.json':assert p.exists(),f'Broken link {doc} {target}'
        checked.append(str(p.resolve().relative_to(W)))
write(H/'final_delivery_checks.json',dict(status='passed',outputs=artifacts,editable_source=record['editable_source'],
 manifest=dict(path=str(manifest_path.relative_to(W)),sha256=sha(manifest_path)),evidence_sha256=evidence,
 chapter_status_sha256=sha(B/'chapter_status.json'),checked_links=checked,shared_style_unchanged=True,previous_chapters_unchanged=True,release_status='not_ready'))
assert all((W/n).exists() for n in checked)
print('Chapter 25 delivered: 40 + 10 pages; 91 + 24 figure appearances; 203 independent checks; 21 editable source files.')
print('PDFs, ZIP, evidence, links and prior chapter states verified; whole book remains not_ready.')
