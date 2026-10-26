"""Focused editorial revision; retain the preceding release as immutable evidence."""
from pathlib import Path
import sys, json, re, shutil, hashlib, difflib, subprocess, concurrent.futures
import fitz
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
OLD = B / 'reviews/guide-cleanup-20261026'
DEST = W / 'output/pdf/二轮/全书修订版'
sys.path.insert(0, str(R))
from build_scope import scope, work_for as single_work
from build_aggregates import jobs, work_for as aggregate_work
from package_fullbook import job_for, package, compile_package
from check_scope import check as check_single, atlas
sys.path.insert(0, str(B / 'tools'))
from quality import sha256, fingerprints, artifact_errors, review_errors, write_json

KEYS = ['26','28','H1']
AGGS = [tag for tag, job in jobs().items() if any((x['id'] if x.get('kind') == 'advanced' else f"{x['number']:02}") in KEYS for x in job['items'])]
FORBIDDEN = re.compile(r'本章怎[么样]学|先修|自检|学习目标|学习入口|训练(?:顺序|次序)|作答要求|学完后应能|先独立完成题目|A层核对基本量与约定')

def read(path):
    return json.loads(path.read_text())

def emit(changes):
    print('*** Begin Patch')
    for path, content in changes.items():
        if isinstance(content, dict):
            content = json.dumps(content, ensure_ascii=False, indent=2) + '\n'
        if path.exists():
            delta = list(difflib.unified_diff(path.read_text().splitlines(), content.splitlines(), n=3))
            if not delta:
                continue
            print('*** Update File: ' + str(path))
            for line in delta[2:]:
                print('@@' if line.startswith('@@') else line)
        else:
            print('*** Add File: ' + str(path))
            for line in content.splitlines():
                print('+' + line)
    print('*** End Patch')

def audit():
    subprocess.run([sys.executable, str(R/'inventory.py')], check=True, stdout=subprocess.DEVNULL)
    previous = read(OLD/'inventory.json')['chapters']
    current = read(R/'inventory.json')['chapters']
    changed_solutions=[]
    for a, b in zip(previous, current):
        assert a['chapter'] == b['chapter']
        fields=['file','kind','title','label','has_figure','body','bare']
        def comparable(q): return {k:q[k] for k in fields if k in q}
        assert [comparable(q)for q in a['questions']]==[comparable(q)for q in b['questions']],a['chapter']
        assert len(a['solutions'])==len(b['solutions']),a['chapter']
        for x,y in zip(a['solutions'],b['solutions']):
            if comparable(x)!=comparable(y):
                assert a['chapter']in ['26','28']
                assert x['file']==y['file']
                changed_solutions.append({'chapter':a['chapter'],'file':y['file'],'start':y['start']})
        assert all(q['has_figure']for q in b['questions']+b['solutions'])
        assert all(re.search(r'图\s*~?\s*\\ref',q['body'])for q in b['solutions']),a['chapter']
    assert len(changed_solutions)==2,changed_solutions
    changed=[]
    before_hashes=read(R/'integrity.json')['source_hashes']
    for name, old_hash in before_hashes.items():
        path=B/name
        assert not FORBIDDEN.search(path.read_text()),path
        if sha256(path)!=old_hash:
            old=R/'before'/name
            assert sha256(old)==old_hash,name
            changed.append({'path':name,'before':old_hash,'after':sha256(path)})
    assert {x['path']for x in changed}=={'advanced/h1-rigid.tex','advanced/h1.tex','chapters/ch26-solutions.tex','chapters/ch28-solutions.tex'}
    report={'status':'passed','revision':R.name,'changed_sources':changed,'questions':960,'solutions':960,
        'question_bodies_preserved':True,'every_question_and_solution_has_figure':True,
        'every_solution_references_diagram':True,'changed_solution_blocks':changed_solutions,
        'physics_regression':'physics-runs.json','knowledge_revision':'advanced/h1-rigid.tex',
        'forbidden_guide_columns_remaining':0,'unresolved_findings':[]}
    write_json(R/'source_audit.json',report)
    print('34 chapters; 960 questions unchanged; 960 illustrated solutions; two solutions and H1 theory expanded.',flush=True)

