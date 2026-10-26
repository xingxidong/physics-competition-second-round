from pathlib import Path
import json,hashlib,sys,shutil,os,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((R/n).read_text())
revision='h1-expanded-20261024';date='2026-10-24'
names={'unit-h1-sample':'高中物理竞赛二轮讲义_H1_力学_含详解.pdf','unit-h1-training-sample':'高中物理竞赛二轮训练_H1_力学_无解答.pdf'}
zipname='H1_力学_可编辑TeX与TikZ源码.zip'
evidence=['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','pdf_checks.json','visual_review.json','visual_source_comparison.json','visual_before.json','package_checks.json','bundle_compile_checks.json']
mutable={'README.md','sample/xes-second-round/README.md','sample/xes-second-round/chapter_status.json','output/pdf/二轮/审阅样章/README.md'}
def link(label,p):return '['+label+']('+str(p)+')'
def checked():
 current={p.name:sha(p)for p in sorted((B/'advanced').glob('h1*.tex'))};assert len(current)==50
 for f in ['source_audit.json','editorial_review.json','content_checks.json','physics_checks.json','visual_review.json','visual_source_comparison.json','package_checks.json']:
  data=read(f);assert data['status']=='passed'and data['source_tex_sha256']==current,('stale evidence',f);assert not data.get('unresolved_findings',[])
 visual=read('visual_review.json');pdfs=read('pdf_checks.json')
 for p,h in visual['reviewed_image_sha256'].items():assert sha(R/p)==h,p
 for tag in names:
  d=pdfs[tag];assert d['status']=='passed'and not d['errors']and not d['blank_pages']
  assert d['pdf_sha256']==sha(B/'build'/tag/'main.pdf')==visual['pdf_sha256'][tag]
  for p,h in d['inputs'].items():assert sha(B/p)==h,p
 pack=read('package_checks.json');bund=read('bundle_compile_checks.json')
 assert pack['sha256']==sha(R/zipname)==bund['zip_sha256']and pack['files']==55
 for entry,tag in [('main','unit-h1-sample'),('training','unit-h1-training-sample')]:
  d=bund['entry_points'][entry];assert d['status']=='passed'and d['project_pdf_sha256']==pdfs[tag]['pdf_sha256']and d['pages']==pdfs[tag]['pages']
 protected={p:h for p,h in read('initial_state.json').items()if p not in mutable}
 for p,h in protected.items():assert sha(W/p)==h,('old source changed',p)
 for p,h in read('previous_outputs.json').items():assert sha(W/p)==h,('old output changed',p)
 return current,pdfs,protected

