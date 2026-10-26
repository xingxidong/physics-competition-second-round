"""Record derived fingerprints after the manual chapter and visual review."""
from pathlib import Path
import sys,json,shutil,zipfile
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import sha256,fingerprints,artifact_errors,write_json
def read(p):return json.loads(p.read_text())
item=next(x for x in read(B/'book.json')['chapters'] if x['number']==21)
inputs=fingerprints([item]);checks=read(H/'pdf_checks.json');physics=read(H/'physics_checks.json')
assert physics['status']=='passed' and physics['count']==90
for name in ['physics_checks.json','content_checks.json','source_audit.json']:
    data=read(H/name)
    for tex,digest in data['source_tex_sha256'].items():assert sha256(B/'chapters'/tex)==digest,(name,tex)
visual=read(H/'visual_review.json');assert visual['status']=='passed' and not visual['unresolved_findings']
assert visual['lecture_figures_reviewed']==list(range(1,83))
assert visual['training_figures_reviewed']==list(range(1,25))
evidence_images={str(p.relative_to(H)):sha256(p) for p in sorted((H/'render').glob('*')) if p.is_file()}
write_json(H/'visual_evidence_sha256.json',evidence_images)
artifacts={}
for tag,title in [('chapter-21-sample','高中物理竞赛二轮讲义_第21章_光波与光线_含详解.pdf'),
                  ('chapter-21-training-sample','高中物理竞赛二轮训练_第21章_光波与光线_无解答.pdf')]:
    work=B/'build'/tag;data=checks[tag];assert not artifact_errors(work) and not data['errors']
    assert data['pdf_sha256']==visual['pdf_sha256'][tag]==sha256(work/'main.pdf')
    target=O/title;assert not target.exists(),target
    shutil.copy2(work/'main.pdf',target);assert sha256(target)==data['pdf_sha256']
    artifacts[tag]=dict(path=str(target.relative_to(W)),sha256=sha256(target),pages=data['pages'],
        figures=data['figure_count'],status='sample_reviewed')
zip_path=O/'第21章_可编辑TeX与TikZ源码.zip'
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    for p in sorted((B/'chapters').glob('ch21*.tex')):assert z.read('chapters/'+p.name)==p.read_bytes()
    assert z.read('style.tex')==(B/'style.tex').read_bytes()
previous=read(H/'previous/chapter_status.json');current=read(B/'chapter_status.json')
assert current['release_status']==previous['release_status']=='not_ready'
assert current['chapters']['21']['status']=='sample_reviewed'
for key,value in previous['chapters'].items():
    if key!='21':assert current['chapters'][key]==value,key
for key,value in previous.items():
    if key!='chapters':assert current[key]==value,key
assert sha256(B/'style.tex')=='4b402b0aac0e9a5897146852243d667394b72f2523ed3a70303ceb3725a1b814'
write_json(H/'previous_chapters_check.json',dict(status='passed',other_chapter_states_unchanged=True,
    shared_style_unchanged=True,release_status='not_ready'))
evidence_names=['source_audit.json','content_checks.json','physics_checks.json','pdf_checks.json',
    'visual_review.json','visual_evidence_sha256.json','visual-page-comparison.json',
    'previous_chapters_check.json','README.md','check_physics.py','check_content.py','check_pdf.py']
evidence={str((H/n).relative_to(B)):sha256(H/n) for n in evidence_names}
record=dict(status='sample_reviewed',completed_on='2026-10-21',
    counts=dict(examples=10,practices=24,solutions=34,figures=82,training_figures=24),
    independent_physics_checks=90,inputs=inputs,artifacts=artifacts,
    editable_source=dict(path=str(zip_path.relative_to(W)),sha256=sha256(zip_path)),
    evidence_sha256=evidence,source_review_scope=str((H/'source_audit.json').relative_to(B)),
    unresolved_findings=[],release_status='not_ready')
write_json(B/'reviews/chapter-21-sample.json',record)
for path,digest in evidence.items():assert sha256(B/path)==digest
print('Delivered:',[(k,v['pages'],v['figures']) for k,v in artifacts.items()])
print('Source package checked; all fingerprints current; other chapter states and shared style unchanged.')