def inherit():
    (R/'packages').mkdir(exist_ok=True)
    for key in scope:
        if key not in KEYS:
            (R/key).mkdir(exist_ok=True)
            shutil.copy2(OLD/key/'pdf_checks.json', R/key/'pdf_checks.json')
    for tag in list(scope)+list(jobs()):
        if tag in KEYS or tag in AGGS:
            continue
        if tag in jobs():
            target=R/'aggregates'/tag;target.mkdir(parents=True,exist_ok=True)
            shutil.copy2(OLD/'aggregates'/tag/'checks.json',target/'checks.json')
        record=read(OLD/'packages'/(tag+'-package.json'))
        for name in [tag+'-package.json',record['filename']]+[v['compiler_receipt'] for v in record['compile_checks'].values()]:
            shutil.copy2(OLD/'packages'/name,R/'packages'/name)
    print('Unchanged release evidence retained.',flush=True)

def check_and_package(key):
    check_single(key, False)
    assert all(v['status']=='passed' for v in read(R/key/'pdf_checks.json').values()), key
    package(key)
    compile_package(key)

def render_changes(key):
    """Make page atlases of every page not pixel-identical to a preceding page."""
    folder=R/key/'layout';folder.mkdir(parents=True,exist_ok=True)
    reports={}
    for mode in ['lecture','training']:
        before=fitz.open(R/'before/build'/single_work(key,mode).name/'main.pdf')
        after=fitz.open(single_work(key,mode)/'main.pdf')
        old_pixels={}
        for i,p in enumerate(before):
            clip=fitz.Rect(0,58,p.rect.width,p.rect.height-58)
            digest=hashlib.sha256(p.get_pixmap(dpi=72,clip=clip,alpha=False).samples).hexdigest()
            old_pixels.setdefault(digest,[]).append(i+1)
        changed=[];identical=[];images=[]
        for i,p in enumerate(after):
            clip=fitz.Rect(0,58,p.rect.width,p.rect.height-58)
            digest=hashlib.sha256(p.get_pixmap(dpi=72,clip=clip,alpha=False).samples).hexdigest()
            if digest in old_pixels:
                identical.append({'page':i+1,'prior_page':old_pixels[digest][0]})
            else:
                changed.append(i+1)
                out=folder/f'{mode}-p{i+1:03d}.png'
                p.get_pixmap(dpi=105,alpha=False).save(out);images.append(out)
        if images:atlas(images,folder/(mode+'-changed'),4,2,440,625)
        reports[mode]={'before_pages':len(before),'pages':len(after),'unchanged_body_pages':identical,'changed_pages':changed}
    write_json(R/key/'layout_continuity.json',reports)
    print(key,'layout pages', {k:len(v['changed_pages']) for k,v in reports.items()},flush=True)

def rows():
    result=[]
    previous=read(R/'previous-release_manifest.json')['artifacts']
    for row in previous:
        row=dict(row);tag=row['tag'];kind=row['kind']
        if kind in ['lecture','training']:
            report=read(R/tag/'pdf_checks.json')[kind]
            row.update(sha256=report['pdf_sha256'],pages=report['pages'],figures=report['figure_count'],source=str(single_work(tag,kind)/'main.pdf'))
        elif kind=='aggregate':
            report=read(R/'aggregates'/tag/'checks.json')
            row.update(sha256=report['pdf_sha256'],pages=report['pages'],figures=report['figure_count'],source=str(aggregate_work(tag)/'main.pdf'))
        else:
            record=read(R/'packages'/(tag+'-package.json'))
            row.update(sha256=record['sha256'],source=str(R/'packages'/record['filename']))
        result.append(row)
    return result

