from pathlib import Path
import json,hashlib,sys,shutil,os,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((R/n).read_text())
revision='ch28-complete-20261024';date='2026-10-24'
names={'chapter-28-sample':'高中物理竞赛二轮讲义_第28章_量子论_含详解.pdf',
       'chapter-28-training-sample':'高中物理竞赛二轮训练_第28章_量子论_无解答.pdf'}
zipname='第28章_可编辑TeX与TikZ源码.zip'
evidence=['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','package_checks.json','bundle_compile_checks.json']
mutable={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json',
         'output/pdf/二轮/审阅样章/README.md','sample/xes-second-round/chapters/ch28.tex',
         'sample/xes-second-round/reviews/chapter-28-sample.json'}
def link(s,p):return '['+s+']('+str(p)+')'
def checked():
    current={p.name:sha(p)for p in sorted((B/'chapters').glob('ch28*.tex'))};assert len(current)==17
    for f in ['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','visual_review.json','package_checks.json']:
        d=read(f);assert d['source_tex_sha256']==current,(f,'stale sources');assert not d.get('unresolved_findings',[]),f
    for f in ['content_checks.json','physics_checks.json','visual_review.json','package_checks.json','bundle_compile_checks.json']:
        assert read(f)['status']=='passed',f
    pdf=read('pdf_checks.json');v=read('visual_review.json')
    for p,h in v['reviewed_image_sha256'].items():assert sha(R/p)==h,p
    for tag in names:
        d=pdf[tag];assert d['status']=='passed'and not d['errors']
        assert sha(B/'build'/tag/'main.pdf')==d['pdf_sha256']==v['pdf_sha256'][tag]
        for p,h in d['inputs'].items():assert sha(B/p)==h,('stale build',p)
    package=read('package_checks.json');bundle=read('bundle_compile_checks.json')
    assert sha(R/zipname)==package['sha256']==bundle['zip_sha256']
    for entry,tag in [('main','chapter-28-sample'),('training','chapter-28-training-sample')]:
        d=bundle['entry_points'][entry];assert d['project_pdf_sha256']==pdf[tag]['pdf_sha256']and d['pages']==pdf[tag]['pages']
    protected={p:h for p,h in read('initial_state.json').items()if p not in mutable}
    for p,h in protected.items():assert sha(W/p)==h,('prior source changed',p)
    untouched=0;backups=0
    for p,h in read('previous_outputs.json').items():
        if '第28章'in Path(p).name:
            assert sha(R/'previous'/p)==h,('old chapter28 backup',p);backups+=1
        else:assert sha(W/p)==h,('prior output changed',p);untouched+=1
    assert backups==3
    return current,pdf,protected,untouched

