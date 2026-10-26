from pathlib import Path
import json,hashlib,shutil,sys
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'));from quality import fingerprints,artifact_errors,sha256,write_json
item=next(x for x in json.loads((B/'book.json').read_text())['chapters'] if x['number']==20);inputs=fingerprints([item])
physics=json.loads((H/'physics_checks.json').read_text());content=json.loads((H/'content_checks.json').read_text());source=json.loads((H/'source_audit.json').read_text());pdfs=json.loads((H/'pdf_checks.json').read_text())
current={p.name:sha256(p) for p in (B/'chapters').glob('ch20*.tex')}
assert physics['source_tex_sha256']==current==content['source_tex_sha256']==source['source_tex_sha256']
assert physics['status']=='passed' and physics['count']==80
for kind in ['sample','training-sample']:
 tag='chapter-20-'+kind;work=B/'build'/tag;assert artifact_errors(work)==[];assert pdfs[tag]['errors']==[];assert pdfs[tag]['pdf_sha256']==sha256(work/'main.pdf')
visual=dict(status='passed',reviewed_on='2026-10-14',method='查看两版全页缩略总览；放大检查全部20幅讲义编号图，另检查训练版图题分页；最后三处标注调整后重查对应图。',artifacts={k:{'pdf_sha256':v['pdf_sha256'],'pages_reviewed':list(range(1,v['pages']+1)),'figures_reviewed':v['figure_count']} for k,v in pdfs.items()},resolved_findings=['微法与千欧单位字体缺字已修正','低通及互感模拟图中元件与端口文字分离','耦合线圈电流箭头与电感标注分离','图与图注作为整体分页','无限LC题移至新页使题图相邻','开缝圆柱电刷绝缘及回流关系明确，角速度与电位标注分离','变压器N1移开铁芯'],render_evidence={str(p.relative_to(B)):sha256(p) for p in (H/'render').glob('*overview*.jpg')},figure_evidence={str(p.relative_to(B)):sha256(p) for p in (H/'render').glob('final-figure-*.png')},unresolved_findings=[])
write_json(H/'visual_review.json',visual)
(H/'README.md').write_text('''# 第20章《交流电》续编与核验

2026-10-13开始，2026-10-14完成。含详解讲义28页，无解答训练7页；10例、24练、34份解答、20幅编号图。训练分为A层7题、B层13题、C层4题。两版由同一题干源文件生成。

## 内容处理

原《兴趣二阶春季》本章三个理论页及四个练习页逐页核对。原七道配套题的各小问均有落点，原六组图（十个子图）的拓扑、标注与物理含义逐项映射；详见 source_audit.json。原拟稳相量、元件与功率、谐振模块保留，增加傅里叶背景、带负载滤波、共轭匹配、耦合与暂态、整流及无限网络。中文OCR量仅作辅助，未用OCR计数代替原件审查。

修正原容抗公式的量纲错误，统一有效值相量与带符号无功功率，分别求相位谐振、阻抗峰及电容电压峰。完整求解串并联补偿的允许区间，并说明串联补偿改变负载工作状态。双T网络由三个节点方程求解；三倍压连接画出副边浮置方式、D2钳位节点及共地关系。旋转电刷题补充电源与绝缘边界，保留自感，再给出RC极限。

参考《物理学大题典》五项已核对模型与程书的串联谐振模型。互感与电容匹配重新联立优化，避免把相互依赖的参数分别取极值得到错误结果。与一轮第25章对照，例1改为多频RL功率比较；基础定义与A层题用于前置复习。

## 核验

- 80项独立复算通过，包括符号推导、节点方程、直接功率积分、方波RL时域与傅里叶互证、正损耗无限网络迭代、三倍压二极管导通状态与电荷守恒模拟，以及旋转电刷周期ODE与级数互证。
- 两版各完成两次编译，编译警告、缺字和溢出为零。PDF结构、字体嵌入与Unicode映射、书签、引用均通过。
- 两版35页的版面及20幅讲义编号图完成视觉复查；训练版含8幅题图。元件标注重叠、图注分离等问题已修正。
- 学生源稿和PDF未检出用户排除的用语，正文不夹带来源与编审说明。
- 第10—19章原有源文件和20份交付PDF均匹配其最终指纹。

## 文件与复现

交付文件位于工作区 output/pdf/二轮/审阅样章/，文件名包含第20章、交流电及版本类型。当前源与交付指纹见 ../chapter-20-sample.json。

在二轮工程目录运行：

```sh
python3 reviews/ch20-expanded-20261013/build_ch20.py
/opt/homebrew/bin/python3 reviews/ch20-expanded-20261013/check_physics.py
/opt/homebrew/bin/python3 reviews/ch20-expanded-20261013/check_content.py
python3 reviews/ch20-expanded-20261013/check_pdf.py
python3 reviews/ch20-expanded-20261013/figure_crops.py
```

physics_checks.json、content_checks.json、source_audit.json、pdf_checks.json 和 visual_review.json 分别保存复算、文本、来源、PDF与视觉证据，并绑定当前文件。物理检查针对本文明确的理想模型；倍压电路的无负载结果、调谐回路的极简损耗与旋转电刷的场近似均在正文交代了边界。

本章状态为 sample_reviewed。全书仍为 not_ready，第21—28章待编，不启动全书发布。
''')
artifacts={}
for kind,name in [('sample','高中物理竞赛二轮讲义_第20章_交流电_含详解.pdf'),('training-sample','高中物理竞赛二轮训练_第20章_交流电_无解答.pdf')]:
 tag='chapter-20-'+kind;src=B/'build'/tag/'main.pdf';dest=O/name
 assert not dest.exists(),f'Unexpected existing delivery {dest}'
 shutil.copy2(src,dest);assert sha256(dest)==pdfs[tag]['pdf_sha256']
 artifacts[tag]=dict(path=str(dest.relative_to(W)),sha256=sha256(dest),pages=pdfs[tag]['pages'],figures=pdfs[tag]['figure_count'],status='sample_reviewed')
