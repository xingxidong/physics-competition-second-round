from pathlib import Path
import json,shutil,sys,re
H=Path(__file__).resolve().parent;B=H.parents[1];ROOT=B.parents[1]
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors,sha256
names=['运动学','动力学','静力学','简谐振动'];ex=[10,6,5,5];pr=[24,21,18,14]
for f in ['revision_checks.json']+[f'ch{n:02}_regressions.json' for n in range(1,5)]:assert json.loads((H/f).read_text())['status']=='passed',f
statepath=B/'chapter_status.json';state=json.loads(statepath.read_text())
notes=[
'将重复的场模式类比改为平面波色散和固定端弦初值的具体推导，并用两质点方程讲清内力与质心运动，保留原知识内容。',
'滑轮题的光滑桌面、不可伸长轻绳和滑轮半径假设前置，并说明约束求导中的方向变化。',
'圆环斜杆改成两问并完整求解；平板车明确锁止过程与几何范围、证明接触冲量非负；双螺旋补齐起滑、自锁与停止；水带明确绷紧范围，小圆柱补静动摩擦关系。题图同步修改。',
'补周期与非周期外力叠加响应、方波例子及图；补两类二重操作、全部六个正交环模图及方程核验；统一绳题阶段符号，明确软链假设。']
outputs=[];dest=ROOT/'output/pdf/二轮/审阅样章';dest.mkdir(exist_ok=True)
for n,name in enumerate(names,1):
 checks=json.loads((H/f'ch{n:02}_pdf_checks.json').read_text());assert checks['status']=='passed'
 reportpath=B/f'reviews/chapter-{n:02}-sample.json';previous=json.loads(reportpath.read_text())
 prevpath=H/f'previous-ch{n:02}-review.json'
 if not prevpath.exists():prevpath.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
 artifacts={}
 for training in [False,True]:
  tag=f'chapter-{n:02}-'+('training-sample' if training else 'sample');w=B/'build'/tag
  assert not artifact_errors(w),artifact_errors(w)
  vals=checks['artifacts'][tag];assert sha256(w/'main.pdf')==vals['pdf_sha256']
  filename=f'高中物理竞赛二轮'+('训练' if training else '讲义')+f'_第{n:02}章_{name}_'+('无解答' if training else '含详解')+'.pdf'
  shutil.copy2(w/'main.pdf',dest/filename)
  artifacts[tag]={'path':str((dest/filename).relative_to(ROOT)),'sha256':sha256(dest/filename),'pages':vals['pages']}
  outputs.append(dict(chapter=n,mode='training' if training else 'lecture',**artifacts[tag],figures=vals['figures']))
 main=checks['artifacts'][f'chapter-{n:02}-sample'];training=checks['artifacts'][f'chapter-{n:02}-training-sample']
 report={'status':'sample_reviewed','completed_on':'2026-10-04','revision':'ch01-04-model-closure-and-source-gap-repair','scope':'本轮问题修订与相应内容核验；非全书发布或全量逐字复核','artifacts':artifacts,'inputs':json.loads((B/f'build/chapter-{n:02}-sample/artifact.json').read_text())['inputs'],'previous_review':str(prevpath.relative_to(B)),'pedagogical_review':notes[n-1],'source_review_scope':{'current_record':str((H/'source_crosswalk.md').relative_to(B)),'object_locations':str((H/'source_locations.json').relative_to(B)),'limits':'对象定位和文字量不能证明语义零遗漏；本轮仅对所列原页内容作针对性复核。'},'visual_review':{'scope':'修改涉及的页面与图放大检查；全部PDF作引用、文字与日志检查','new_or_revised_figures':{1:[],2:[],3:[24,26,27,37],4:[7,15]}[n]},'unresolved_findings_in_this_revision':[],'model_limits':(['练3.3数值对应补充后的固定环模型；练3.6有几何和锁止冲量理想化；练3.7为全长均匀导向；练3.9不求低初速松弛模型。'] if n==3 else ['真实苯分子30振型为原图轮廓矢量描摹，未独立重算分子谱；新增六质点标量模型的六个振型已逐一核验。'] if n==4 else []),'native_editor_compile':'因内置编译器不能读取多文件项目style.tex和系统字体，预览编译未通过；实际PDF使用现有XeLaTeX成功编译并检查。'}
 evidence=[H/'README.md',H/'source_crosswalk.md',H/'source_locations.json',H/'revision_checks.json',H/f'ch{n:02}_pdf_checks.json',H/f'ch{n:02}_regressions.json',H/'check_revision.py',H/f'check_pdf_{n:02}.py']
 report['evidence_sha256']={str(p.relative_to(B)):sha256(p) for p in evidence}
 reportpath.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 state.setdefault('sample_revision_history',[]).append(dict(chapter=n,superseded_on='2026-10-04',reason='修复本轮质量检查问题',previous_state=state['chapters'][str(n)]))
 state['chapters'][str(n)].update(status='sample_reviewed',pages=main['pages'],figures=main['figures'],examples=ex[n-1],practices=pr[n-1],solutions=ex[n-1]+pr[n-1],verified_on='2026-10-04',notes=f"本轮修订后讲义{main['pages']}页、{main['figures']}图；训练版{training['pages']}页。"+notes[n-1]+' 当前证据见reviews/ch01-04-revision-20261004及对应chapter-0N-sample.json。全书尚未发布。')