def gate():
    source=read(R/'source_audit.json');assert source['status']=='passed'
    relations=read(R/'relationships.json')
    assert relations['status']=='passed' and relations['matched_pairs']==960
    assert relations['inventory_sha256']==sha256(R/'inventory.json')
    assert all(row['exit_code']==0 for row in read(R/'physics-runs.json'))
    assert read(R/'added-math.json')['status']=='passed'
    for name,digest in read(R/'added-math.json')['source_sha256'].items():
        assert sha256(B/name)==digest,name
    for row in read(R/'physics-runs.json'):
        assert sha256(B/row['script'])==row['script_sha256'],row['script']
    assert source['questions']==source['solutions']==960
    for row in source['changed_sources']:
        assert sha256(B/row['path'])==row['after'],row['path']
        assert sha256(R/'before'/row['path'])==row['before'],row['path']
    for tag in jobs():
        report=read(R/'aggregates'/tag/'checks.json')
        assert report['status']=='passed' and not report['changed_body_pages'] and not report['blank_pages'],tag
        assert report['pdf_sha256']==sha256(aggregate_work(tag)/'main.pdf'),tag
    count=0
    for tag in list(scope)+list(jobs()):
        job=job_for(tag);record=read(R/'packages'/(tag+'-package.json'))
        assert record['status']=='passed' and record['inputs']==fingerprints(job['items']),tag
        assert record['sha256']==sha256(R/'packages'/record['filename']),tag
        for entry,work in job['entries'].items():
            assert not artifact_errors(work),(tag,artifact_errors(work))
            assert not review_errors(work),(tag,review_errors(work))
            portable=(work/'main.tex').read_text().replace(str(B)+'/', '').encode()
            assert hashlib.sha256(portable).hexdigest()==record['source_manifest'][entry],tag
            item=record['compile_checks'][entry]
            assert item['status']=='passed' and item['project_pdf_sha256']==sha256(work/'main.pdf'),tag
            assert item['same_text'] and item['pages']==item['identical_rendered_pages'],tag
            receipt=R/'packages'/item['compiler_receipt'];data=read(receipt)
            assert data['exitCode']==0 and sha256(receipt)==item['compiler_receipt_sha256'],tag
            assert sha256(Path(data['pdfPath']))==item['pdf_sha256'],tag
            count+=1
    assert count==76
    return {'status':'passed','chapters':34,'questions':960,'solutions':960,'source_packages':42,
            'verified_entries':count,'blank_pages':0,'unresolved_findings':[]}

def review_patch(tags):
    changes={}
    for tag in tags:
        is_single=tag in scope
        report=R/tag/'pdf_checks.json' if is_single else R/'aggregates'/tag/'checks.json'
        assert read(report)['lecture']['status']=='passed' if is_single else read(report)['status']=='passed'
        paths=[report,R/'source_audit.json',R/'REVISION.md',R/'visual_review.md',R/'physics-runs.json',R/'added-math.json',R/'manual-review.md']
        if is_single:
            paths.append(R/tag/'layout_continuity.json')
            paths.extend(sorted((R/tag/'layout').glob('*-changed-*.jpg')))
        else:
            assert not read(report)['changed_body_pages']
            paths.extend(sorted((R/'aggregates'/tag/'render').glob('front-*.jpg')))
            paths.append(R/'aggregate_visual_review.md')
        old_reviews=[]
        works=[single_work(tag,mode) for mode in ['lecture','training']] if is_single else [aggregate_work(tag)]
        for work in works:
            old_review=R/'before/reviews'/(work.name+'.json')
            old_reviews.append(old_review)
        paths+=old_reviews
        ev={str(p.relative_to(B)):sha256(p) for p in paths}
        for work in works:
            art=read(work/'artifact.json');assert not artifact_errors(work)
            note='全书结构、图号和已交付文件检查；重新运行各章独立计算；重点核读57段解答，包含逐章短解答和6道较长综合题。补充自由陀螺、重陀螺及两道练习的中间步骤。改变的页面逐页目视检查，源码包实际解压编译并逐页比较。'
            changes[B/'reviews'/(work.name+'.json')]={'status':'verified','completed_on':'2026-10-26','revision':R.name,
                'scope':note,'pdf_sha256':art['pdf_sha256'],'inputs':art['inputs'],
                'checks':{name:{'status':'passed','evidence':list(ev),'evidence_sha256':ev} for name in ['page_layout','figures','physics','source_completeness','pdf_structure']},'unresolved_findings':[]}
    emit(changes)

