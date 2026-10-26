from pathlib import Path
import json,hashlib,zipfile,subprocess,sys
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(B/'tools'))
from quality import fingerprints
from build_scope import scope
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
checks=[]
def check(name,ok):
    checks.append(dict(name=name,passed=bool(ok)))
base=read(R/'baseline_extended.json')
rows=[];pdf_count=0;zip_count=0;legacy_count=0
for key,item in scope.items():
    pre='unit-'+key.lower() if key.startswith('H') else 'chapter-'+key
    mp=B/'reviews'/(pre+'-sample.json');meta=read(mp)
    old=read(R/'previous'/mp.relative_to(W))
    c=read(R/key/'content_checks.json');p=read(R/key/'pdf_checks.json')
    physics=read(R/key/'physics_checks.json');z=read(R/key/'package_checks.json')
    bundle=read(R/key/'bundle_compile_checks.json')
    visual=read(R/key/'visual_review.json');editorial=read(R/key/'editorial_review.json')
    check(key+' all review statuses',all(v['status'] in ['passed','sample_reviewed'] for v in [meta,c,physics,z,bundle,visual,editorial]))
    check(key+' input fingerprints',meta['inputs']==fingerprints([item]))
    check(key+' source mapping retained',meta.get('source_mapping')==old.get('source_mapping'))
    check(key+' original exercise counts retained',all(meta['counts'][n]==old['counts'][n]==c[n] for n in ['examples','practices','solutions']))
    check(key+' complete manual solution coverage',editorial['solutions_reviewed']==c['solutions'])
    for path,h in c['source_tex_sha256'].items():check(key+' content binding '+path,sha(B/path)==h)
    folder='advanced' if key.startswith('H') else 'chapters'
    for path,h in physics['source_tex_sha256'].items():check(key+' physics binding '+path,sha(B/folder/Path(path).name)==h)
    for path,h in meta['evidence_sha256'].items():check(key+' evidence binding '+path,sha(B/path)==h)
    for path,h in read(R/key/'render_manifest.json').items():check(key+' rendered image '+path,sha(R/key/path)==h)
    for tag,v in p.items():
        art=meta['artifacts'][tag];pub=W/art['path'];built=B/'build'/tag/'main.pdf'
        D=fitz.open(pub);pdf_count+=1
        check(tag+' published fingerprint',sha(pub)==sha(built)==v['pdf_sha256']==art['sha256'])
        check(tag+' page count',len(D)==v['pages']==art['pages'])
        check(tag+' diagram count',art['figures']==v['figure_count'])
        check(tag+' no PDF issues',not v['errors'] and not v['blank_pages'] and not v['sparse_candidates'])
        check(tag+' visual pages complete',visual['pdfs'][tag]['pages_reviewed']==list(range(1,len(D)+1)))
        check(tag+' visual fingerprint',visual['pdfs'][tag]['pdf_sha256']==sha(pub))
        check(tag+' no PDF repair',not D.is_repaired)
        fonts={font[0] for page in D for font in page.get_fonts(full=True) if font[0]}
        check(tag+' fonts embedded',all(bool(D.extract_font(n)[3]) for n in fonts))
        entry='training' if 'training' in tag else 'main'
        q=bundle['entry_points'][entry]
        check(tag+' portable match',q['status']=='passed' and q['same_text_as_reviewed'] and q['pages']==len(D) and q['project_pdf_sha256']==sha(pub))
        artifact=read(B/'build'/tag/'artifact.json')
        check(tag+' two successful compile passes',artifact['successful_compile_passes']==2)
    archive=W/meta['editable_source']['path'];zip_count+=1
    check(key+' ZIP binding',sha(archive)==meta['editable_source']['sha256']==z['sha256']==bundle['zip_sha256'])
    with zipfile.ZipFile(archive) as arc:
        check(key+' ZIP integrity',arc.testzip() is None)
        check(key+' ZIP file count',len(arc.namelist())==z['files']==meta['editable_source']['files'])
        for path,h in z['source_manifest'].items():
            check(key+' ZIP manifest '+path,hashlib.sha256(arc.read(path)).hexdigest()==h)
        for path,h in c['source_tex_sha256'].items():check(key+' ZIP current source '+path,hashlib.sha256(arc.read(path)).hexdigest()==h)
    legacy_count+=physics['count']
    rows.append(dict(chapter=key,lecture_pages=p[pre+'-sample']['pages'],training_pages=p[pre+'-training-sample']['pages'],examples=c['examples'],practices=c['practices'],solutions=c['solutions'],figures=p[pre+'-sample']['figure_count']))
added=read(R/'added_math_checks.json')
check('added math passed',added['status']=='passed' and all(v['passed'] for v in added['checks']))
for path,h in added['source_tex_sha256'].items():check('added math binding '+path,sha(B/path)==h)
check('legacy checks total',legacy_count==1231)
check('new checks total',added['count']==106)
preserve=read(R/'preservation_checks.json')
check('questions and subparts preserved',preserve['status']=='passed' and preserve['question_total']==282)
for path,h in base['sources'].items():
    if path not in base['target_sources']:check('unrelated source '+path,(W/path).is_file() and sha(W/path)==h)
for path,h in base['outputs'].items():
    if path not in base['target_outputs']:check('unrelated output '+path,(W/path).is_file() and sha(W/path)==h)
current=read(B/'chapter_status.json');oldstate=read(R/'previous/sample/xes-second-round/chapter_status.json')
check('global release status retained',current['release_status']==oldstate['release_status']=='not_ready')
check('formal output flag retained',current['formal_outputs_unchanged']==oldstate['formal_outputs_unchanged'])
for k,v in oldstate['chapters'].items():
    if k not in ['26','27','28']:check('unrelated chapter status '+k,current['chapters'][k]==v)
check('revision history appended only',current['sample_revision_history'][:-1]==oldstate['sample_revision_history'])
check('all final artifacts',pdf_count==18 and zip_count==9)
check('all reviewed pages',sum(v['lecture_pages']+v['training_pages'] for v in rows)==392)
check('all reviewed diagrams',sum(v['figures'] for v in rows)==690)
check('all solutions',sum(v['solutions'] for v in rows)==282)
index=(W/'output/pdf/二轮/审阅样章/README.md').read_text()
for key in ['H1','H2','H3','H4','H5','H6']:
    pre='unit-'+key.lower();meta=read(B/'reviews'/(pre+'-sample.json'))
    art=meta['artifacts'][pre+'-sample']
    check(key+' delivery index pages','['+str(art['pages'])+'页]('+str(W/art['path'])+')' in index)
for item in read(R/'publication_plan.json'):
    check('final publication '+item['destination'],sha(Path(item['destination']))==item['sha256'])
errors=[v for v in checks if not v['passed']]
report=dict(status='passed' if not errors else 'failed',scope=list(scope),chapters=rows,pdfs=pdf_count,zips=zip_count,legacy_math_physics_checks=legacy_count,added_math_physics_checks=added['count'],all_math_physics_checks=legacy_count+added['count'],integrity_check_count=len(checks),checks=checks,errors=errors)
(R/'final_integrity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Final integrity:',report['status'],'checks',len(checks),'PDF',pdf_count,'ZIP',zip_count,'math/physics',legacy_count+added['count'],'errors',errors[:12])
assert not errors

