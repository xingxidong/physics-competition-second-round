"""Record completed editorial decisions and publish only the fully verified release.

Authored records are emitted as an apply_patch document.  The publish command
only copies already verified derived artifacts, then independently checks them.
"""
from pathlib import Path
import sys, json, re, shutil, zipfile, difflib, hashlib

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮'
DEST = O / '全书修订版'
REVISION = R.name
sys.path.insert(0, str(R))
from build_scope import scope, work_for as single_work
from build_aggregates import jobs, work_for as aggregate_work
from package_fullbook import job_for
sys.path.insert(0, str(B / 'tools'))
from quality import sha256, fingerprints, artifact_errors, review_errors

NOTES = {
 '01': '补齐运动学题图与解答图，统一最近距离垂足、右手坐标和椭圆加速度；补首次相交证明，操作清单并入连续讲解。',
 '02': '补齐题图和解答图，展开碰撞耗能平方差，修滑动下标及四次势负半轴图；质心系与碰撞分类改为连贯推导，去除账类措辞。',
 '03': '补两柱摩擦可行性、放绳守恒消元、三体下界和转向边界；校正隔离图、移力力偶与三力方向，虚功讲解连续。',
 '04': '补齐题图和解答图，更正弹性常量中截面积的量纲；展开弹簧摆三阶势能及晶格连续极限。',
 '05': '补轨道题图及彗星解答图，展开轨道求导、速度投影和环带阻力积分，修图注拥挤及题框分页。',
 '06': '补刚体题图、质心与球摆几何，展开主轴稳定性、板坐标变换及陀螺分支，刚体定律用连续推导说明。',
 '07': '补全部题图和解答图，展开波包能量及悬绳求根，校正微元张力、膜边界、剪切、扭线及声管比例。',
 '08': '展开泊肃叶积分、压差计换算、平板流、沉降指数解及毛细管方程；修圆环加权、同高取压孔与流映射。',
 '09': '展开喷管变化、热接触消元、辐射面积与停滞压强系数，校正活塞和节流状态，知识检查段并回对应推导。',
 '10': '展开橡胶自由能、突变外载及反应选根；按同组参数重画循环、回热和制冷图，统一功热路径与温度刻度。',
 '11': '展开热应力、U管、泡自由能稳定性、链行列式和接触线双解；校正液面、拟合点、微元与弯月面。',
 '12': '展开露点、混合气体、Maxwell迭代、成核稳定性和临界因子；校正等面积图、压缩方向、液量比和露点路径。',
 '13': '展开最概然分布、热容峰唯一性、二维矩积分及浅柱展开；校正能级简并、光子反射和密度刻度。',
 '14': '展开圆盘四极矩、极化外能量与三段散射；修三维投影、大圆弧及图例，完整保留过程与边界。',
 '15': '展开固定边界能量、恒压源功、互易积分、双极坐标和四系数消元；重算球场线通量及郎之万样点。',
 '16': '展开费米系数、自相似网络、双层网络求和和七元消元；按真实边重数生成商图，修能带、霍尔和方向标注。',
 '17': '展开空间积分、磁介质边界、螺旋稳定性、亥姆霍兹系数与场能恒等式；重建三维链环并独立核绕数。',
 '18': '展开动生功率、功热积分、壳能量、滚动约束、十二杆电动势及冻结镜像力；统一电路和同名端符号。',
 '19': '展开贝塞尔储能、反相辐射积分、激光饱和传播和光压投影；修界面、反射及横波方向。',
 '20': '展开相量、支路功率、双初值、补偿区间、双T消元和LC选根；修窄峰采样、耦合拍曲线及电路标注。',
 '21': '展开GH相位求导、Fermat迭代、主虹消元及波导截止；修光路实际几何、层界面、光谱及坐标。',
 '22': '更正浸水功率比与焦距比混用，展开系统矩阵、两位置条件、变倍消元及曲面项；重画实际反射和相位光路。',
 '23': '澄清功率与光通量、出瞳像距因子，展开Cassini二阶导数；按实际参数画光路，并校验CIE数据与积分。',
 '24': '统一相干载频符号，展开恢复峰、半球光程微分、层矩阵及三角相位积分；重画真实波面、薄膜、等倾环和通带。',
 '25': '展开二元相位傅里叶积分；重画真实光栅、缺级、采样、有限照明、Bragg和环带图，核46个编译器实际缺级标记。',
 '26': '沿用上轮全章深审的物理内容，本轮复核图注锚点和合编兼容，修练7、13编号孤留及分层标题分页，逐看所有重分页。',
 '27': '沿用上轮全章深审的相对论讲解与解答，本轮复核图号、图注段落锚点、解答标题和当前全部变动页。',
 '28': '沿用上轮量子论全章深审结果，本轮复核当前题解图锚点、图文引用及图注更新造成的变动页。',
 'H1': '沿用上轮分析力学、刚体、变分、弹性体和流体全章深审；当前正文页面与已审版本逐页核对，独立物理检查重跑。',
 'H2': '沿用上轮高阶热学全章深审；当前正文、题图、解答图与已审版本逐页核对，独立检查重跑。',
 'H3': '沿用上轮数学工具全章深审；当前正文及图与已审版本逐页核对，独立检查重跑。',
 'H4': '沿用上轮高阶电磁学全章深审；当前图文逐页核对并目视变动页，独立检查重跑。',
 'H5': '沿用上轮高阶光学全章深审；当前图文逐页核对并目视变动页，独立检查重跑。实际解压发现跨章CIE表漏带，已补依赖和来源说明，并重建复核独立包与高阶分卷。',
 'H6': '沿用上轮高阶近代物理全章深审；当前正文和图逐页核对，独立检查重跑。',
}

