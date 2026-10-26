"""Stage current review records and readable delivery lists for apply_patch."""
from pathlib import Path
import copy
import difflib
import hashlib
import json
import re
import sys

R=Path(__file__).resolve().parent
B=R.parents[1]
W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda d:json.dumps(d,ensure_ascii=False,indent=2)+'\n'
c=read(R/'content_checks.json');p=read(R/'pdf_checks.json')
z=read(R/'package_checks.json');ph=read(R/'physics_checks.json')
v=read(R/'visual_review.json');bundle=read(R/'bundle_checks.json')
editorial=read(R/'editorial_review.json')
assert all(d['status']=='passed'for d in [c,p,z,ph,v,bundle])
assert bundle['zip_sha256']==z['packages'][0]['sha256']
assert all(sha(W/name)==digest for name,digest in c['current_source_sha256'].items())
assert all(d['current_source_sha256']==c['current_source_sha256']for d in [p,z,ph,v])
edits={}
def edit(path,new):
    old=path.read_text()if path.exists()else None
    if old!=new:edits[str(path)]=dict(old=old,new=new)
link=lambda label,path:f'[{label}]({path})'
current_list=link('知识讲解与分页修订交付清单',O/'知识讲解与分页修订交付清单.md')
record_link=link('教学审查与验证记录',R/'README.md')
items={x['number']:x for x in read(B/'book.json')['chapters']}
knowledge=[d['chapter']for d in editorial['decisions']if d.get('knowledge_revised')]
state=read(B/'chapter_status.json')
previous=copy.deepcopy(state)
evidence_names=['content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','editorial_review.json','package_checks.json','bundle_checks.json']
evidence={f'reviews/knowledge-pedagogy-20261023/{name}':sha(R/name)for name in evidence_names}
rows=[]
for n in range(1,27):
    tag=f'chapter-{n:02d}-sample';training=f'chapter-{n:02d}-training-sample'
    lec=p['artifacts'][tag];train=p['artifacts'][training]
    label='讲解修订'if n in knowledge else('分页优化'if n in c['changed_chapters']else'保留')
    rows.append(f'| 第{n}章 {items[n]["title"]} | {label} | {link(str(lec["pages"])+"页",O/lec["output_name"])} | {link(str(train["pages"])+"页",O/train["output_name"])} | {lec["figure_count"]} |')
    if n not in c['changed_chapters']:continue
    status=state['chapters'][str(n)]
    status.update(status='sample_reviewed',pages=lec['pages'],training_pages=train['pages'],figures=lec['figure_count'],verified_on='2026-10-23',
        notes=f'知识讲解与分页复核：{label}，讲义{lec["pages"]}页、训练册{train["pages"]}页。原题、小问、答案正文和原TikZ保留。本批49项新增物理核验与52份当前PDF检查通过；历史来源审阅另存，当前仍为审阅样章。',
        knowledge_revision=dict(revision='knowledge-pedagogy-20261023',knowledge_revised=n in knowledge,evidence='reviews/knowledge-pedagogy-20261023/README.md'))
    prior=R/'previous'/f'sample/xes-second-round/reviews/chapter-{n:02d}-sample.json'
    old=read(prior)
    artifact=read(B/'build/knowledge-pedagogy-20261023'/tag/'artifact.json')
    package=next((d for d in z['packages']if d['chapters']==[n]),z['packages'][0])
    manifest=dict(status='sample_reviewed',completed_on='2026-10-23',revision='knowledge-pedagogy-20261023',chapter=n,
        scope='知识结构筛查与重点段落教学审查；当前版分页和PDF复核；原题与解答保留检查。',
        knowledge_revised=n in knowledge,
        counts={**{key:status[key]for key in ['examples','practices','solutions','figures']},'training_figures':train['figure_count']},
        inputs=artifact['inputs'],build_tool_sha256=c['build_tool_sha256'],
        artifacts={key:dict(path=str((O/d['output_name']).relative_to(W)),sha256=d['pdf_sha256'],pages=d['pages'],figures=d['figure_count'],status='sample_reviewed')for key,d in [(tag,lec),(training,train)]},
        editable_source=dict(path=str((O/package['name']).relative_to(W)),sha256=package['sha256'],files=package['files']),
        physics_checks_this_revision=dict(count=49,scope='全批新增解释的独立符号及数值核验，非本章单独49项。'),
        prior_review=str(prior.relative_to(B)),evidence_sha256=evidence,
        visual_review='reviews/knowledge-pedagogy-20261023/visual_review.json',
        unresolved_findings=[],release_status='not_ready')
    if 'source_mapping'in old:
        manifest['source_mapping']=old['source_mapping']
        manifest['source_mapping_scope']='保留历史原件映射，本轮以知识教学审查和正文保留验证为范围。'
    edit(B/f'reviews/chapter-{n:02d}-sample.json',dump(manifest))