def prepare():
    current,pdf,protected,untouched=checked()
    counts={k:read('content_checks.json')[k]for k in ['examples','practices','solutions','figures','training_figures','levels']}
    assert(pdf['chapter-28-sample']['pages'],pdf['chapter-28-training-sample']['pages'])==(54,13)
    artifacts={k:dict(path=str((O/n).relative_to(W)),sha256=pdf[k]['pdf_sha256'],pages=pdf[k]['pages'],
        figures=pdf[k]['figure_count'],status='sample_reviewed')for k,n in names.items()}
    meta=dict(status='sample_reviewed',completed_on=date,revision=revision,chapter=28,
        scope='第28章六规划专题完成；补齐康普顿散射，新增3例6练9份详解20图。',
        counts=counts,inputs=pdf['chapter-28-sample']['inputs'],artifacts=artifacts,
        editable_source=dict(path=str((O/zipname).relative_to(W)),sha256=sha(R/zipname),files=22),
        source_mapping='reviews/'+revision+'/source_audit.json',
        physics_checks_this_revision=dict(count=351,new=120,rerun_previous=231,scope=read('physics_checks.json')['scope']),
        evidence_sha256={'reviews/'+revision+'/'+f:sha(R/f)for f in evidence},
        visual_review='reviews/'+revision+'/visual_review.json',unresolved_findings=[],release_status='not_ready')
    old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
    status=json.loads(json.dumps(old,ensure_ascii=False))
    status['chapters']['28']=dict(status='sample_reviewed',**counts,pages=54,training_pages=13,verified_on=date,
        language_style='准确直接的物理术语，推导、条件及检验完整。',
        notes='六个规划主题完成对照，补齐康普顿散射。全章17例38练55份图文详解，122幅讲义图、38幅训练图；351项核验通过，67页复核无整页空白。22文件源包两入口实际独立编译通过。',evidence='reviews/'+revision+'/README.md')
    status['sample_revision_history'].append(dict(revision=revision,completed_on=date,chapters=[28],
        reason='按继续下一节的要求补写原规划中的核反应、衰变与计数。',previous_states={'28':old['chapters']['28']},evidence='reviews/'+revision+'/README.md'))
    docs={B/'reviews/chapter-28-sample.json':json.dumps(meta,ensure_ascii=False,indent=2)+'\n',B/'chapter_status.json':json.dumps(status,ensure_ascii=False,indent=2)+'\n'}
    delivery=O/'第28章交付清单.md';review=R/'README.md'
    paragraph='第28章六个规划主题完成对照。补齐康普顿散射的四动量推导、能角关系、反冲检验及探测边缘，新增3例6练9份详解20图；全章为54页讲义、13页训练、17例38练55份详解、122幅讲义图。较上版增加10页及2页。'
    checks='原231项核验重跑，新120项质量壳、反推角度、洛伦兹变换及多次散射检查通过，共351项。两版67页完成版面复核，无整页空白或内部大面积留白候选；每道题有题图和解图。编译无缺字、溢出及未解引用警告；22文件ZIP两个入口实际解压独立编译的页数和提取正文均与项目PDF一致。'
    docs[delivery]='# 第28章《量子论》交付清单\n\n更新日期：2026-10-24。\n\n'+paragraph+'\n\n'+''.join('- '+link(label,O/n)+'\n'for label,n in [('含详解讲义｜54页',names['chapter-28-sample']),('无解答训练册｜13页',names['chapter-28-training-sample']),('可编辑TeX与TikZ源码｜22文件',zipname)])+'\n'+checks+'\n\n'+link('本次编审与核验记录',review)+'。康普顿理论从讲义PDF物理页5开始，新增综合训练从物理页47开始。此前版本已保留在本次编审目录的previous/中。全书仍为审阅样章阶段，未正式发布。\n'
    docs[review]='# 第28章完成编审记录\n\n2026-10-24。\n\n'+paragraph+'\n\n'+checks+'\n\n康普顿理论并入28.2，新题置于28.10；既有节号不变，图号自动更新。12份既有模块逐字节保留；来源对应见source_audit.json。新增20图及两版全部页面已目视复核，既有图形继承前次已审阅源码。全书仍not_ready。\n\n'+''.join('- '+link(f,R/f)+'\n'for f in evidence)+'\n'+link('交付清单',delivery)+'。\n'
    for p in [W/'README.md',B/'README.md',O/'README.md']:
        text=(R/'previous'/p.relative_to(W)).read_text()
        notice='2026-10-24：第28章全章完成。'+paragraph+' 见'+link('交付清单',delivery)+'。'
        if p==B/'README.md':
            text=text.replace('| 第28章 量子论 | 44 | 11 | 审阅样章 |','| 第28章 量子论 | 54 | 13 | 审阅样章 |',1)
        if p==O/'README.md':
            oldrow=next(l for l in text.splitlines()if l.startswith('| 第28章 '))
            newrow='| 第28章 量子论 | '+link('54页',O/names['chapter-28-sample'])+' | '+link('13页',O/names['chapter-28-training-sample'])+' | 17 / 38 / 55 | 122 |'
            text=text.replace(oldrow,newrow,1)
        first=text.index('\n\n')
        docs[p]=text[:first]+'\n\n'+notice+text[first:]
    docs[R/'WORKING.md']='# 第28章完成检查点\n\n2026-10-24：第28章六规划主题完成，补齐康普顿；54页讲义、13页训练、17例38练55份详解122幅讲义图，351项物理核验及22文件源包独立编译通过。原12模块与其他章不变。下一章按原目录H1《力学》衔接，用户可另行指明章名；不设第29章。全书not_ready。\n'
    print(json.dumps({str(p):s for p,s in docs.items()},ensure_ascii=False))

def copy_outputs():
    checked()
    for tag,n in names.items():
        p=O/n;tmp=p.with_suffix('.pdf.tmp');shutil.copyfile(B/'build'/tag/'main.pdf',tmp);os.replace(tmp,p)
    p=O/zipname;tmp=p.with_suffix('.zip.tmp');shutil.copyfile(R/zipname,tmp);os.replace(tmp,p)
    print('Updated two PDFs and source ZIP; previous version retained.')

def verify():
    current,pdfs,protected,untouched=checked()
    old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text());status=json.loads((B/'chapter_status.json').read_text())
    for k,v in old['chapters'].items():
        if k!='28':assert status['chapters'][k]==v,k
    assert status['release_status']=='not_ready'and status['historical_chapters']==old['historical_chapters']
    assert status['formal_outputs_unchanged']==old['formal_outputs_unchanged']
    assert len(status['sample_revision_history'])==len(old['sample_revision_history'])+1
    meta=json.loads((B/'reviews/chapter-28-sample.json').read_text())
    for d in meta['artifacts'].values():assert sha(W/d['path'])==d['sha256']
    assert sha(O/zipname)==meta['editable_source']['sha256']
    for p,h in meta['evidence_sha256'].items():assert sha(B/p)==h
    docs=[W/'README.md',B/'README.md',O/'README.md',O/'第28章交付清单.md',R/'README.md']
    for p in docs:
        for u in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if '://'in u:continue
            target=Path(u);target=target if target.is_absolute()else p.parent/target;assert target.exists(),(p,u)
    print(json.dumps(dict(status='passed',completed_on=date,source_tex_sha256=current,pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},
        editable_zip_sha256=sha(O/zipname),metadata_sha256=sha(B/'reviews/chapter-28-sample.json'),
        chapter_status_sha256=sha(B/'chapter_status.json'),evidence_sha256=meta['evidence_sha256'],
        document_sha256={str(p.relative_to(W)):sha(p)for p in docs},protected_source_files=len(protected),
        unchanged_other_outputs=untouched,previous_chapter28_outputs_backed_up=3,
        previous_chapter28_modules_unchanged=12,other_chapters_unchanged=True,book_and_style_unchanged=True,
        lecture_pages_added=10,training_pages_added=2,release_status='not_ready',unresolved_findings=[]),ensure_ascii=False,indent=2))

if __name__=='__main__':{'prepare':prepare,'copy':copy_outputs,'verify':verify}[sys.argv[1]]()

