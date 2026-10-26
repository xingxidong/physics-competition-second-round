"""Bind the manually reviewed images, validate source bundles, and deliver chapters 20–24."""
from pathlib import Path
import json,hashlib,re,sys,zipfile,difflib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import fingerprints,artifact_errors
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
chapters=range(20,25)
titles={20:'交流电',21:'光波与光线',22:'光学成像',23:'光学仪器',24:'光的干涉与偏振'}
counts={20:(10,24,78,24),21:(10,24,82,24),22:(10,24,82,24),23:(8,18,70,18),24:(12,30,105,30)}
pages={20:(39,10),21:(42,10),22:(46,11),23:(45,10),24:(47,12)}
notes={
20:'补入练20.9节点电流解图，逐步消元说明两级RC负载效应。',
21:'修正三层介质折射方向和角标位置，端点光路按Snell不变量绘制，精确聚焦采用共同坐标比较。',
22:'修正基点距离、厚透镜焦距参考点、无焦光束比例、虚物及平面折射光路、负透镜符号和笛卡尔卵形面的实际几何。',
23:'补入圆束截面解图，推导全照明、渐晕和圆束相切边界，分别检查孔板与焦面条件。',
24:'修正对切透镜像后光路、薄膜与腔光路、气隙与环形比例、弧度横轴、相位单元位置及多层双缝入口，完善对应推导。'}
pdfs=read(H/'pdf_checks.json');content=read(H/'content_checks.json');physics=read(H/'physics_summary.json')
assert content['status']==physics['status']=='passed' and physics['total']==869
tex={p.name:sha(p) for p in sorted((B/'chapters').glob('ch2[0-4]*.tex'))}
geometry=read(H/'new_geometry_checks.json');coverage=read(H/'figure_coverage.json')
assert geometry['source_tex_sha256']==coverage['source_tex_sha256']==tex
assert geometry['count']==130 and coverage['questions']==coverage['solution_figures_referenced']==170
assert all(read(H/n)['status']=='passed' for n in physics['evidence'])
assert len(pdfs)==10 and sum(x['pages'] for x in pdfs.values())==272
book=read(B/'book.json')['chapters']
initial=read(H/'initial_state.json')
for name,digest in initial.items():assert sha(H/'previous'/name)==digest,f'Changed snapshot: {name}'
assert sha(B/'style.tex')==initial['sample/xes-second-round/style.tex']
assert sha(B/'book.json')==initial['sample/xes-second-round/book.json']
old_status=read(H/'previous/sample/xes-second-round/chapter_status.json');status=read(B/'chapter_status.json')
assert {k:v for k,v in old_status.items() if k!='chapters'}=={k:v for k,v in status.items() if k!='chapters'}
assert {k:v for k,v in old_status['chapters'].items() if k not in map(str,chapters)}=={k:v for k,v in status['chapters'].items() if k not in map(str,chapters)}
assert status['release_status']=='not_ready'
changed=[];diff=[]
for p in sorted((B/'chapters').glob('ch2[0-4]*.tex')):
    relative=str(p.relative_to(W));before=H/'previous'/relative
    if sha(p)!=sha(before):
        changed.append(dict(path=relative,before_sha256=sha(before),after_sha256=sha(p)))
        diff.extend(difflib.unified_diff(before.read_text().splitlines(True),p.read_text().splitlines(True),fromfile='before/'+relative,tofile='after/'+relative))
write(H/'source_changes.json',dict(status='reviewed',changed_files=changed,all_question_statements_retained=True))
(H/'changes.diff').write_text(''.join(diff))
# Manual review has already been performed in the chat: every baseline figure,
# every final PDF page, and enlarged final crops of changed figures.
zoom={20:list(range(61,67)),21:list(range(13,31)),22:list(range(1,13))+list(range(19,25))+[41]+list(range(67,83)),23:list(range(61,67)),24:list(range(1,106))}
visual=dict(status='reviewed',reviewed_on='2026-10-23',method='415幅修订前讲义图逐图检查；272页最终PDF版面复查；变更图放大检查并与题设、解答核对。未变更图结合原图与最终页面检查。',
            before_inventory='before_inventory.json',before_lecture_figures=415,after_lecture_figures=417,artifacts={},unresolved_findings=[])
artifacts_by_chapter={};packages={};all_outputs={}
def deliver(src,dst):
    rel=str(dst.relative_to(W))
    if dst.exists() and rel in initial:assert sha(dst) in [initial[rel],sha(src)],f'Concurrent output change: {dst}'
    temp=dst.with_name('.'+dst.name+'.review-tmp');temp.write_bytes(src.read_bytes());temp.replace(dst)
    assert sha(dst)==sha(src)
