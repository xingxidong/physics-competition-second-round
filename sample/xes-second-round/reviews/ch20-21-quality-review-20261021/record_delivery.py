"""Bind reviewed evidence to the exact PDFs and editable source packages."""
from pathlib import Path
import hashlib,json,re,shutil,sys,zipfile
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import fingerprints,artifact_errors

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def bound(mapping):
    for name,digest in mapping.items():
        p=B/'chapters'/name if '/' not in name else B/name
        assert sha(p)==digest,('stale source evidence',name)

initial=read(H/'initial_audit.json');content=read(H/'content_checks.json')
pdf=read(H/'pdf_checks.json');visual=read(H/'visual_review.json')
packages=read(H/'package_checks.json');extra=read(H/'additional_physics_checks.json')
assert visual['status']=='passed' and visual['unresolved_findings']==[]
assert extra['status']=='passed' and extra['count']==len(extra['checks'])==9
assert all(x['passed'] for x in extra['checks']);bound(extra['source_tex_sha256'])
assert read(H/'source_retention.json')['status']=='passed'
assert len(pdf)==4
for n in (20,21):
    c=content[str(n)];assert c['status']=='passed'
    assert (c['examples'],c['practices'],c['solutions'],len(c['coverage']))==(10,24,34,34)
    assert all(x['solution_reference'] for x in c['coverage'])
    current={p.name:sha(p) for p in (B/'chapters').glob(f'ch{n}*.tex')}
    assert current==c['source_tex_sha256'];bound(current)
    physics=read(H/f'chapter{n}_physics_checks.json')
    assert physics['status']=='passed' and physics['count']==len(physics['checks'])==(80 if n==20 else 90)
    assert all(x['passed'] for x in physics['checks']);bound(physics['source_tex_sha256'])
    for kind in ('sample','training-sample'):
        tag=f'chapter-{n}-{kind}';work=B/'build'/tag;v=pdf[tag]
        assert not v['errors'] and not artifact_errors(work)
        assert v['pdf_sha256']==sha(work/'main.pdf')==visual['pdf_sha256'][tag]
        assert v['pages']==(39 if n==20 else 42) if kind=='sample' else v['pages']==10
        assert v['figure_count']==((77 if n==20 else 82) if kind=='sample' else 24)
        key='lecture_pages_reviewed' if kind=='sample' else 'training_pages_reviewed'
        assert visual['chapters'][str(n)][key]==list(range(1,v['pages']+1))
    pkg=packages[str(n)];zpath=H/pkg['path'];assert sha(zpath)==pkg['sha256']
    with zipfile.ZipFile(zpath) as z:
        assert z.testzip() is None and len(z.namelist())==pkg['files']
        for name,digest in pkg['source_manifest'].items():
            data=z.read(name);assert hashlib.sha256(data).hexdigest()==digest
            if name.startswith('chapters/') or name in ('style.tex','book.json'):
                assert data==(B/name).read_bytes(),('stale ZIP',name)

# Compare complete three-argument figure calls to support inheritance of the earlier optical figure audit.
def figure_calls(text):
    result=[]
    for match in re.finditer(r'\\OCfigure\{',text):
        start=match.start();i=match.end()-1
        for _ in range(3):
            while text[i].isspace():i+=1
            assert text[i]=='{'
            level=0
            while i<len(text):
                char=text[i]
                if char=='\\' and i+1<len(text) and text[i+1] in '{}':
                    i+=2;continue
                if char=='{':level+=1
                if char=='}':
                    level-=1
                    if level==0:i+=1;break
                i+=1
        result.append(text[start:i])
    return result
old_ch=H/'previous'/B.relative_to(W)/'chapters'
figure_count=0
for p in old_ch.glob('ch21*.tex'):
    before=figure_calls(p.read_text());after=figure_calls((B/'chapters'/p.name).read_text())
    assert before==after,('optical figure changed',p.name)
    figure_count+=len(after)
assert figure_count==82
assert (old_ch/'ch21-diagrams.tex').read_bytes()==(B/'chapters/ch21-diagrams.tex').read_bytes()

state=read(B/'chapter_status.json');old_state=read(H/'previous'/B.relative_to(W)/'chapter_status.json')
assert state['release_status']==old_state['release_status']=='not_ready'
assert {k:v for k,v in state.items() if k!='chapters'}=={k:v for k,v in old_state.items() if k!='chapters'}
assert set(state['chapters'])==set(old_state['chapters'])
untouched=[]
for n,d in old_state['chapters'].items():
    if n not in ('20','21'):
        assert state['chapters'][n]==d,('other chapter state changed',n);untouched.append(n)