statepath.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n')
(H/'delivery.json').write_text(json.dumps({'status':'verified_and_copied','artifacts':outputs},ensure_ascii=False,indent=2)+'\n')
lines=['# 第1—4章当前审阅稿','', '2026-10-04本轮质量修订版。以下8份PDF已更新；仍为阶段审阅稿。','', '| 章节 | 讲义页数 | 编号图数 | 训练版页数 | 例题/训练 |','|---|---:|---:|---:|---|']
for n,name in enumerate(names,1):
 a,b=[o for o in outputs if o['chapter']==n];lines.append(f"| 第{n}章 {name} | {a['pages']} | {a['figures']} | {b['pages']} | {ex[n-1]}/{pr[n-1]} |")
lines+=['','## 文件','']
for o in outputs:
 name=Path(o['path']).name;lines.append(f'- [{name}]({name})')
lines+=['','本轮重点：第三章题设与解答对应、条件范围内分支补齐；第四章补非单频驱动和六环全振型，统一阶段符号；第一章去重复并补具体推导。题目总数保持不变，含详解版共103个解答块。','', '当前核验：`sample/xes-second-round/reviews/ch01-04-revision-20261004/`。来源及题设修订记录只保留在编审目录。苯分子30振型沿用原图矢量描摹，不能和已独立核验的六质点标量模型混为一谈。','', '现有XeLaTeX输出均通过；内置预览因多文件/字体读取限制未通过，此限制不影响本目录实际PDF。']
(dest/'README.md').write_text('\n'.join(lines)+'\n')
p=B/'README.md';s=p.read_text()
for n,name in enumerate(names,1):
 marker=f'## 第{n}章当前样章';start=s.index(marker);end=s.find('\n## ',start+len(marker));end=len(s) if end<0 else end
 a,b=[o for o in outputs if o['chapter']==n]
 section=f"{marker}\n\n2026-10-04修订：{a['pages']}页讲义、{a['figures']}幅编号图，{ex[n-1]}例{pr[n-1]}练；训练版{b['pages']}页。{notes[n-1]} 详见[本轮核验记录](reviews/ch01-04-revision-20261004/README.md)，输出与指纹见 `reviews/chapter-{n:02}-sample.json`。\n"
 s=s[:start]+section+s[end:]
p.write_text(s)
print(json.dumps(outputs,ensure_ascii=False,indent=2))