for k in chapters:
    item=next(x for x in book if x['number']==k);inputs=fingerprints([item]);artifacts={}
    old=read(H/f'previous/sample/xes-second-round/reviews/chapter-{k}-sample.json')
    for name,digest in old['inputs'].items():
        if not name.startswith('chapters/'):
            assert sha(B/name)==digest,f'Unintended shared input change: {name}'
    for j,kind in enumerate(['sample','training-sample']):
        tag=f'chapter-{k}-{kind}';work=B/'build'/tag;built=read(work/'artifact.json');result=pdfs[tag]
        assert not artifact_errors(work)
        assert built['successful_compile_passes']==2 and built['inputs']==inputs
        assert result['pages']==pages[k][j] and result['figure_count']==counts[k][j+2]
        assert result['status']=='passed' and not result['errors'] and not result['white_text']
        digest=sha(work/'main.pdf');assert digest==result['pdf_sha256']==built['pdf_sha256']
        visual['artifacts'][tag]=dict(pdf_sha256=digest,reviewed_page_range_inclusive=[1,result['pages']],reviewed_figure_range_inclusive=[1,result['figure_count']],
            enlarged_final_lecture_figures=zoom[k] if j==0 else [],page_montages=[str(p.relative_to(H)) for p in sorted((H/'after').glob(tag+'-pages-*.jpg'))])
        name=f'高中物理竞赛二轮讲义_第{k}章_{titles[k]}_含详解.pdf' if j==0 else f'高中物理竞赛二轮训练_第{k}章_{titles[k]}_无解答.pdf'
        deliver(work/'main.pdf',O/name)
        artifacts[tag]=dict(path=str((O/name).relative_to(W)),sha256=digest,pages=result['pages'],figures=result['figure_count'],status='sample_reviewed')
        all_outputs[name]=digest
    package=read(H/f'chapter{k}_package_checks.json');archive=H/package['path']
    assert package['status']=='passed' and sha(archive)==package['sha256']
    assert [package['entry_points'][n]['pages'] for n in ['main','training']]==list(pages[k])
    assert all(x['same_text_as_reviewed'] for x in package['entry_points'].values())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==package['files']
        manifest=json.loads(z.read('source-manifest.json'));assert manifest==package['source_manifest']
        for name,digest in manifest.items():
            assert hashlib.sha256(z.read(name)).hexdigest()==digest
            if name.startswith(('chapters/','assets/')) or name in ['style.tex','book.json']:assert sha(B/name)==digest
    deliver(archive,O/archive.name);all_outputs[archive.name]=sha(archive)
    artifacts_by_chapter[k]=artifacts;packages[k]=package
    state=status['chapters'][str(k)]
    state.update(status='sample_reviewed',examples=counts[k][0],practices=counts[k][1],solutions=sum(counts[k][:2]),figures=counts[k][2],training_figures=counts[k][3],pages=pages[k][0],training_pages=pages[k][1],verified_on='2026-10-23',
        notes=f'本轮图文与解答复查：{notes[k]}题设与小问完整保留，每题均有TikZ题图、解图及明确引用。讲义{pages[k][0]}页{counts[k][2]}图，训练{pages[k][1]}页{counts[k][3]}图。五章共869项公式、几何和内容核验及272页版面复查通过；源码包两个入口独立编译并核对正文一致。见reviews/ch20-24-figure-solution-review-20261023及reviews/chapter-{k}-sample.json。')
    chapter_doc=f'# 第{k}章《{titles[k]}》图文与解答修订版\n\n2026-10-23完成本轮复查。\n\n'
    for tag,a in artifacts.items():chapter_doc+=f'- [{"无解答训练册" if "training" in tag else "含详解讲义"}：{a["pages"]}页]({W/a["path"]})\n'
    chapter_doc+=f'- [可编辑TeX与TikZ源码包]({O/archive.name})\n\n{counts[k][0]}道例题、{counts[k][1]}道练习、{sum(counts[k][:2])}份解答，讲义{counts[k][2]}幅编号图。每题均有题图、解图和解图引用，题设及小问保留。\n\n{notes[k]}\n\n源码包含{package["files"]}个文件，讲义和训练入口均已从实际ZIP独立编译，并核对页数、正文一致。\n\n[五章检查清单与合集]({O/"第20—24章图文与解答检查清单.md"}) · [本次修订记录]({H/"README.md"})。本章为审阅样章。\n'
    (O/f'第{k}章交付清单.md').write_text(chapter_doc)
write(B/'chapter_status.json',status);write(H/'visual_review.json',visual)
write(H/'visual_evidence_sha256.json',dict(status='bound',artifacts={k:v['pdf_sha256'] for k,v in visual['artifacts'].items()},
    render_sha256={str(p.relative_to(H)):sha(p) for folder in ['before','after'] for p in sorted((H/folder).iterdir()) if p.suffix in ['.png','.jpg']}))