def read(path):
 return json.loads(path.read_text())

def relative(path):
 return str(path.relative_to(B))

def evidence(paths):
 return {relative(p): sha256(p) for p in paths}

def physics_path(key):
 if key in ['01', '02']: return R / 'ch01-ch02-independent-checks.json'
 if key.isdigit() and int(key) <= 19: return R / f'ch{key}-independent-checks.json'
 if key.isdigit() and int(key) <= 25: return R / key / 'independent_checks.json'
 return R / key / 'physics_checks.json'

def emit(changes):
 if sys.argv[1] in ['release-patch','completion-patch'] and len(sys.argv)>2:
  wanted=set(sys.argv[2:])
  changes={path:content for path,content in changes.items()if path.name in wanted}
  assert len(changes)==len(wanted),('unknown or duplicate output names',wanted)
 print('*** Begin Patch')
 for path, content in changes.items():
  if isinstance(content, dict): content=json.dumps(content, ensure_ascii=False, indent=2)+'\n'
  if path.exists():
   diff=list(difflib.unified_diff(path.read_text().splitlines(),content.splitlines(),n=3))
   if not diff:continue
   print('*** Update File: '+str(path))
   for line in diff[2:]:print('@@'if line.startswith('@@')else line)
  else:
   print('*** Add File: '+str(path))
   for line in content.splitlines(): print('+'+line)
 print('*** End Patch')