def prepare():
 current,pdfs,protected=checked();assert(pdfs['unit-h1-sample']['pages'],pdfs['unit-h1-training-sample']['pages'])==(40,9)
 counts={k:read('content_checks.json')[k]for k in ['examples','practices','solutions','figures','training_figures','levels']}
 artifacts={tag:dict(path=str((O/n).relative_to(W)),sha256=pdfs[tag]['pdf_sha256'],pages=pdfs[tag]['pages'],figures=pdfs[tag]['figure_count'],status='sample_reviewed')for tag,n in names.items()}
 meta=dict(status='sample_reviewed',completed_on=date,revision=revision,advanced_unit='H1',title='力学',
  scope='按原高阶目录衔接H1，覆盖分析力学、刚体、变分、弹性体、流体；原42问题逐项对应，缺失题设补成明确教学模型。',
  counts=counts,inputs=pdfs['unit-h1-sample']['inputs'],artifacts=artifacts,
  editable_source=dict(path=str((O/zipname).relative_to(W)),sha256=sha(R/zipname),files=55),
  physics_checks=dict(count=132,scope=read('physics_checks.json')['scope']),
  source_mapping='reviews/'+revision+'/source_audit.json',
  evidence_sha256={'reviews/'+revision+'/'+f:sha(R/f)for f in evidence},unresolved_findings=[],release_status='not_ready')
 old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text())
 status=json.loads(json.dumps(old,ensure_ascii=False))
 status.setdefault('advanced_units',{})['H1']=dict(status='sample_reviewed',title='力学',**counts,pages=40,training_pages=9,verified_on=date,
  notes='对照原62页、9个知识分题与42题。18例24练42份图文详解，92幅TikZ讲义图；每题题图解图齐备。132项核验通过，49页目视复查无整页空白。55文件源包实际解压，两入口独立编译一致。',evidence='reviews/'+revision+'/README.md')
 status['sample_revision_history'].append(dict(revision=revision,completed_on=date,advanced_units=['H1'],reason='按把这一章和下一章做完的要求，完成第28章后按原目录衔接H1。',previous_states={'H1':old.get('advanced_units',{}).get('H1','not_started')},evidence='reviews/'+revision+'/README.md'))
 delivery=O/'H1交付清单.md';review=R/'README.md'
 paragraph='H1《力学》已完成：40页含详解讲义、9页无解答训练册，18道例题、24道分层训练、42份图文解答、92幅讲义TikZ图及24幅训练题图。编号H1独立于正文第1—28章。'
 checks='对照原讲义物理页5—66的9个知识分题、42个问题及6组编号/无编号图。知识点按模型、推导、适用条件与检验展开；每题有题图、解图及明确图号引用。132项符号、矩阵、ODE、积分和边界核验通过；最终49页全部目视复查，无整页空白、内部大面积留白候选或文字越界。编译无缺字、溢出与未解引用警告。55文件源包已实际解压独立编译，页数与提取正文同项目PDF一致。'
 docs={B/'reviews/unit-h1-sample.json':json.dumps(meta,ensure_ascii=False,indent=2)+'\n',B/'chapter_status.json':json.dumps(status,ensure_ascii=False,indent=2)+'\n'}
 docs[delivery]='# H1《力学》交付清单\n\n2026-10-24。\n\n'+paragraph+'\n\n'+''.join('- '+link(label,O/n)+'\n'for label,n in [('含详解讲义｜40页',names['unit-h1-sample']),('无解答训练册｜9页',names['unit-h1-training-sample']),('可编辑TeX与TikZ源码｜55文件',zipname)])+'\n'+checks+'\n\n原稿中的“课上描述”和缺少载荷、支承或内压条件的问题已补为明确模型；模型选择、原公式纠错及逐题对应见'+link('编审记录',review)+'。此次按既有目录完成H1，不另设第29章。全书仍处于审阅阶段。\n'
 docs[review]='# H1《力学》完成编审记录\n\n2026-10-24。\n\n'+paragraph+'\n\n'+checks+'\n\n原62页中第42、66页虽无主要文本但含图，已纳入审图。四幅编号图与两组无编号题图均以TikZ重绘；原42题分别映射为18例与24练，所有实质求解目标保留。原仅题名的刚体摆、转动微扰、网络及六点环，和未定载荷的梁问题，明确补成可独立解答模型；具体说明见source_audit.json，未冒充恢复未知课堂口述。\n\n首轮目审全部92图，最终比较源码块后，75幅保持、17幅修订；修订图另看3张定向拼版，最终两版49页另看全部9张页面拼版。边界和留白脚本只作补充。132项是核验用例数，不等于132个独立定理。\n\n'+''.join('- '+link(f,R/f)+'\n'for f in evidence)+'\n'+link('交付清单',delivery)+'。第1—28章、book/style及69份既有PDF/ZIP保持不变。全书release_status仍为not_ready，未生成高阶合卷或新总册。\n'
 notice='2026-10-24：'+paragraph+' 见'+link('H1交付清单',delivery)+'。'
 for rel in ['README.md','sample/xes-second-round/README.md','output/pdf/二轮/审阅样章/README.md']:
  p=W/rel;text=(R/'previous'/rel).read_text();split=text.index('\n\n')
  text=text[:split]+'\n\n'+notice+text[split:]
  if rel=='sample/xes-second-round/README.md':
   row=next(l for l in text.splitlines()if l.startswith('| 第28章 '))
   text=text.replace(row,row+'\n| 高阶 H1 力学 | 40 | 9 | 审阅样章 |',1)
  if rel=='output/pdf/二轮/审阅样章/README.md':
   row=next(l for l in text.splitlines()if l.startswith('| 第28章 '))
   new='| 高阶 H1 力学 | '+link('40页',O/names['unit-h1-sample'])+' | '+link('9页',O/names['unit-h1-training-sample'])+' | 18 / 24 / 42 | 92 |'
   text=text.replace(row,row+'\n'+new,1)
  docs[p]=text
 docs[R/'WORKING.md']='# 本次两章工作已完成\n\n第28章《量子论》六规划主题补齐并交付54/13页、17例38练55份详解122图，证据在ch28-complete-20261024。下一章按原目录完成H1《力学》，交付40/9页、18例24练42份详解92图，132项核验、源码独立编译及49页复查通过。所有题图解图以可编辑TikZ交付。原书仅题名或缺条件的问题已补成明确模型，见source_audit.json。用户本次要求已完成；下次若继续，按目录应为H2《热学》，不要创建第29章。全书仍not_ready。\n'
 print(json.dumps({str(p):s for p,s in docs.items()},ensure_ascii=False))

def copy_outputs():
 checked()
 for tag,n in names.items():
  p=O/n;temp=p.with_suffix('.pdf.tmp');shutil.copyfile(B/'build'/tag/'main.pdf',temp);os.replace(temp,p)
 p=O/zipname;temp=p.with_suffix('.zip.tmp');shutil.copyfile(R/zipname,temp);os.replace(temp,p)
 print('Delivered H1 lecture, training, and editable sources.')

def verify():
 current,pdfs,protected=checked()
 old=json.loads((R/'previous/sample/xes-second-round/chapter_status.json').read_text());status=json.loads((B/'chapter_status.json').read_text())
 for key in ['chapters','historical_chapters','formal_outputs_unchanged','release_status']:assert status[key]==old[key],key
 assert len(status['sample_revision_history'])==len(old['sample_revision_history'])+1
 for key,value in old.get('advanced_units',{}).items():
  if key!='H1':assert status['advanced_units'][key]==value
 meta=json.loads((B/'reviews/unit-h1-sample.json').read_text())
 for d in meta['artifacts'].values():assert sha(W/d['path'])==d['sha256']
 assert sha(O/zipname)==meta['editable_source']['sha256']
 for p,h in meta['evidence_sha256'].items():assert sha(B/p)==h
 docs=[W/'README.md',B/'README.md',O/'README.md',O/'H1交付清单.md',R/'README.md']
 for p in docs:
  for u in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://'in u:continue
   target=Path(u);target=target if target.is_absolute()else p.parent/target;assert target.exists(),(p,u)
 print(json.dumps(dict(status='passed',completed_on=date,source_tex_sha256=current,
  pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},editable_zip_sha256=sha(O/zipname),
  protected_source_files=len(protected),unchanged_prior_outputs=len(read('previous_outputs.json')),
  metadata_sha256=sha(B/'reviews/unit-h1-sample.json'),chapter_status_sha256=sha(B/'chapter_status.json'),
  evidence_sha256=meta['evidence_sha256'],document_sha256={str(p.relative_to(W)):sha(p)for p in docs},
  all_main_chapters_unchanged=True,book_and_style_unchanged=True,release_status='not_ready',unresolved_findings=[]),ensure_ascii=False,indent=2))
if __name__=='__main__':{'prepare':prepare,'copy':copy_outputs,'verify':verify}[sys.argv[1]]()