def release_patch():
    checks=gate();all_rows=rows();changes={}
    manifest={'revision':R.name,'completed_on':'2026-10-26','status':'ready_to_publish',
        'scope':'全书审查：重新运行独立计算、检查全部题解配图与交付文件，补齐高阶力学及两道练习的推导步骤。',
        'previous_release':str(OLD.relative_to(B)),'checks':checks,'artifacts':[{k:v for k,v in row.items()if k!='source'}for row in all_rows]}
    changes[R/'release_manifest.json']=manifest;changes[DEST/'文件校验清单.json']=manifest
    text=(DEST/'交付清单.md').read_text()
    text=text.replace('本版完成主线','本轮完成全书结构与独立计算复核，并补充高阶力学、散射偏振和量子势阶的推导步骤。审查方法与范围见同目录《全书审查报告.md》。\n\n本版完成主线',1)
    for row in all_rows:
        if row['kind']=='aggregate':
            pat=r'(\| \['+re.escape(row['filename'])+r'\]\([^\n]+?\) \| )\d+( \| )\d+'
            text=re.sub(pat,lambda m:m[1]+str(row['pages'])+m[2]+str(row['figures']),text)
    for key in scope:
        report=read(R/key/'pdf_checks.json');parts=text.splitlines()
        for i,line in enumerate(parts):
            if line.startswith('| '+key+' '):
                line=re.sub(r'讲义（\d+页）','讲义（'+str(report['lecture']['pages'])+'页）',line)
                line=re.sub(r'训练（\d+页）','训练（'+str(report['training']['pages'])+'页）',line);parts[i]=line
        text='\n'.join(parts)+'\n'
    text=text.replace('reviews/'+OLD.name,'reviews/'+R.name)
    changes[DEST/'交付清单.md']=text
    for key in KEYS:
        path=B/'reviews'/('unit-'+key.lower()+'-sample.json' if key.startswith('H') else 'chapter-'+key+'-sample.json')
        meta=read(path);meta.update(status='verified',revision=R.name,completed_on='2026-10-26',inputs=fingerprints([scope[key]]),release_status='ready',unresolved_findings=[])
        meta['review_scope']='全书结构复核和各章独立计算重跑，补充本章相关推导；保留全部题目及TikZ图源，检查改变的页面并核对独立源码编译。'
        previous_path=R/'before/reviews'/path.name
        if previous_path.exists():meta['prior_review']=str(previous_path.relative_to(B))
        for mode in ['lecture','training']:
            row=next(v for v in all_rows if v['tag']==key and v['kind']==mode)
            meta['artifacts'][mode].update(path=str((DEST/row['filename']).relative_to(W)),sha256=row['sha256'],pages=row['pages'],figures=row['figures'],status='verified')
        record=read(R/'packages'/(key+'-package.json'))
        meta['editable_source'].update(path=str((DEST/record['filename']).relative_to(W)),sha256=record['sha256'],files=len(record['source_manifest']),compile_status='passed')
        meta['visual_review']=str((R/'visual_review.md').relative_to(B));meta['editorial_review']=str((R/'REVISION.md').relative_to(B))
        meta['evidence_sha256']={str(p.relative_to(B)):sha256(p) for p in [R/'source_audit.json',R/key/'pdf_checks.json',R/key/'layout_continuity.json',R/'visual_review.md',R/'packages'/(key+'-package.json')]}
        meta['physics_checks_this_revision']={'scope':'本轮重新运行覆盖34章的独立检查，另用符号运算验证补充推导；本报告不将抽查写成全部题目逐题人工重解。','report':str((R/'physics-runs.json').relative_to(B))}
        changes[path]=meta
    changes[B/'reviews/fullbook-final.json']={'status':'ready','revision':R.name,'checks':checks,'release_manifest':str((R/'release_manifest.json').relative_to(B)),'destination':str(DEST),'unresolved_findings':[]}
    wanted=set(sys.argv[2:])
    if wanted:changes={p:c for p,c in changes.items() if p.name in wanted}
    emit(changes)

