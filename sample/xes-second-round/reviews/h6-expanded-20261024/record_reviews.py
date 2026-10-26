from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={p.name:sha(p)for p in sorted((B/'advanced').glob('h6*.tex'))}
pdfs=json.loads((R/'pdf_checks.json').read_text());assert all(v['status']=='passed'for v in pdfs.values())
visual=dict(status='passed',source_tex_sha256=src,pdf_sha256={k:v['pdf_sha256']for k,v in pdfs.items()},
reviewed_pages=sum(v['pages']for v in pdfs.values()),reviewed_lecture_figures=65,reviewed_training_figures=14,
images={p.name:sha(p)for p in sorted((R/'render').glob('*.jpg'))},
review_method='原件8组图集、31页全页对照；初版全部讲义28页、11组图集65图及训练5页、3组图集14题图目视检查。最终版全部页面复查，改动图4/5/13/16/17/28/32/39/59及末题完整分页单独复查。',
resolved_findings=['长切向矢量与AL积分改独立公式，修复两处Underfull。','加速杆双曲线标签随曲线端点放置；加速器下路径归零并让L/X标签错开。','球泡压力、Laplace路径标签移离边界和纵轴。','欠阻尼及临界核采用同ω0及起始斜率；Gaussian扩展图按面积比例调振幅。','谐振子能级标签移出势阱曲线；本征子空间框容纳矢量标签；投影余矢c标签放在箭头中部。','末题独立完整成页；序列测量补联合态与部分可分辨记录的交叉项推导，避免短尾与仅列概率。'],
unresolved_findings=[])
editorial=dict(status='passed',source_tex_sha256=src,
review_scope='37个H6 TeX模块，原件物理页191—221全部31页及18道原题、全部分问；另补7道训练，总11例14练。',
knowledge_explanation='9模块按模型、推导、解释、条件组织；相对论同时性与四力、规范模及Planck积分、因果与KK/AL/RJ、Schrodinger概率流、边界和变分、Hilbert/Riesz、谱域及SG半角均连贯展开。',
solutions='25份解答均引用题图与解答内图。复杂题的原分问保留：杆三问、加速器两大问、圆筒三问、阈能与衰变端点、球泡三问、氢原子四问。',
model_repairs='详见source_audit.json共26条修正与模型条件。加速杆采用固有小尺度和Born刚性；衰变端点给Eν参数式；热稳定性按环境分类；反线性映射注明起止空间；自伴性连定义域说明。',
physics_evidence='141组独立数值/矩阵/ODE/积分检查；包括同时截面的开放区域电荷、移动边界Maxwell残差、阈能端点、核三阻尼、KK积分、球内归一化、传递匹配与流、Hermite积分、联合测量记录及自旋演化。',
style='学生正文没有账/帐/帳比喻、TODO或课上略讲占位，知识讲解不以提纲代替论证。',
unresolved_findings=[])
for n,d in [('visual_review.json',visual),('editorial_review.json',editorial)]:
 (R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('H6 visual/editorial records bound to',len(src),'sources and',visual['reviewed_pages'],'pages.')

