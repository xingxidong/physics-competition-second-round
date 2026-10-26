from pathlib import Path
import json,hashlib,sys,os,shutil,re

R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((R/n).read_text())
revision='ch28-expanded-20261024';date='2026-10-24'
names={'chapter-28-sample':'高中物理竞赛二轮讲义_第28章_量子论_含详解.pdf',
       'chapter-28-training-sample':'高中物理竞赛二轮训练_第28章_量子论_无解答.pdf'}
evidence=['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json',
          'pdf_checks.json','visual_review.json','package_checks.json','bundle_compile_checks.json']
zipname='第28章_可编辑TeX与TikZ源码.zip'
allowed={'README.md','sample/xes-second-round/README.md',
         'sample/xes-second-round/chapter_status.json','output/pdf/二轮/审阅样章/README.md'}
def checked():
    current={p.name:sha(p)for p in sorted((B/'chapters').glob('ch28*.tex'))}
    assert len(current)==9
    for f in ['content_checks.json','physics_checks.json','source_audit.json',
              'editorial_review.json','package_checks.json','visual_review.json']:
        d=read(f);assert d['source_tex_sha256']==current,(f,'stale sources')
        assert not d.get('unresolved_findings',[]),f
    for f in ['content_checks.json','physics_checks.json','package_checks.json',
              'bundle_compile_checks.json','visual_review.json']:
        assert read(f)['status']=='passed',f
    pdfs=read('pdf_checks.json');visual=read('visual_review.json')
    for p,h in visual['reviewed_image_sha256'].items():assert sha(R/p)==h,('stale visual',p)
    for tag in names:
        d=pdfs[tag];p=B/'build'/tag/'main.pdf'
        assert d['status']=='passed' and not d['errors'] and sha(p)==d['pdf_sha256']
        assert visual['pdf_sha256'][tag]==sha(p)
        for f,h in d['inputs'].items():assert sha(B/f)==h,('stale build',f)
    package=read('package_checks.json');bundle=read('bundle_compile_checks.json')
    assert sha(R/zipname)==package['sha256']==bundle['zip_sha256']
    for entry,tag in [('main','chapter-28-sample'),('training','chapter-28-training-sample')]:
        d=bundle['entry_points'][entry]
        assert d['project_pdf_sha256']==pdfs[tag]['pdf_sha256']
        assert d['pages']==pdfs[tag]['pages']
    for p,h in read('previous_outputs.json').items():assert sha(W/p)==h,('prior output changed',p)
    protected={p:h for p,h in read('initial_state.json').items()if p not in allowed}
    for p,h in protected.items():assert sha(W/p)==h,('prior source changed',p)
    return current,pdfs,protected

def link(label,p):return '['+label+']('+str(p)+')'