state['sample_revision_history'].append(dict(revision='knowledge-pedagogy-20261023',completed_on='2026-10-23',
    chapters=c['changed_chapters'],knowledge_revised_chapters=knowledge,
    reason='补足知识讲解的推导和物理意义，调整基础与选读层次，删除不必要的强制分页。',
    previous_states={str(n):previous['chapters'][str(n)]for n in c['changed_chapters']},
    evidence='reviews/knowledge-pedagogy-20261023/README.md'))
edit(B/'chapter_status.json',dump(state))
table='\n'.join(['| 章节 | 本轮处理 | 含详解讲义 | 无解答训练册 | 讲义编号图 |','|---|---|---|---|---:|']+rows)
total_pages=sum(d['pages']for d in p['artifacts'].values())
blank_before=read(R/'blank_pages_before.json')
summary=f'全26章完成结构筛查与重点教学审查，11章补写或修正知识讲解，25章优化连续排版。当前52份PDF共{total_pages}页；其中50份重新编译，第8章两版保留。704道题、小问和704份解答正文完整保留。'
pedagogy='''审查按“物理问题—模型与变量—关键推导—适用条件—检验与迁移”展开。第3章把四组分类罗列改成连续建模说明；第13章补热库、归一化、涨落与光子压力的推导；第20章补有效值、傅里叶系数、幅相、匹配、共振和无限网络的计算来源；第24—26章补相位投影、振幅积分、分辨与波包展宽的解释。

第18章调整为先讲固定与运动回路，再进入时空二形式选读，补齐RC端口方程到指数响应。第5章修复断行破坏的不等号。完整且简洁的既有推导保留，分类表或操作步骤只有在正文已讲清时才作为归纳使用。'''
page_summary=f'当前52份PDF均未发现整页空白。原有27处正文内部大面积留白候选，本轮复查后剩余{p["sparse_count"]}处（筛查阈值为内容末端低于正文高度的58%，封面、目录和末页另计）。删除55处强制分页及一处提前换页阈值，第6章过长练习框允许跨页。未以缩字号或压缩题目内容减少页数。'
sources='\n'.join('- '+link(d['name'],O/d['name'])+f'：{d["files"]}个文件。'+('此名称用于兼容上次交付链接。'if d.get('compatibility_name')else'')for d in z['packages'])
delivery=f'''# 知识讲解与分页修订交付清单

2026-10-23。{summary}

{pedagogy}

## 当前PDF

{table}

## 空白页与留白

{page_summary}

## 可编辑源码

{sources}

汇总包提供26章各自的讲义与训练入口，图形保留TikZ源码。第1章训练入口按该章使用的旧宏名生成，并已独立解包编译核对。

## 验证范围

49项独立物理核验通过；52份当前PDF完成空白页、引用、图号、缺字、越页、公式溢出和结构检查。人工复核新增知识段落、相关续页、新图及原留白位置；全部训练册正文与本轮前一致。汇总源码包的6个代表入口已独立编译，并与工程PDF核对页数、正文。

{record_link}。本轮是知识结构与重点段落教学审查，原始资料的历史逐页映射继续保留；全书仍为审阅稿，第27、28章尚未编写。
'''
edit(O/'知识讲解与分页修订交付清单.md',delivery)
notes='\n'.join(f'| 第{d["chapter"]}章 | {d["decision"]} |'for d in editorial['decisions'])
report=f'''# 知识讲解与空白页复核

2026-10-23。{summary}

{pedagogy}

## 教学审查

26章按标题分为541段，列表、短说明和公式密度筛出52个结构候选；长度仅用于定位，须结合上下文判断。短的临界参数消元等本身已有完整推导，保留。操作步骤若有前后论证支持，也可保留为归纳。

| 章节 | 处理判断 |
|---|---|
{notes}

## 分页与成品

{page_summary}

另对目录中1份旧第8章“待审阅底稿”作了空白页检查，也未发现空白页；该旧文件不计入当前52份交付。{current_list}列出当前页数和链接。

{table}

## 证据

- [结构与正文保留](content_checks.json)：704题及解答正文不变，642段原TikZ保留，共享样式与书目不变；[教学判断](editorial_review.json)记录逐章取舍。
- [新增推导核验](physics_checks.json)：49项符号与数值检查；历史版本的70项、107项等检查不移作本轮结论。
- [PDF检查](pdf_checks.json)与[目视复核](visual_review.json)：对应本版源与PDF指纹。原留白页见[修改前指标](blank_pages_before.json)及before/图集，修改后见after/。
- [源码包检查](package_checks.json)与[实际解包编译](bundle_checks.json)：6个代表入口核对正文和页数；其余入口完成路径与源码哈希检查。
- [最终交付一致性](final_delivery_checks.json)：绑定交付PDF、源码包、当前版本记录和本地链接。

本轮前384个已本地化源文件、PDF与元数据保存于previous/，指纹见baseline.json。第8章云端旧审阅占位未读取或改写，本章源码与当前两份成品保持不变。编译指纹排除不参与TeX编译的assets目录MD历史说明，全部实际图、数据、TeX仍核对。正式总册未发布。
'''
edit(R/'README.md',report)

