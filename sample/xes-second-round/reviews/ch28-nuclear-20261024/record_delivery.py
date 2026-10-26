from pathlib import Path
import json,hashlib,sys,shutil,os,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((R/n).read_text())
revision='ch28-nuclear-20261024';date='2026-10-24'
names={'chapter-28-sample':'高中物理竞赛二轮讲义_第28章_量子论_含详解.pdf',
       'chapter-28-training-sample':'高中物理竞赛二轮训练_第28章_量子论_无解答.pdf'}
zipname='第28章_可编辑TeX与TikZ源码.zip'
evidence=['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','package_checks.json','bundle_compile_checks.json']
mutable={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json',
         'output/pdf/二轮/审阅样章/README.md','sample/xes-second-round/chapters/ch28.tex',
         'sample/xes-second-round/reviews/chapter-28-sample.json'}
def link(s,p):return '['+s+']('+str(p)+')'
def checked():
    current={p.name:sha(p)for p in sorted((B/'chapters').glob('ch28*.tex'))};assert len(current)==13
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
    assert(pdf['chapter-28-sample']['pages'],pdf['chapter-28-training-sample']['pages'])==(44,11)
    artifacts={k:dict(path=str((O/n).relative_to(W)),sha256=pdf[k]['pdf_sha256'],pages=pdf[k]['pages'],
        figures=pdf[k]['figure_count'],status='sample_reviewed')for k,n in names.items()}
    meta=dict(status='sample_reviewed',completed_on=date,revision=revision,chapter=28,
        scope='续写第28.9节核反应、衰变与计数；保留原全部模块，增加4例8练及逐题图文详解。',
        counts=counts,inputs=pdf['chapter-28-sample']['inputs'],artifacts=artifacts,
        editable_source=dict(path=str((O/zipname).relative_to(W)),sha256=sha(R/zipname),files=18),
        source_mapping='reviews/'+revision+'/source_audit.json',
        physics_checks_this_revision=dict(count=231,new=99,rerun_previous=132,scope=read('physics_checks.json')['scope']),
        evidence_sha256={'reviews/'+revision+'/'+f:sha(R/f)for f in evidence},
        visual_review='reviews/'+revision+'/visual_review.json',unresolved_findings=[],release_status='not_ready')
    old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
    status=json.loads(json.dumps(old,ensure_ascii=False))
    status['chapters']['28']=dict(status='sample_reviewed',**counts,pages=44,training_pages=11,verified_on=date,
        language_style='使用准确、直接的物理术语；知识讲解包含推导、条件和检验。',
        notes='保留原2页理论、7题全部小问和2组原图的八份既有模块。续写28.9核反应、衰变与计数，新增4例8练12份图文详解、27幅图。现为14例32练46份详解、102幅讲义图和32幅训练图。231项物理核验通过；两版55页完成差异视觉复核，无整页空白或内部大面积留白候选。18文件源码包实际解压后两入口独立编译一致。样章齐备不等于151个规划专题均已验收；康普顿专题另待对照。',
        evidence='reviews/'+revision+'/README.md')
    status['sample_revision_history'].append(dict(revision=revision,completed_on=date,chapters=[28],
        reason='按继续下一节的要求补写原规划中的核反应、衰变与计数。',previous_states={'28':old['chapters']['28']},evidence='reviews/'+revision+'/README.md'))
    docs={B/'reviews/chapter-28-sample.json':json.dumps(meta,ensure_ascii=False,indent=2)+'\n',B/'chapter_status.json':json.dumps(status,ensure_ascii=False,indent=2)+'\n'}
    delivery=O/'第28章交付清单.md';review=R/'README.md'
    paragraph='已续写第28.9节《核反应、衰变与计数》，新增4道例题、8道分层训练、12份图文详解及27幅TikZ图。第28章现为44页讲义、11页无解答训练册，共14例32练、46份详解、102幅编号图；较上一版分别增加12页和2页。'
    checks='由质量定义和四动量推导反应阈能，由生存概率及源项方程推导衰变链，再建立有限时间窗、本底、二项/泊松和死时间模型。新增99项独立核验，原132项重跑，共231项通过。每道题均有题图、解图和明确引用。两版55页、134次图形呈现完成差异复核，未发现整页空白或正文内部大面积留白候选；封面、目录及末页正常留白另计。编译无缺字、溢出或未解引用警告，18文件源码ZIP的两个入口独立编译后，页数与提取正文均与项目PDF一致。'
    docs[delivery]='# 第28章《量子论》交付清单\n\n更新日期：2026-10-24。\n\n'+paragraph+'\n\n'+''.join('- '+link(label,O/n)+'\n'for label,n in [('含详解讲义｜44页',names['chapter-28-sample']),('无解答训练册｜11页',names['chapter-28-training-sample']),('可编辑TeX与TikZ源码｜18文件',zipname)])+'\n'+checks+'\n\n'+link('本次编审与核验记录',review)+'。新增节从讲义PDF物理页32、正文页30开始。此前版本已保留在本次编审目录的previous/中。全书仍为审阅样章阶段，未正式发布。\n'
    docs[review]='# 第28.9节《核反应、衰变与计数》续写记录\n\n2026-10-24。\n\n'+paragraph+'\n\n'+checks+'\n\n原规划明确要求28.5核过程主题；本次按现稿顺序落入28.9节，保留此前全部节号和图题编号。先对照一轮ch32核过程先修，另查看大题典4物理页360、361、554、555及MIT、NIST一手资料。新题按教学目标自编，不冒充原二轮题。八份既有正文模块逐字节保留，入口追加四份新TeX。来源和候选取舍见source_audit.json。\n\n231项指脚本核验用例数，不等同231个独立定理。视觉复核查看所有变更和新增拼版，20张未变拼版与前次已审阅证据指纹一致；自动边界及留白筛查不代替目视审查。已消除解图公式压线、时间窗间隔不一致及仅数行文字的末页。\n\n证据文件：\n\n'+''.join('- '+link(f,R/f)+'\n'for f in evidence)+'\n'+link('交付文件',delivery)+'。第1—27章、book/style、旧编审记录和66份既有PDF/ZIP保持；第28章旧两PDF及ZIP已备份。本次只完成核过程一节，未进行151个专题的全量覆盖验收。规划中的康普顿散射仍需专门对照扩写；没有另建第29章或高阶卷。\n'
    for p in [W/'README.md',B/'README.md',O/'README.md']:
        text=(R/'previous'/p.relative_to(W)).read_text()
        if p==W/'README.md':
            text=text.replace('第28章《量子论》讲义、训练册及可编辑TikZ','第28章《量子论》（新增核反应、衰变与计数）',1)
        elif p==B/'README.md':
            marker='## 2026-10-24：第28章《量子论》续编完成';assert marker in text
            notice='## 2026-10-24：续写第28.9节核反应、衰变与计数\n\n'+paragraph+' '+checks+' 见'+link('交付清单',delivery)+'及'+link('本次核验记录',review)+'。此前续编记录保留其当时版本。28章已有样章不代表151个规划专题均已验收，康普顿专题仍待专门对照。\n\n'
            text=text.replace(marker,notice+marker,1).replace('| 第28章 量子论 | 32 | 9 | 审阅样章 |','| 第28章 量子论 | 44 | 11 | 审阅样章 |',1)
        else:
            marker='最新续编：';start=text.index(marker);end=text.index('\n\n',start)
            text=text[:start]+'最新续写：'+link('第28.9节核反应、衰变与计数',delivery)+'。第28章现为44页讲义、11页训练册、14例32练46份详解及102幅编号图；本次新增4例8练、12份详解、27幅图，源码已同步更新。'+text[end:]
            oldrow=next(l for l in text.splitlines()if l.startswith('| 第28章 '))
            newrow='| 第28章 量子论 | '+link('44页',O/names['chapter-28-sample'])+' | '+link('11页',O/names['chapter-28-training-sample'])+' | 14 / 32 / 46 | 102 |'
            text=text.replace(oldrow,newrow,1)
        docs[p]=text
    docs[R/'WORKING.md']='# 第28.9节完成检查点\n\n2026-10-24：核反应、衰变与计数已完成。新增4例8练12份详解27幅图，整章14例32练46份详解102幅图，讲义44页、训练11页。源包18文件，两入口实际解压独立编译通过。原132项检查重跑，新99项检查通过，共231项。来源、知识讲解、图文引用与版面完成复核，详见本目录README。\n\n保留旧八份模块和第1—27章；旧第28章两PDF与ZIP已备份到previous/。全书仍not_ready，未生成新分卷和总册。若用户继续下一节，应先对照原规划28.2中的康普顿散射；当前章有光子反冲但尚无完整康普顿散射专题。不要把28章样章齐备视作全部151专题完成。\n'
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
        previous_chapter28_modules_unchanged=8,other_chapters_unchanged=True,book_and_style_unchanged=True,
        lecture_pages_added=12,training_pages_added=2,release_status='not_ready',unresolved_findings=[]),ensure_ascii=False,indent=2))

if __name__=='__main__':{'prepare':prepare,'copy':copy_outputs,'verify':verify}[sys.argv[1]]()