def prepare():
    current,pdfs,protected=checked();content=read('content_checks.json');package=read('package_checks.json')
    lp=pdfs['chapter-28-sample']['pages'];tp=pdfs['chapter-28-training-sample']['pages']
    assert (lp,tp)==(32,9)
    counts={k:content[k]for k in ['examples','practices','solutions','figures','training_figures','levels']}
    artifacts={tag:dict(path=str((O/n).relative_to(W)),sha256=pdfs[tag]['pdf_sha256'],
        pages=pdfs[tag]['pages'],figures=pdfs[tag]['figure_count'],status='sample_reviewed')for tag,n in names.items()}
    meta=dict(status='sample_reviewed',completed_on=date,revision=revision,chapter=28,
        scope='第28章量子论续编；原理论、原题小问与原图映射，知识推导、逐题图文解答、物理核算及两版排版复核。',
        counts=counts,inputs=pdfs['chapter-28-sample']['inputs'],artifacts=artifacts,
        editable_source=dict(path=str((O/zipname).relative_to(W)),sha256=package['sha256'],files=14),
        source_mapping='reviews/'+revision+'/source_audit.json',
        physics_checks_this_revision=dict(count=132,scope=read('physics_checks.json')['scope']),
        evidence_sha256={'reviews/'+revision+'/'+f:sha(R/f)for f in evidence},
        visual_review='reviews/'+revision+'/visual_review.json',unresolved_findings=[],release_status='not_ready')
    old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
    status=json.loads(json.dumps(old,ensure_ascii=False))
    status['chapters']['28']=dict(status='sample_reviewed',**counts,pages=lp,training_pages=tp,
        verified_on=date,language_style='使用准确、直接的物理术语；知识讲解包含推导、条件和检验。',
        notes='原2页理论、7道综合题全部小问及2组原图已映射。10例24练、34份详解均有TikZ题图、解图和明确引用。132项物理核验通过，两版41页、99次图形呈现完成复核；14文件源码包两入口由实际ZIP解压独立编译，与项目PDF页数和正文一致。',
        evidence='reviews/'+revision+'/README.md')
    status['sample_revision_history'].append(dict(revision=revision,completed_on=date,chapters=[28],
        reason='续编量子论，完成连续知识讲解与逐题图文详解。',previous_states={'28':old['chapters']['28']},
        evidence='reviews/'+revision+'/README.md'))
    contents={B/'reviews/chapter-28-sample.json':json.dumps(meta,ensure_ascii=False,indent=2)+'\n',
              B/'chapter_status.json':json.dumps(status,ensure_ascii=False,indent=2)+'\n'}
    delivery=O/'第28章交付清单.md';review=R/'README.md'
    paragraph='第28章《量子论》续编完成：32页含详解讲义、9页无解答训练册，10道例题、24道分层训练（A层7题、B层10题、C层7题）、34份详解及75幅编号图。每题均有可编辑TikZ题图、解图和解答中的图号引用。'
    checks='原2页理论、7道综合题的全部小问及2组原图已对照映射。知识讲解由模态计数、约化质量、归一化和边界条件展开，选读部分说明作用量、有限费米气体、重力干涉与磁场量子化。132项公式、积分、数值和极限核验通过，两版41页、99次图形呈现完成复核。编译无未解引用、缺字及溢出警告，未发现整页空白或正文内部大面积留白候选；封面、目录及末页正常留白另计。14文件源码包从实际ZIP解压后独立编译，两入口页数、提取正文与项目PDF一致。'
    contents[delivery]='# 第28章《量子论》交付清单\n\n完成日期：2026-10-24。\n\n'+paragraph+'\n\n'+''.join(
        '- '+link(label,O/n)+'\n'for label,n in [('含详解讲义｜32页',names['chapter-28-sample']),
        ('无解答训练册｜9页',names['chapter-28-training-sample']),('可编辑TeX与TikZ源码｜14文件',zipname)])+'\n'+checks+'\n\n'+link('详细编审和核验记录',review)+'。第1—28章现均有审阅样章，全书尚未正式发布。\n'
    contents[review]='# 第28章《量子论》续编与核验记录\n\n完成日期：2026-10-24。\n\n'+paragraph+'\n\n'+checks+'\n\n原件映射范围为《兴趣二阶春季》物理页143—144（印刷页139—140）及217—221（印刷页73—77）。7道原题对应练28.14—28.20，保留全部小问和图中关系，并补充确定答案所需的模型与约定。纠正角频率谱系数、负束缚能和精细结构常数的长度比；区分机械动量与正则动量、固定能量路径与固定时端点、三晶片出口的实际强度与条件归一化强度。反冲题的30度属于靶核；五费米子的最低空间激发应利用第三层尚未占据的自旋态。顶夸克参数按题给值作模型估算。详见'+link('来源逐项映射',R/'source_audit.json')+'。\n\n知识讲解按模型建立、推导、适用条件和检验审读，未用条目堆积替代解释。132项为脚本核验用例数，不等同132个独立定理。图形采用页面与图形拼版逐一查看，对变更拼版和密集标签放大复查；结论不代表外部专家签字或绝对无误保证。\n\n证据文件：\n\n'+''.join('- '+link(f,R/f)+'\n'for f in evidence)+'\n'+link('学生文件和可编辑源码',delivery)+'。第1—27章源码、既有PDF与ZIP及既有编审元数据指纹均核对保留；book.json、style.tex未改动。第28章状态为sample_reviewed，全书保持not_ready，未生成新的分卷或总册。\n'
    for p in [W/'README.md',B/'README.md',O/'README.md']:
        s=(R/'previous'/p.relative_to(W)).read_text()
        if p==W/'README.md':
            marker='- [第27章《相对论》讲义、训练册及可编辑TikZ]'
            assert marker in s
            s=s.replace(marker,'- '+link('第28章《量子论》讲义、训练册及可编辑TikZ',delivery)+'\n'+marker,1)
            s=s.replace('二轮第1—27章审阅讲义','二轮第1—28章审阅讲义')
        elif p==B/'README.md':
            marker='## 2026-10-24：第27章《相对论》续编完成'
            notice='## 2026-10-24：第28章《量子论》续编完成\n\n'+paragraph+' '+checks+' 见'+link('本章交付清单',delivery)+'及'+link('核验记录',review)+'。第1—28章均已有审阅样章，全书尚未正式发布。下方较早续编与批次检查记录保留当时范围。\n\n'
            assert marker in s;s=s.replace(marker,notice+marker,1)
            row='| 第27章 相对论 | 40 | 11 | 审阅样章 |'
            assert row in s;s=s.replace(row,row+'\n| 第28章 量子论 | 32 | 9 | 审阅样章 |',1)
            oldsentence='第1—27章现已完成审阅样章，第28章尚未编写。'
            assert oldsentence in s;s=s.replace(oldsentence,'第1—28章现均已完成审阅样章。')
        else:
            assert s.startswith('# 二轮审阅样章\n\n最新续编：')
            s=s.replace('# 二轮审阅样章\n\n最新续编：','# 二轮审阅样章\n\n最新续编：'+link('第28章《量子论》交付清单',delivery)+'。32页讲义、9页训练册及可编辑TeX/TikZ源码已交付，含10例24练、34份详解和75幅编号图。\n\n此前续编：',1)
            s=s.replace('第1—27章已有审阅样章','第1—28章已有审阅样章').replace('第28章尚待编写，全书未正式发布。','全书未正式发布。')
            row='| 第28章 量子论 | '+link('32页',O/names['chapter-28-sample'])+' | '+link('9页',O/names['chapter-28-training-sample'])+' | 10 / 24 / 34 | 75 |'
            lines=s.splitlines();at=next(i for i,l in enumerate(lines)if l.startswith('| 第27章 '))
            lines.insert(at+1,row);s='\n'.join(lines)+'\n'
        contents[p]=s
    contents[R/'WORKING.md']='# 第28章完成检查点\n\n2026-10-24：第28章《量子论》9份TeX源已完成。讲义32页、训练9页，10例24练、34份图文详解、75幅讲义图、24幅训练图。原2页理论、7道综合题及2组原图完成映射；132项物理检查通过。两版PDF检查、全部页面与图形拼版复核、实际源码ZIP两入口独立编译通过。分页已修正末题孤立图页与练28.2页底孤悬标题。\n\n交付文件及证据见本目录README和审阅样章/第28章交付清单.md。第1—28章均为审阅样章；全书仍为not_ready。未开始额外章节，未发布新分卷或总册。第1—27章、book/style及旧交付文件保留。\n'
    print(json.dumps({str(p):s for p,s in contents.items()},ensure_ascii=False))