# Update the current progress surfaces while preserving dated history.
project=(B/'README.md').read_text()
notice=f'## 2026-10-23：知识讲解与分页修订完成\n\n{summary} {page_summary} 见{current_list}及{record_link}。下方续编、解答修订的页数与检查次数保留为历史版本；当前以进度表和本轮清单为准。\n\n'
project=project.replace('## 2026-10-23：题目解答补写完成',notice+'## 2026-10-23：题目解答补写完成',1)
for n in range(1,27):
    a=p['artifacts'][f'chapter-{n:02d}-sample'];t=p['artifacts'][f'chapter-{n:02d}-training-sample']
    project=re.sub(rf'^\| 第{n}章 [^|]+\| \d+ \| \d+ \| 审阅样章 \|$',f'| 第{n}章 {items[n]["title"]} | {a["pages"]} | {t["pages"]} | 审阅样章 |',project,flags=re.M)
edit(B/'README.md',project)
top=(W/'README.md').read_text();top=top.replace('- [',f'- {current_list}：知识讲解与空白页检查后的当前版本。\n- [',1)
edit(W/'README.md',top)
output=(O/'README.md').read_text();head,rest=output.split('\n',1)
output=head+f'\n\n最新版本：{current_list}。{summary} {page_summary}\n\n以下解答及续编条目为此前修订记录，现有PDF链接已指向本轮成品，页数以新清单为准。\n'+rest
for n in range(1,27):
    a=p['artifacts'][f'chapter-{n:02d}-sample'];t=p['artifacts'][f'chapter-{n:02d}-training-sample']
    def row(m):
        cells=m[0].split('|')
        if len(cells)>=7 and '['in cells[2]:
            cells[2]=re.sub(r'\[\d+页\]',f'[{a["pages"]}页]',cells[2]);cells[3]=re.sub(r'\[\d+页\]',f'[{t["pages"]}页]',cells[3]);cells[5]=f' {a["figure_count"]} '
        return '|'.join(cells)
    output=re.sub(rf'^\| 第{n}章 [^\n]+$',row,output,flags=re.M)
edit(O/'README.md',output)
for name in ['解答修订交付清单.md']+[f'第{n}章交付清单.md'for n in range(20,27)]:
    path=O/name;text=path.read_text();head,rest=text.split('\n',1)
    edit(path,head+f'\n\n后续知识讲解与分页版本已更新，当前文件和页数见{current_list}。以下保留本次之前的修订范围、页数及检查次数。\n'+rest)
edit(R/'WORKING.md','# 本轮知识讲解与分页修订已完成\n\n当前结果、验证范围与交付链接见README.md；最终哈希见final_delivery_checks.json。原704题及答案正文、642段原TikZ保留。\n')
if '--patch-chunk' in sys.argv:
    index=int(sys.argv[sys.argv.index('--patch-chunk')+1])
    patches={}
    for path,d in list(edits.items())[4*index:4*index+4]:
        if d['old'] is None:
            patch='*** Add File: '+path+'\n'+''.join('+'+line+'\n' for line in d['new'].splitlines())
        else:
            diff=list(difflib.unified_diff(d['old'].splitlines(),d['new'].splitlines(),n=3))[2:]
            patch='*** Update File: '+path+'\n'+'\n'.join('@@' if line.startswith('@@') else line for line in diff)+'\n'
        patches[path]='*** Begin Patch\n'+patch+'*** End Patch'
    print(json.dumps(patches,ensure_ascii=False))
elif '--summary'in sys.argv:print(json.dumps({name:dict(old_chars=len(d['old']or''),new_chars=len(d['new']))for name,d in edits.items()},ensure_ascii=False))
elif '--chunk'in sys.argv:
    index=int(sys.argv[sys.argv.index('--chunk')+1]);print(json.dumps(dict(list(edits.items())[4*index:4*index+4]),ensure_ascii=False))
else:print(json.dumps(edits,ensure_ascii=False))