evidence={str(p.relative_to(B)):sha256(p) for p in [H/'source_audit.json',H/'content_checks.json',H/'physics_checks.json',H/'pdf_checks.json',H/'visual_review.json',H/'previous_chapters_check.json',H/'README.md']}
write_json(B/'reviews/chapter-20-sample.json',dict(status='sample_reviewed',completed_on='2026-10-14',counts=dict(examples=10,practices=24,solutions=34,figures=20),independent_physics_checks=80,inputs=inputs,artifacts=artifacts,evidence_sha256=evidence,source_review_scope='reviews/ch20-expanded-20261013/source_audit.json',unresolved_findings=[],release_status='not_ready'))
status=json.loads((B/'chapter_status.json').read_text());before=json.loads((H/'previous/chapter_status.json').read_text())
assert status['chapters']==before['chapters']
status['chapters']['20']=dict(status='sample_reviewed',examples=10,practices=24,solutions=34,figures=20,pages=28,training_pages=7,verified_on='2026-10-14',notes='原七配套题及六组原图完成映射，补傅里叶、滤波、匹配、耦合与暂态。80项复算及两版35页图文审阅通过；证据见reviews/ch20-expanded-20261013。',language_style='规范、直接的物理术语，避免拟人化和不必要的比喻。')
assert status['release_status']=='not_ready';write_json(B/'chapter_status.json',status)
for p,name in [(W/'README.md','workspace-README.md'),(O/'README.md','output-README.md')]:shutil.copy2(p,H/'previous'/name)
p=B/'README.md';s=p.read_text();s=s.replace('| 第19章 麦克斯韦方程与电磁波 | 28 | 6 | 审阅样章 |','| 第19章 麦克斯韦方程与电磁波 | 28 | 6 | 审阅样章 |\n| 第20章 交流电 | 28 | 7 | 审阅样章 |')
s=s.replace('第1—19章现已完成审阅样章，第20—28章尚未编写。','第1—20章现已完成审阅样章，第21—28章尚未编写。')
s+='\n## 第20章续编完成（2026-10-14）\n\n28页讲义、7页训练版，含10例24练、34份解答和20幅编号图。原七题各小问及六组原图完成核对与映射，80项独立复算、双遍编译及35页图文检查通过。见[核验记录](reviews/ch20-expanded-20261013/README.md)与[交付清单](../../output/pdf/二轮/审阅样章/第20章交付清单.md)。下一章为第21章《光波与光线》。\n';p.write_text(s)
p=W/'README.md';s=p.read_text().replace('当前第1—19章已有审阅稿','当前第1—20章已有审阅稿');s+='\n## 二轮第20章续编（2026-10-14）\n\n《交流电》已完成28页讲义和7页无解答训练，10例24练、34份详解、20幅编号图。80项独立复算与图文审阅通过。见[交付清单](output/pdf/二轮/审阅样章/第20章交付清单.md)及[核验记录](sample/xes-second-round/reviews/ch20-expanded-20261013/README.md)。当前第1—20章已有审阅样章，全书未正式发布。\n';p.write_text(s)
lecture=O/'高中物理竞赛二轮讲义_第20章_交流电_含详解.pdf';training=O/'高中物理竞赛二轮训练_第20章_交流电_无解答.pdf'
(O/'第20章交付清单.md').write_text(f'''# 第20章《交流电》\n\n完成日期：2026-10-14。\n\n- [含详解讲义 · 28页]({lecture})\n- [无解答训练册 · 7页]({training})\n\n10道例题、24道分层训练、34份详解、20幅编号图。原七道配套题各小问均已覆盖，80项独立复算及两版图文检查通过。\n\n[内容与检查记录]({H/'README.md'}) · [源文件及PDF校验记录]({B/'reviews/chapter-20-sample.json'})\n\n当前为审阅样章；全书尚未发布。\n''')
p=O/'README.md';s=p.read_text().replace('第1—19章已有审阅样章','第1—20章已有审阅样章').replace('第20—28章尚待编写','第21—28章尚待编写');s=s.replace('# 二轮审阅样章\n','# 二轮审阅样章\n\n最新续编：[第20章《交流电》，28页讲义与7页训练册]('+str(O/'第20章交付清单.md')+')。\n')
needle='\n## 较早的第1—6章记录';row=f'\n| 第20章 交流电 | [28页]({lecture}) | [7页]({training}) | 10 / 24 / 34 | 20 |\n'
s=s.replace(needle,row+needle);p.write_text(s)
assert fingerprints([item])==inputs
assert all(v==status['chapters'][k] for k,v in before['chapters'].items() if k!='20')
print('DELIVERED',str(lecture),str(training),sep='\n')