def copy_outputs():
    checked()
    for tag,n in names.items():
        target=O/n;tmp=target.with_suffix('.pdf.tmp')
        shutil.copyfile(B/'build'/tag/'main.pdf',tmp);os.replace(tmp,target)
    target=O/zipname;tmp=target.with_suffix('.zip.tmp')
    shutil.copyfile(R/zipname,tmp);os.replace(tmp,target)
    print('Copied two reviewed PDFs and editable source ZIP.')

def verify():
    current,pdfs,protected=checked()
    old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
    status=json.loads((B/'chapter_status.json').read_text())
    for k,v in old['chapters'].items():
        if k!='28':assert status['chapters'][k]==v,('other chapter status changed',k)
    assert status['release_status']=='not_ready'
    assert status['chapters']['28']['status']=='sample_reviewed'
    assert status['historical_chapters']==old['historical_chapters']
    assert status['formal_outputs_unchanged']==old['formal_outputs_unchanged']
    meta=json.loads((B/'reviews/chapter-28-sample.json').read_text())
    for a in meta['artifacts'].values():assert sha(W/a['path'])==a['sha256']
    assert sha(O/zipname)==meta['editable_source']['sha256']
    docs=[W/'README.md',B/'README.md',O/'README.md',O/'第28章交付清单.md',R/'README.md']
    for p in docs:
        for u in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if '://'in u:continue
            target=Path(u);target=target if target.is_absolute()else p.parent/target
            assert target.exists(),('broken link',str(p),u)
    for p,h in meta['evidence_sha256'].items():assert sha(B/p)==h
    assert set(status['chapters'])==set(old['chapters'])
    assert len(status['sample_revision_history'])==len(old['sample_revision_history'])+1
    record=dict(status='passed',completed_on=date,source_tex_sha256=current,
        pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},
        editable_zip_sha256=sha(O/zipname),metadata_sha256=sha(B/'reviews/chapter-28-sample.json'),
        chapter_status_sha256=sha(B/'chapter_status.json'),evidence_sha256=meta['evidence_sha256'],
        protected_source_files=len(protected),unchanged_previous_outputs=len(read('previous_outputs.json')),
        document_sha256={str(p.relative_to(W)):sha(p)for p in docs},
        other_chapters_unchanged=True,all_28_chapters_have_samples=True,release_status='not_ready',
        book_and_style_unchanged=True,unresolved_findings=[])
    print(json.dumps(record,ensure_ascii=False,indent=2))

if __name__=='__main__':
    {'prepare':prepare,'copy':copy_outputs,'verify':verify}[sys.argv[1]]()