write(H/'previous_chapters_check.json',dict(status='passed',all_registered_snapshots_intact=True,shared_style_unchanged=True,book_config_unchanged=True,nonchapter_inputs_unchanged=True,all_other_chapter_states_unchanged=True,release_status='not_ready'))
legacy_paths=['ch20-21-quality-review-20261021/check_physics.py','ch20-expanded-20261013/check_physics.py','ch21-expanded-20261021/check_physics.py']+[f'ch{k}-expanded-20261023/check_physics.py' for k in [22,23,24]]
evidence_names=['README.md','prepare.py','run_checks.py','check_pdf.py','check_figure_coverage.py','package_and_check.py','record_delivery.py','initial_state.json','before_inventory.json','source_changes.json','changes.diff','physics_summary.json','new_geometry_checks.json','content_checks.json','figure_coverage.json','pdf_checks.json','visual_review.json','visual_evidence_sha256.json','previous_chapters_check.json']+physics['evidence']+[f'chapter{k}_package_checks.json' for k in chapters]
evidence={str((H/n).relative_to(B)):sha(H/n) for n in dict.fromkeys(evidence_names)}
evidence.update({str((B/'reviews'/n).relative_to(B)):sha(B/'reviews'/n) for n in legacy_paths})
manifests={}
for k in chapters:
    old=read(H/f'previous/sample/xes-second-round/reviews/chapter-{k}-sample.json')
    rec=dict(status='sample_reviewed',completed_on='2026-10-23',counts=dict(examples=counts[k][0],practices=counts[k][1],solutions=sum(counts[k][:2]),figures=counts[k][2],training_figures=counts[k][3]),
        independent_physics_checks=old['independent_physics_checks'],inputs=fingerprints([next(x for x in book if x['number']==k)]),artifacts=artifacts_by_chapter[k],
        editable_source=dict(path=str((O/packages[k]['path']).relative_to(W)),sha256=packages[k]['sha256']),evidence_sha256=evidence,
        historical_source_mapping=old.get('source_mapping'),previous_review_manifest=str((H/f'previous/sample/xes-second-round/reviews/chapter-{k}-sample.json').relative_to(B)),
        review_validation=dict(scope='chapters20–24',total_formula_geometry_retention_checks=869,new_geometry_retention_checks=130,question_solution_figure_coverage=170,reviewed_pdf_pages=272),unresolved_findings=[],release_status='not_ready')
    path=B/f'reviews/chapter-{k}-sample.json';write(path,rec);manifests[str(path.relative_to(W))]=sha(path)
# Portable collection: ten PDFs, five editable-source archives, relative links,
# and a manifest. The review directory keeps the detailed audit separately.
portable='# 第20—24章图文与解答修订版\n\n2026-10-23。50例、120练及170份详解；五份讲义共219页、417图，五份训练册共53页。全部配图保留可编辑TikZ源码。\n\n'
for k in chapters:
    portable+=f'## 第{k}章 {titles[k]}\n\n{notes[k]}\n\n'
    for a in artifacts_by_chapter[k].values():
        name=Path(a['path']).name;portable+=f'- [{name}]({name})\n'
    name=packages[k]['path'];portable+=f'- [可编辑TeX与TikZ源码包]({name})\n\n'
portable+='869项公式、几何与内容核验通过；十份成品已复查版面，五份源码包的两个入口均已独立编译并核对页数、正文一致。本合集为审阅样章。\n'
payload={n:(O/n).read_bytes() for n in all_outputs};payload['README.md']=portable.encode()
collection_manifest={n:hashlib.sha256(d).hexdigest() for n,d in payload.items()};payload['bundle-manifest.json']=(json.dumps(collection_manifest,ensure_ascii=False,indent=2)+'\n').encode()
collection=O/'第20—24章_图文与解答修订合集.zip'
with zipfile.ZipFile(collection,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in payload.items():
        zi=zipfile.ZipInfo(name,date_time=(2026,10,23,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,data)
with zipfile.ZipFile(collection) as z:
    assert z.testzip() is None and len(z.namelist())==17
    for n,digest in collection_manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==digest
docs=[H/'README.md',O/'第20—24章图文与解答检查清单.md']+[O/f'第{k}章交付清单.md' for k in chapters]
checked=[]
for doc in docs:
    for target in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if target.startswith(('http://','https://')):continue
        p=Path(target) if target.startswith('/') else doc.parent/target
        if p.resolve()!=H/'final_delivery_checks.json':assert p.exists(),f'Broken link: {doc} {target}'
        checked.append(str(p.resolve().relative_to(W)))
for relative,digest in evidence.items():assert sha(B/relative)==digest
assert read(B/'chapter_status.json')['release_status']=='not_ready'
write(H/'final_delivery_checks.json',dict(status='passed',artifacts=artifacts_by_chapter,editable_sources={k:dict(path=packages[k]['path'],sha256=packages[k]['sha256']) for k in chapters},
    collection=dict(path=str(collection.relative_to(W)),sha256=sha(collection),files=17,manifest=collection_manifest),manifests=manifests,evidence_sha256=evidence,
    checked_links=checked,chapter_status_sha256=sha(B/'chapter_status.json'),unresolved_findings=[],release_status='not_ready'))
print('Delivered chapters 20–24: 219 + 53 pages; 417 + 120 figures; all 170 questions illustrated; 869 checks passed.')
print('Ten PDFs, five independently compiled editable ZIPs and the 17-file collection verified.')
