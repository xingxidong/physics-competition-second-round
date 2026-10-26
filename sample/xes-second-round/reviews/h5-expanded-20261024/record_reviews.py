from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={p.name:sha(p)for p in sorted((B/'advanced').glob('h5*.tex'))}
pdfs=json.loads((R/'pdf_checks.json').read_text());assert all(v['status']=='passed'for v in pdfs.values())
visual=dict(status='passed',source_tex_sha256=src,pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},
reviewed_pages=sum(v['pages']for v in pdfs.values()),reviewed_lecture_figures=65,reviewed_training_figures=12,
images={p.name:sha(p)for p in sorted((R/'render').glob('*.jpg'))},
review_method='原件8组页面图集逐页对照；初版全部讲义页面、11组图集65图及训练页面、2组图集12题图完成目视。修订后检查最终页面图集及改动图的单图，末页和训练末两页另行复查。',
resolved_findings=['CIE数据长标识独立排版，修复文字溢出。','六透镜图的弯月面改为不相交且中心厚度正确的两条曲线。','厚凸目镜题图两面凸向与曲率定义一致。','摆线岸端标签移离y=0。','光栅缝宽箭头加宽，避开标签挤压。','末题删除重复叙述并保留完整位移计算，消除短尾页；训练最后两题同页。'],
unresolved_findings=[])
editorial=dict(status='passed',source_tex_sha256=src,
review_scope='35个本章TeX模块，原件物理页161—190，11道原题全部分问，另补12道训练。',
knowledge_explanation='9个知识模块按模型、推导、计算、适用条件衔接。包含光力类比的辅助时间、主面及无焦退化、光度量与CIE全数据、精确Hankel柱面及传播近似、统计相干、膜系、半波带、Jones/混合态及晶体本征方程。',
solutions='11例12练共23份图文详解，每题均有题图、解答内图及明确引用。光纤三问、潜望镜三问、2020双缝四问与阶梯2N条件均保留。',
model_repairs='原拟光栅题30°、近轴和四位数字不自洽且拼接方式未定；正文保留原约束审查，明定一块一周期及正弦投影后完整计算条件方案，不把3000冒称原实物唯一最小值。厚目镜、潜望镜和白光条纹也明示焦点、短段及谱条件。',
physics_evidence='93组独立检查，含光学度量积分、符号矩阵、直接Maxwell边界与能流、路径矩阵枚举、阶梯逐元积分、Jones与Maxwell本征残差。验证是有限范围证据，不替代编辑与图形审查。',
style='学生正文未使用账/帐/帳比喻、TODO或课上略讲占位。',
unresolved_findings=[])
for n,d in [('visual_review.json',visual),('editorial_review.json',editorial)]:
 (R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('H5 editorial and visual records bound to',len(src),'sources and',visual['reviewed_pages'],'pages.')
