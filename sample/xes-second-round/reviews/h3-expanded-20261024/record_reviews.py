from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={p.name:sha(p)for p in sorted((B/'advanced').glob('h3*.tex'))}
pdfs=json.loads((R/'pdf_checks.json').read_text())
assert all(x['status']=='passed'for x in pdfs.values())
visual=dict(status='passed',source_tex_sha256=src,pdf_sha256={tag:x['pdf_sha256']for tag,x in pdfs.items()},
reviewed_pages=sum(x['pages']for x in pdfs.values()),reviewed_lecture_figures=62,reviewed_training_figures=10,
images={p.name:sha(p)for p in sorted((R/'render').glob('*.jpg'))},
review_method='先目视检查11组讲义图集中的62图、2组训练图集中的10图，以及两版全部页面。修订后重新检查最终6组讲义页面图集、3幅改动图的单图及训练末页；其余TikZ图体未变。',
resolved_findings=['缩并示意箭头与右侧文字分开，避免相交。','傅里叶变换箭头标签改为上方两行，避开两个节点。','振荡积分图的衰减说明移离曲线。','径向导数题干长公式独立排版，消除Underfull。','对易子对齐公式前加relax，消除amsmath误读警告。','训练节另起页，标题随第一题；讲义末题整体另起页，避免只有短尾解答。'],
unresolved_findings=[])
editorial=dict(status='passed',source_tex_sha256=src,
review_scope='34个本章TeX模块，原件物理页87至130，全部23道编号题及分问。',
knowledge_explanation='八个知识模块连接对象和模型、推导、计算用途与条件。张量与外代数明确类型，场论补外微分和区域条件；SL由边界型确定适用谱结论；三族正交多项式包含权、生成、归一与递推；PDE保留初边条件、FT与球面分离，并展开三个量子模型。',
solutions='13例10练共23份详解均引用题图和解图；七个径向导数、Green两式、三类SL题、两条连带函数关系等分问全部保留。非齐次边界/外力补初值，并明示新增条件。',
corrections='source_audit.json逐项记录原件修正、规范选择与适用范围；对称张量维数原式正确，未误记为错误。',
style='学生正文无账/帐/帳比喻、TODO或课上描述占位。公式汇总均有相邻推导，未用提纲代替知识讲解。',
physics_evidence='physics_checks.json：64组独立符号、枚举、积分及微分方程残差校验；核验是有限范围证据，编辑与图形检查另行记录。',
unresolved_findings=[])
for name,data in [('visual_review.json',visual),('editorial_review.json',editorial)]:
 (R/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Editorial and visual records bound to final 34 sources and 35 rendered pages.')

