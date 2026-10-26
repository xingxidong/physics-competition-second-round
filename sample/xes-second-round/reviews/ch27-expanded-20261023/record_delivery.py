from pathlib import Path
import json,hashlib,sys,os,shutil,re

R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((R/n).read_text())
revision='ch27-expanded-20261023';date='2026-10-24'
names={'chapter-27-sample':'高中物理竞赛二轮讲义_第27章_相对论_含详解.pdf',
       'chapter-27-training-sample':'高中物理竞赛二轮训练_第27章_相对论_无解答.pdf'}
package=read('package_checks.json');zipname=package['path']

def checked():
    current={p.name:sha(p) for p in sorted((B/'chapters').glob('ch27*.tex'))}
    for f in ['content_checks.json','physics_checks.json','source_audit.json','editorial_review.json','package_checks.json','visual_review.json']:
        d=read(f);assert d['source_tex_sha256']==current,(f,'stale sources')
    for f in ['content_checks.json','physics_checks.json','package_checks.json','bundle_compile_checks.json','visual_review.json']:
        assert read(f)['status']=='passed',f
    pdfs=read('pdf_checks.json');visual=read('visual_review.json')
    for p,h in visual['reviewed_image_sha256'].items():assert sha(R/p)==h,('stale visual evidence',p)
    for tag,n in names.items():
        pdf=B/'build'/tag/'main.pdf';d=pdfs[tag]
        assert d['status']=='passed' and not d['errors'] and sha(pdf)==d['pdf_sha256']
        assert visual['pdf_sha256'][tag]==sha(pdf)
        for p,h in d['inputs'].items():assert sha(B/p)==h,('stale build',p)
    bundle=read('bundle_compile_checks.json')
    assert sha(R/zipname)==package['sha256']==bundle['zip_sha256']
    for entry,tag in [('main','chapter-27-sample'),('training','chapter-27-training-sample')]:
        assert bundle['entry_points'][entry]['project_pdf_sha256']==pdfs[tag]['pdf_sha256']
        assert bundle['entry_points'][entry]['pages']==pdfs[tag]['pages']
    for p,h in read('previous_outputs.json').items():assert sha(W/p)==h,('prior output changed',p)
    allowed={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json','output/pdf/二轮/审阅样章/README.md'}
    protected={p:h for p,h in read('initial_state.json').items() if p not in allowed}
    for p,h in protected.items():assert sha(W/p)==h,('prior source changed',p)
    return current,pdfs,protected

def prepare():
    current,pdfs,protected=checked()
    artifacts={tag:dict(path=str((O/n).relative_to(W)),sha256=d['pdf_sha256'],pages=d['pages'],figures=d['figure_count'],status='sample_reviewed') for tag,n in names.items() for d in [pdfs[tag]]}
    inputs=dict(pdfs['chapter-27-sample']['inputs'])
    evidence=['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','package_checks.json','bundle_compile_checks.json']
    meta=dict(status='sample_reviewed',completed_on=date,revision=revision,chapter=27,
        scope='第27章相对论续编；原理论、原题小问与原图映射，知识推导、图文解答、物理核算及两版排版复核。',
        counts=dict(examples=10,practices=24,solutions=34,figures=77,training_figures=26,levels=dict(A=7,B=10,C=7)),
        inputs=inputs,artifacts=artifacts,editable_source=dict(path=str((O/zipname).relative_to(W)),sha256=package['sha256'],files=14),
        source_mapping='reviews/'+revision+'/source_audit.json',physics_checks_this_revision=dict(count=171,scope=read('physics_checks.json')['scope']),
        evidence_sha256={'reviews/'+revision+'/'+f:sha(R/f) for f in evidence},visual_review='reviews/'+revision+'/visual_review.json',
        unresolved_findings=[],release_status='not_ready')
    status=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
    status['chapters']['27']=dict(status='sample_reviewed',examples=10,practices=24,solutions=34,figures=77,training_figures=26,pages=40,training_pages=11,verified_on=date,
        language_style='使用准确、直接的物理术语；知识讲解包含推导、条件和检验。',
        notes='保留并核对原5页理论、14道综合题及9组原图。每题均有TikZ题图、解图及解答中的明确引用；171项公式、数值及极限核验通过。两版51页完成页面与图形复核；14文件源码包两入口独立编译并核对正文和页数一致。',
        evidence='reviews/'+revision+'/README.md')
    status['sample_revision_history'].append(dict(revision=revision,completed_on=date,chapters=[27],reason='续编相对论，补全知识讲解和逐题图文详解。',previous_states={'27':{'status':'not_started'}},evidence='reviews/'+revision+'/README.md'))
    contents={B/'reviews/chapter-27-sample.json':json.dumps(meta,ensure_ascii=False,indent=2)+'\n',B/'chapter_status.json':json.dumps(status,ensure_ascii=False,indent=2)+'\n'}
    def link(label,p):return '['+label+']('+str(p)+')'
    delivery=O/'第27章交付清单.md';review=R/'README.md'
    paragraph='第27章《相对论》续编完成：40页含详解讲义、11页无解答训练册，10道例题、24道分层训练（A层7题、B层10题、C层7题）、34份详解及77幅编号图。每题均有可编辑TikZ题图、解图和解答中的图号引用。'
    checks='原5页理论、14道综合题的题设与小问、9组原图已对照映射。补全洛伦兹变换、四动量、三维力与固有加速度、反应阈值和四电流的推导；选读部分说明加速刚性、辐射角功率与移动边界。171项公式、数值及极限核验通过，两版51页和103次图形呈现完成复核。编译无未解引用、缺字及溢出警告，未发现整页空白或正文内部大面积留白候选；封面、目录和末页的正常留白另计。14文件源码包从实际ZIP解压后独立编译，两入口的页数、正文均与交付版一致。'
    contents[delivery]='# 第27章《相对论》交付清单\n\n完成日期：2026-10-24。\n\n'+paragraph+'\n\n'+''.join('- '+link(label,O/name)+'\n' for label,name in [('含详解讲义｜40页',names['chapter-27-sample']),('无解答训练册｜11页',names['chapter-27-training-sample']),('可编辑TeX与TikZ源码｜14文件',zipname)])+'\n'+checks+'\n\n'+link('详细编审和核验记录',review)+'。本章状态为审阅样章，全书尚未正式发布；下一章为第28章《量子论》。\n'
    contents[review]='# 第27章《相对论》续编与核验记录\n\n开始于2026-10-23，完成于2026-10-24。\n\n'+paragraph+'\n\n'+checks+'\n\n原件映射范围为《兴趣二阶春季》物理页115—119（印刷页111—115）及193—206（印刷页49—62）。运动学、物质与相互作用各7道原题均保留核心条件和小问；额外注明必要模型。纠正加速器电场方向，保留导线题的任意换系速度，区分恒星实际位置与光学天空、局域时钟校准与永久同步，以及两类辐射功率定义。追逐题同时保留全程曲线和信号未来截获图。详见'+link('逐项来源审查',R/'source_audit.json')+'。\n\n171项为脚本中的检查用例数，其中连续反冲包含多步、多个参数的用例，并非171个独立定理。知识讲解通过原理论逐项映射及人工教学审查核对，篇幅统计仅供辅助。\n\n证据文件：\n\n'+''.join('- '+link(f,R/f)+'\n' for f in evidence)+'\n'+link('学生文件与源码交付清单',delivery)+'。第1—26章源码、既有PDF与ZIP指纹已核对保留；第28章仍未开始。`book.json`、`style.tex`和正式发布目录未改动。\n'
    for p in [W/'README.md',B/'README.md',O/'README.md']:
        s=(R/'previous'/p.relative_to(W)).read_text()
        if p==W/'README.md':
            s=s.replace('- [知识讲解与分页修订交付清单]', '- '+link('第27章《相对论》讲义、训练册及可编辑TikZ',delivery)+'\n- [知识讲解与分页修订交付清单]',1).replace('二轮第1—26章审阅讲义','二轮第1—27章审阅讲义')
        elif p==B/'README.md':
            marker='## 2026-10-23：知识讲解与分页修订完成'
            notice='## 2026-10-24：第27章《相对论》续编完成\n\n'+paragraph+' '+checks+' 见'+link('本章交付清单',delivery)+'及'+link('核验记录',review)+'。下一章为第28章《量子论》，全书尚未正式发布。下方第1—26章的批次页数与检查记录保留其原有范围。\n\n'
            assert marker in s;s=s.replace(marker,notice+marker,1)
            row='| 第26章 物理光学 | 37 | 7 | 审阅样章 |';assert row in s;s=s.replace(row,row+'\n| 第27章 相对论 | 40 | 11 | 审阅样章 |',1)
            s=s.replace('第1—24章现已完成审阅样章，第25—28章尚未编写。','第1—27章现已完成审阅样章，第28章尚未编写。')
        else:
            s=s.replace('# 二轮审阅样章\n\n','# 二轮审阅样章\n\n最新续编：'+link('第27章《相对论》交付清单',delivery)+'。40页讲义、11页训练册及可编辑TeX/TikZ源码已交付，含10例24练、34份详解和77幅编号图。\n\n',1)
            s=s.replace('最新版本：[知识讲解与分页修订交付清单]','第1—26章修订批次：[知识讲解与分页修订交付清单]',1).replace('当前52份PDF','该批52份PDF')
            s=s.replace('第1—26章已有审阅样章','第1—27章已有审阅样章').replace('第27—28章尚待编写','第28章尚待编写')
            row='| 第27章 相对论 | '+link('40页',O/names['chapter-27-sample'])+' | '+link('11页',O/names['chapter-27-training-sample'])+' | 10 / 24 / 34 | 77 |'
            lines=s.splitlines();at=next(i for i,l in enumerate(lines)if l.startswith('| 第26章 '));lines.insert(at+1,row);s='\n'.join(lines)+'\n'
        contents[p]=s
    contents[R/'WORKING.md']='# 第27章完成检查点\n\n2026-10-24：第27章《相对论》正文与9份TeX源已完成。讲义40页、训练11页，10例24练、34份图文详解、77幅讲义图、26幅训练图。原5页理论、14道综合题、9组原图已映射；171项物理检查通过，最终PDF与实际ZIP两入口独立编译通过。最终图形复核修正了望远镜、加速器磁场标签、动量图与导线题静止电荷标记。\n\n交付文件与完整证据见本目录README和审阅样章/第27章交付清单.md。下一章为第28章《量子论》；保持not_started。全书保持not_ready；第1—26章、book/style及旧交付文件保留。\n'
    print(json.dumps({str(p):s for p,s in contents.items()},ensure_ascii=False))

def copy_outputs():
    checked()
    for tag,n in names.items():
        target=O/n;tmp=target.with_suffix('.pdf.tmp');shutil.copyfile(B/'build'/tag/'main.pdf',tmp);os.replace(tmp,target)
    target=O/zipname;tmp=target.with_suffix('.zip.tmp');shutil.copyfile(R/zipname,tmp);os.replace(tmp,target)
    print('Copied two reviewed PDFs and editable source ZIP.')

def verify():
    current,pdfs,protected=checked()
    original=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text());status=json.loads((B/'chapter_status.json').read_text())
    for k,v in original['chapters'].items():
        if k!='27':assert status['chapters'][k]==v,('other chapter status changed',k)
    assert status['release_status']=='not_ready' and status['chapters']['28']['status']=='not_started'
    meta=json.loads((B/'reviews/chapter-27-sample.json').read_text())
    for a in meta['artifacts'].values():assert sha(W/a['path'])==a['sha256']
    assert sha(O/zipname)==meta['editable_source']['sha256']
    docs=[W/'README.md',B/'README.md',O/'README.md',O/'第27章交付清单.md',R/'README.md']
    for p in docs:
        for u in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if '://' in u:continue
            target=Path(u);target=target if target.is_absolute() else p.parent/target
            assert target.exists(),('broken document link',str(p),u)
    evidence=meta['evidence_sha256']
    for p,h in evidence.items():assert sha(B/p)==h
    record=dict(status='passed',completed_on=date,source_tex_sha256=current,pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},
        editable_zip_sha256=sha(O/zipname),metadata_sha256=sha(B/'reviews/chapter-27-sample.json'),chapter_status_sha256=sha(B/'chapter_status.json'),
        evidence_sha256=evidence,protected_source_files=len(protected),unchanged_previous_outputs=len(read('previous_outputs.json')),
        document_sha256={str(p.relative_to(W)):sha(p)for p in docs},other_chapters_unchanged=True,release_status='not_ready',next_chapter=28,unresolved_findings=[])
    print(json.dumps(record,ensure_ascii=False,indent=2))

if __name__=='__main__':
    {'prepare':prepare,'copy':copy_outputs,'verify':verify}[sys.argv[1]]()