assert sha(B/'style.tex')=='4b402b0aac0e9a5897146852243d667394b72f2523ed3a70303ceb3725a1b814'
for n in (20,21):
    s=state['chapters'][str(n)]
    assert s['status']=='sample_reviewed'
    assert (s['pages'],s['training_pages'],s['figures'],s['training_figures'])==((39 if n==20 else 42),10,(77 if n==20 else 82),24)
write(H/'previous_chapters_check.json',dict(status='passed',unchanged_chapter_states=untouched,
    shared_style_sha256=sha(B/'style.tex'),release_status='not_ready',
    chapter21_figure_calls_unchanged=figure_count,chapter21_diagram_source_unchanged=True))
render_hashes={str(p.relative_to(H)):sha(p) for p in sorted((H/'render').iterdir()) if p.suffix in ('.png','.jpg')}
write(H/'visual_evidence_sha256.json',render_hashes)

# Only replace an output captured in the initial backup, or this exact verified output on a repeat run.
def publish(source,dest):
    expected=sha(source)
    if dest.exists():
        prior=initial['snapshot_sha256'].get(str(dest.relative_to(W)))
        assert sha(dest) in (prior,expected),('output changed during review',dest)
    shutil.copy2(source,dest);assert sha(dest)==expected
    return expected
evidence_names=['initial_audit.json','content_checks.json','source_retention.json',
    'chapter20_physics_checks.json','chapter21_physics_checks.json','additional_physics_checks.json',
    'pdf_checks.json','visual_review.json','visual_evidence_sha256.json','package_checks.json',
    'previous_chapters_check.json','README.md','check_content.py','check_retention.py',
    'check_physics.py','check_pdf.py','package_sources.py','build.py','record_delivery.py']
evidence={str((H/name).relative_to(B)):sha(H/name) for name in evidence_names}
for folder in ('ch20-expanded-20261013','ch21-expanded-20261021'):
    p=B/'reviews'/folder/'source_audit.json';evidence[str(p.relative_to(B))]=sha(p)
p=B/'reviews/ch21-expanded-20261021/visual_review.json';evidence[str(p.relative_to(B))]=sha(p)
delivered={};manifests={}
for n,title in ((20,'交流电'),(21,'光波与光线')):
    artifacts={}
    for kind in ('sample','training-sample'):
        tag=f'chapter-{n}-{kind}';work=B/'build'/tag
        a=read(work/'artifact.json')
        default=f'高中物理竞赛二轮训练_第{n}章_{title}_无解答.pdf'
        dest=O/a.get('output_name',default)
        digest=publish(work/'main.pdf',dest)
        artifacts[tag]=dict(path=str(dest.relative_to(W)),sha256=digest,pages=pdf[tag]['pages'],
            figures=pdf[tag]['figure_count'],status='sample_reviewed')
        delivered[str(dest.relative_to(W))]=digest
    zpath=H/packages[str(n)]['path'];dest=O/zpath.name;digest=publish(zpath,dest)
    delivered[str(dest.relative_to(W))]=digest
    total=(80 if n==20 else 90)+sum(x['chapter']==n for x in extra['checks'])
    review=dict(status='sample_reviewed',completed_on='2026-10-21',
        counts=dict(examples=10,practices=24,solutions=34,figures=(77 if n==20 else 82),training_figures=24),
        independent_physics_checks=total,inputs=fingerprints([dict(number=n,title=title,volume='electromagnetism' if n==20 else 'optics')]),
        artifacts=artifacts,editable_source=dict(path=str(dest.relative_to(W)),sha256=digest),
        evidence_sha256=evidence,source_review_scope=str((H/'README.md').relative_to(B)),
        historical_source_mapping=f'reviews/{"ch20-expanded-20261013" if n==20 else "ch21-expanded-20261021"}/source_audit.json',
        unresolved_findings=[],release_status='not_ready')
    target=B/'reviews'/f'chapter-{n}-sample.json';write(target,review)
    manifests[str(target.relative_to(W))]=sha(target)
    assert review['inputs']==read(B/'build'/f'chapter-{n}-sample'/'artifact.json')['inputs']
for rel,digest in evidence.items():assert sha(B/rel)==digest
for rel,digest in delivered.items():assert sha(W/rel)==digest
write(H/'finaldelivery_checks.json',dict(status='passed',completed_on='2026-10-21',
    physics_checks=179,pdf_count=4,total_pdf_pages=sum(x['pages'] for x in pdf.values()),source_packages=2,
    outputs_sha256=delivered,review_manifests_sha256=manifests,evidence_sha256=evidence,
    chapter_status_sha256=sha(B/'chapter_status.json'),release_status='not_ready',
    limits='仅第20—21章修订样章；历史逐源页记录沿用并校验原PDF指纹。'))
print('Delivered 4 reviewed PDFs (101 pages), 2 editable TeX/TikZ packages; 179 checks passed.')
print('Other chapter states and shared style unchanged; full book remains not_ready.')