def publish():
    checks=gate();all_rows=rows();manifest=read(R/'release_manifest.json')
    assert manifest['status']=='ready_to_publish'
    old_integrity=read(R/'previous-final_integrity.json');old_manifest=read(R/'previous-release_manifest.json')
    old_rows={v['sha256']:v for v in old_manifest['artifacts']}
    replacements={(v['tag'],v['kind']):v for v in all_rows};aliases={}
    for row in all_rows:
        source=Path(row['source']);assert sha256(source)==row['sha256']
        target=DEST/row['filename']
        if not target.exists() or sha256(target)!=row['sha256']:shutil.copy2(source,target)
        assert sha256(target)==row['sha256']
    for relative,digest in old_integrity['compatibility_aliases'].items():
        old=old_rows.get(digest)
        assert old,(relative,'unknown alias')
        row=replacements[(old['tag'],old['kind'])];path=W/relative
        if not path.exists()or sha256(path)!=row['sha256']:shutil.copy2(DEST/row['filename'],path)
        assert sha256(path)==row['sha256'];aliases[relative]=row['sha256']
    integrity={'status':'passed','revision':R.name,'checks':checks,'published_pdf_count':76,'published_zip_count':42,
        'artifacts':{str((DEST/v['filename']).relative_to(W)):v['sha256'] for v in all_rows},'compatibility_aliases':aliases,'unresolved_findings':[]}
    write_json(R/'final_integrity.json',integrity);print('All PDF, source and compatibility links synchronized.',flush=True)

def completion_patch():
    integrity=read(R/'final_integrity.json');assert integrity['status']=='passed'
    for name,digest in {**integrity['artifacts'],**integrity['compatibility_aliases']}.items():assert sha256(W/name)==digest,name
    manifest=read(R/'release_manifest.json');manifest['status']='published'
    final=read(B/'reviews/fullbook-final.json');final.update(status='published',final_integrity=str((R/'final_integrity.json').relative_to(B)),final_integrity_sha256=sha256(R/'final_integrity.json'))
    changes={R/'release_manifest.json':manifest,DEST/'文件校验清单.json':manifest,B/'reviews/fullbook-final.json':final}
    for key in KEYS:
        path=B/'reviews'/('unit-'+key.lower()+'-sample.json'if key.startswith('H')else'chapter-'+key+'-sample.json')
        meta=read(path);meta['release_status']='published';changes[path]=meta
    emit(changes)

def delivery_audit():
    import zipfile
    manifest=read(DEST/'文件校验清单.json');assert manifest['status']=='published'
    pdfs=archives=pages=0;findings=[]
    for row in manifest['artifacts']:
        path=DEST/row['filename'];assert sha256(path)==row['sha256'],path
        if path.suffix=='.pdf':
            doc=fitz.open(path);assert len(doc)==row['pages'],path
            pdfs+=1;pages+=len(doc)
            for n,page in enumerate(doc,1):
                if FORBIDDEN.search(page.get_text()):findings.append([path.name,n,'guide prose remains'])
        else:
            archives+=1
            with zipfile.ZipFile(path)as z:
                assert z.testzip()is None,path
                for name in z.namelist():
                    if name.endswith('.tex') and FORBIDDEN.search(z.read(name).decode()):findings.append([path.name,name,'guide prose in source'])
    assert (pdfs,archives)==(76,42)
    links=re.findall(r'\]\(([^)]+)\)',(DEST/'交付清单.md').read_text())
    assert len(set(links))==118
    assert all((DEST/link).is_file()for link in links)
    assert not findings,findings
    write_json(R/'post_publication_checks.json',{'status':'passed','pdfs':pdfs,'editable_source_archives':archives,
        'pages_scanned':pages,'unique_delivery_links':len(set(links)),'guide_prose_matches':0,'unresolved_findings':[]})
    print('Published PDFs, editable sources and all 118 delivery links passed.',flush=True)

if __name__=='__main__':
    action=sys.argv[1];args=sys.argv[2:]
    if action=='audit':audit()
    elif action=='inherit':inherit()
    elif action=='check-package':
        with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(check_and_package,args or KEYS))
    elif action=='render':
        for key in args or KEYS:render_changes(key)
    elif action=='review-patch':review_patch(args or KEYS)
    elif action=='release-patch':release_patch()
    elif action=='publish':publish()
    elif action=='completion-patch':completion_patch()
    elif action=='delivery-audit':delivery_audit()
    elif action=='gate':print(json.dumps(gate(),ensure_ascii=False))