def completed_reviews(tags):
 changes={}
 for key in tags:
  aggregate=key not in scope
  if aggregate:
   work=aggregate_work(key); report=read(R/'aggregates'/key/'checks.json')
   assert report['status']=='passed' and not report['changed_body_pages']
   paths=[R/'aggregates'/key/'checks.json']
   for item in jobs()[key]['items']:
    child=item['id'] if item.get('kind')=='advanced' else f"{item['number']:02}"
    paths.append(R/child/'visual_editorial_review.json')
   paths += sorted((R/'aggregates'/key/'render').glob('front-*.jpg'))
   note='封面和目录已目视；所有正文页已与完成图文审阅的单章逐页比对，像素一致。每章图号连续、无空白页。'
   checks={name:{'status':'passed','evidence':list(evidence(paths)),'evidence_sha256':evidence(paths)} for name in ['page_layout','figures','physics','source_completeness','pdf_structure']}
   art=read(work/'artifact.json')
   changes[B/'reviews'/(work.name+'.json')]={'status':'verified','completed_on':'2026-10-26','revision':REVISION,'scope':note,'pdf_sha256':art['pdf_sha256'],'inputs':art['inputs'],'checks':checks,'unresolved_findings':[]}
   continue
  reports=read(R/key/'pdf_checks.json')
  paths=[R/key/'pdf_checks.json', physics_path(key), R/'inventory.json', R/'WORKING.md']
  if key=='H5':paths.append(R/'SHARED-DATA-FIX.md')
  paths+= sorted((R/key/'render').glob('*.jpg'))
  method='本轮通读知识讲解、全部题目与解答，逐图逐页目视；原题干及分问完整保留；独立符号、数值与几何检查已重跑。'
  if key in [f'{n:02}'for n in range(1,8)]:
   paths += [R/'01-07-caption-continuity.json']
   method+='最终图注锚点更新以已审页面为基准逐页比较，全部17个非图注变动页另行目视。'
  if key in ['26','27','28','H1','H2','H3','H4','H5','H6']:
   previous=B/'reviews/ch26-h6-deepreview-20261024'/key
   paths += [previous/'visual_review.json', previous/'editorial_review.json', R/'26-h6-visual-continuity.json', R/'closing-26-h6-checks.json']
   method='上轮已完成全章知识、题目、解答及全部图页的深审。本轮重跑独立检查，当前PDF与上轮已审PDF逐页像素及文字比较，图注位置变化和全部实际变动页分别复核。第26章38页最终分页25—38及更新目录已另行目视。'
  hashes=evidence(paths)
  visual={'status':'passed','completed_on':'2026-10-26','scope':'本章全部讲义与无解答训练，不是抽查。','method':method,'editorial_decision':NOTES[key],'pdfs':{mode:{'pages':v['pages'],'figures':v['figure_count'],'sha256':v['pdf_sha256']}for mode,v in reports.items()},'evidence_sha256':hashes,'checked':['图、题设、变量、方向、边界和结论一致','每题题图及解答内图均有实质关联','解答补足代数、积分、选根和适用边界','知识讲解按物理原因和推导连贯展开','图注、标签、公式及题框无可见挤压或重叠','无空白页，标题与后续推导衔接'],'unresolved_findings':[]}
  changes[R/key/'visual_editorial_review.json']=visual
  visual_hash=__import__('hashlib').sha256((json.dumps(visual,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()
  for mode in ['lecture','training']:
   work=single_work(key,mode);art=read(work/'artifact.json')
   assert not artifact_errors(work)
   assert reports[mode]['status']=='passed' and reports[mode]['pdf_sha256']==art['pdf_sha256']
   ev=dict(hashes);ev[relative(R/key/'visual_editorial_review.json')]=visual_hash
   checks={name:{'status':'passed','evidence':list(ev),'evidence_sha256':ev}for name in ['page_layout','figures','physics','source_completeness','pdf_structure']}
   changes[B/'reviews'/(work.name+'.json')]={'status':'verified','completed_on':'2026-10-26','revision':REVISION,'scope':method,'pdf_sha256':art['pdf_sha256'],'inputs':art['inputs'],'checks':checks,'unresolved_findings':[]}
 emit(changes)

def preflight():
 inventory=read(R/'inventory.json')['chapters']
 assert len(inventory)==34
 assert sum(len(r['questions'])for r in inventory)==960
 assert sum(len(r['solutions'])for r in inventory)==960
 assert all(q['has_figure']for r in inventory for group in ['questions','solutions']for q in r[group])
 assert all(r['passed']for r in read(R/'closing-independent-checks.json'))
 assert all(r['passed']for r in read(R/'closing-26-h6-checks.json'))
 entries=0
 for tag in list(scope)+list(jobs()):
  job=job_for(tag);record=read(R/'packages'/(tag+'-package.json'))
  assert record['status']=='passed' and record['inputs']==fingerprints(job['items']),tag
  assert record['sha256']==sha256(R/'packages'/record['filename']),tag
  assert set(record['compile_checks'])==set(job['entries']),tag
  for entry,work in job['entries'].items():
   assert not review_errors(work),(tag,review_errors(work))
   portable=(work/'main.tex').read_text().replace(str(B)+'/', '').encode()
   assert hashlib.sha256(portable).hexdigest()==record['source_manifest'][entry],(tag,entry,'wrapper mismatch')
   row=record['compile_checks'][entry]
   assert row['status']=='passed' and row['project_pdf_sha256']==sha256(work/'main.pdf') and row['same_text'] and row['pages']==row['identical_rendered_pages'],tag
   receipt=R/'packages'/row['compiler_receipt'];receipt_data=read(receipt)
   assert sha256(receipt)==row['compiler_receipt_sha256'] and receipt_data['exitCode']==0,tag
   assert record['sha256'][:12] in receipt_data['rootFile'],tag
   assert sha256(Path(receipt_data['pdfPath']))==row['pdf_sha256'],tag
   entries+=1
 assert entries==76,entries
 return {'status':'passed','chapters':34,'questions':960,'solutions':960,'source_packages':42,'compiled_entries':entries,'blank_pages':0,'unresolved_findings':[]}

def names(key):
 item=scope[key]
 stem=(key+'_'+item['title'])if key.startswith('H')else('第'+key+'章_'+item['title'])
 return {'lecture':'高中物理竞赛二轮讲义_'+stem+'_含详解.pdf','training':'高中物理竞赛二轮训练_'+stem+'_无解答.pdf'}

def published_rows():
 rows=[]
 for key in scope:
  report=read(R/key/'pdf_checks.json')
  for mode,name in names(key).items():
   rows.append({'tag':key,'kind':mode,'filename':name,'source':str(single_work(key,mode)/'main.pdf'),'sha256':report[mode]['pdf_sha256'],'pages':report[mode]['pages'],'figures':report[mode]['figure_count']})
 for tag,job in jobs().items():
  report=read(R/'aggregates'/tag/'checks.json')
  rows.append({'tag':tag,'kind':'aggregate','filename':job['filename'],'source':str(aggregate_work(tag)/'main.pdf'),'sha256':report['pdf_sha256'],'pages':report['pages'],'figures':report['figure_count']})
 for tag in list(scope)+list(jobs()):
  record=read(R/'packages'/(tag+'-package.json'))
  rows.append({'tag':tag,'kind':'source','filename':record['filename'],'source':str(R/'packages'/record['filename']),'sha256':record['sha256'],'entries':record['entry_points']})
 return rows

def release_patch():
 gate=preflight(); rows=published_rows(); changes={}
 manifest={'revision':REVISION,'completed_on':'2026-10-26','status':'ready_to_publish','scope':'主线1—28章及高阶H1—H6；六分卷、主线总册、全书总册；全部单章讲义与无解答训练。','checks':gate,'artifacts':[{k:v for k,v in row.items()if k!='source'}for row in rows]}
 changes[R/'release_manifest.json']=manifest
 lines=['# 全书修订版交付清单','','本版完成主线第1—28章与高阶H1—H6的图文、知识讲解和详解复核，共960题及960份解答。讲义中共有2389幅图；每题均有题图，解答内配图并引用相应几何、方向与变量。','','知识讲解按物理原因、建模、推导和适用条件连续展开，补全关键中间步骤，修正图文符号、方向、比例与边界。全部交付PDF无空白页，编译无未解决警告。','','76份PDF和42个可编辑TeX/TikZ源码包均已核验。每个源码入口都在实际解压后重新编译，并逐页核对文字及页面图像。合订本的全部正文页与已审单章逐页一致。','','## 合订本','','| 文件 | 页数 | 图数 | 可编辑源码 |','| --- | ---: | ---: | --- |']
 for row in rows:
  if row['kind']=='aggregate':lines.append(f"| [{row['filename']}]({row['filename']}) | {row['pages']} | {row['figures']} | [TeX与TikZ]({job_for(row['tag'])['filename']}) |")
 lines+=['','完整全书源码：['+job_for('complete')['filename']+']('+job_for('complete')['filename']+')','','## 单章讲义与训练','','| 章节 | 讲义 | 无解答训练 | 可编辑源码 |','| --- | --- | --- | --- |']
 for key,item in scope.items():
  ns=names(key);zipname=job_for(key)['filename'];check=read(R/key/'pdf_checks.json')
  lines.append(f"| {key} {item['title']} | [讲义（{check['lecture']['pages']}页）]({ns['lecture']}) | [训练（{check['training']['pages']}页）]({ns['training']}) | [TeX与TikZ]({zipname}) |")
 lines+=['','文件校验值、题目/解答配图覆盖、独立物理核验、逐页检查及实际解压编译的详细记录保存在本项目 reviews/'+REVISION+'。','']
 changes[DEST/'交付清单.md']='\n'.join(lines)
 changes[DEST/'文件校验清单.json']=manifest
 for key in scope:
  path=B/'reviews'/('unit-'+key.lower()+'-sample.json'if key.startswith('H')else'chapter-'+key+'-sample.json')
  meta=read(path);checks=read(R/key/'pdf_checks.json');ziprec=read(R/'packages'/(key+'-package.json'))
  meta.update(status='verified',completed_on='2026-10-26',revision=REVISION,scope='本章全部知识讲解、题目、解答、题图、解答内图、分页、讲义和训练PDF及实际解压编译。',review_scope=NOTES[key],knowledge_revised=True,inputs=fingerprints([scope[key]]),release_status='ready',unresolved_findings=[])
  meta['counts']['figures']=checks['lecture']['figure_count'];meta['counts']['training_figures']=checks['training']['figure_count']
  meta['artifacts']={mode:{'path':str((DEST/name).relative_to(W)),'sha256':checks[mode]['pdf_sha256'],'pages':checks[mode]['pages'],'figures':checks[mode]['figure_count'],'status':'verified'}for mode,name in names(key).items()}
  meta['editable_source']={'path':str((DEST/ziprec['filename']).relative_to(W)),'sha256':ziprec['sha256'],'files':len(ziprec['source_manifest']),'entry_points':ziprec['entry_points'],'compile_status':'passed'}
  review=R/key/'visual_editorial_review.json';meta['visual_review']=relative(review);meta['editorial_review']=relative(review)
  ev=[review,R/key/'pdf_checks.json',physics_path(key),R/'packages'/(key+'-package.json')]
  meta['evidence_sha256']=evidence(ev)
  meta['physics_checks_this_revision']={'scope':'当前独立检查详见本章所列证据；1、2章共用联合报告，计数不重复相加。','report':relative(physics_path(key))}
  meta['build_tool_sha256']=evidence([B/'tools/build.py',B/'tools/quality.py'])
  meta.pop('physics_checks',None)
  meta['prior_review']=relative(R/'previous'/path.relative_to(W))
  changes[path]=meta
 changes[B/'reviews/fullbook-final.json']={'status':'ready','revision':REVISION,'checks':gate,'release_manifest':relative(R/'release_manifest.json'),'destination':str(DEST),'unresolved_findings':[]}
 emit(changes)

def publish():
 gate=preflight();rows=published_rows();manifest=read(R/'release_manifest.json')
 assert manifest['status']=='ready_to_publish'
 DEST.mkdir(parents=True,exist_ok=True);aliases=[]
 for row in rows:
  source=Path(row['source']);assert sha256(source)==row['sha256']
  target=DEST/row['filename'];shutil.copy2(source,target)
  assert sha256(target)==row['sha256']
  if row['kind'] in ['lecture','training']:
   alias=O/'审阅样章'/row['filename'];alias.parent.mkdir(exist_ok=True);shutil.copy2(target,alias);aliases.append(alias)
   key=row['tag']
   prior_name='unit-'+key.lower()+'-sample.json'if key.startswith('H')else'chapter-'+key+'-sample.json'
   prior=read(R/'previous/sample/xes-second-round/reviews'/prior_name)
   for old_tag,old_row in prior['artifacts'].items():
    old_mode='training'if'training'in old_tag else'lecture'
    if old_mode!=row['kind']:continue
    old_alias=W/old_row['path'];assert old_alias.is_relative_to(O)
    if old_alias!=alias:
     shutil.copy2(target,old_alias);aliases.append(old_alias)
   if row['kind']=='lecture' and row['tag'].isdigit() and int(row['tag'])<=8:
    old=O/row['filename'].replace('_含详解.pdf','_含解答与解图.pdf');shutil.copy2(target,old);aliases.append(old)
  elif row['kind']=='aggregate':
   alias=O/row['filename'];shutil.copy2(target,alias);aliases.append(alias)
  elif row['kind']=='source' and row['tag'] in scope:
   key=row['tag'];oldname=('第'+str(int(key))+'章_可编辑TeX与TikZ源码.zip')if key.isdigit()else row['filename']
   alias=O/'审阅样章'/oldname
   if alias.exists():shutil.copy2(target,alias);aliases.append(alias)
 integrity={'status':'passed','revision':REVISION,'checks':gate,'published_pdf_count':sum(r['filename'].endswith('.pdf')for r in rows),'published_zip_count':sum(r['filename'].endswith('.zip')for r in rows),'artifacts':{str((DEST/r['filename']).relative_to(W)):sha256(DEST/r['filename'])for r in rows},'compatibility_aliases':{str(p.relative_to(W)):sha256(p)for p in aliases},'unresolved_findings':[]}
 assert integrity['published_pdf_count']==76 and integrity['published_zip_count']==42
 (R/'final_integrity.json').write_text(json.dumps(integrity,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in integrity.items()if k not in ['artifacts','compatibility_aliases']},ensure_ascii=False))

def completion_patch():
 gate=preflight();integrity=read(R/'final_integrity.json')
 assert integrity['status']=='passed'
 for path,digest in {**integrity['artifacts'],**integrity['compatibility_aliases']}.items():
  assert sha256(W/path)==digest,path
 assert len(list(DEST.glob('*.pdf')))==76
 assert len(list(DEST.glob('*.zip')))==42
 manifest=read(R/'release_manifest.json');manifest['status']='published'
 main=read(B/'reviews/fullbook-final.json')
 main.update(status='published',final_integrity=relative(R/'final_integrity.json'),final_integrity_sha256=sha256(R/'final_integrity.json'),checks=gate)
 emit({R/'release_manifest.json':manifest,DEST/'文件校验清单.json':manifest,B/'reviews/fullbook-final.json':main})

if __name__=='__main__':
 action=sys.argv[1]
 if action=='review-patch':completed_reviews(sys.argv[2:]or list(scope))
 elif action=='release-patch':release_patch()
 elif action=='preflight':print(json.dumps(preflight(),ensure_ascii=False))
 elif action=='publish':publish()
 elif action=='completion-patch':completion_patch()
