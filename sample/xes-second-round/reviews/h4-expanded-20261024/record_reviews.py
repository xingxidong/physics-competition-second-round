from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={p.name:sha(p)for p in sorted((B/'advanced').glob('h4*.tex'))}
pdfs=json.loads((R/'pdf_checks.json').read_text())
assert all(x['status']=='passed'for x in pdfs.values())
assert [pdfs['unit-h4-sample']['pages'],pdfs['unit-h4-training-sample']['pages']]==[33,5]
visual=dict(status='passed',source_tex_sha256=src,pdf_sha256={tag:x['pdf_sha256']for tag,x in pdfs.items()},
reviewed_pages=sum(x['pages']for x in pdfs.values()),reviewed_lecture_figures=74,reviewed_training_figures=12,
images={p.name:sha(p)for p in sorted((R/'render').glob('*.jpg'))},
review_method='先逐幅检查13组讲义图集的74图和2组训练图集的12图及两版全部页面。修订后重查6组讲义页面图集、训练页面图集及6幅改动图（17、20、34、35、42、43）的单图。最后复查讲义末页及训练末两页；其余TikZ图体未变。',
resolved_findings=['δ标题和图注改用数学命令，消除缺字。',
'椭球题图焦距与半轴一致，解图以精确共焦曲线绘制，扁椭球焦盘中心与半径对应。',
'球外Green图的O、a、反演像与法向标签分开；内外区域法向只用n并在正文定义。',
'超导圆孔的补偿场箭头收进孔内，长公式移至右侧。',
'三柱公共体加入可编辑的曲面边缘曲线；表面参数符合另两柱限制。',
'介电函数图坐标轴与LO/TO标签分开，零点增加引线。',
'波导截面说明分两行，TE11四象限正负对应CxCy。',
'双星题图画出不同半径的质心圆轨道，区分两天体而不共用一条轨道。',
'知识与训练连续排版，消除理论末页留白；末题边界条件说明移至推导旁，消除单句尾页。',
'无解答册最后两题同页，平衡末两页。'],
unresolved_findings=[])
editorial=dict(status='passed',source_tex_sha256=src,
review_scope='40个本章TeX模块；原件物理页131—160，其中29页内容、1页仅页眉页脚；全部27道编号题及分问。',
knowledge_explanation='十个知识模块由模型、场方程、边界与约束进入推导，再说明可计算量和适用范围。规范部分保留精确协变导数；静电部分推导多极、椭球、Green和电容矩阵；静磁部分区分电流与磁通约束；波动部分贯通界面、晶格和波导；辐射部分明确推迟条件与GR输入。',
solutions='15例12练共27份详解，逐题保留原件内容。椭球七问、黄昆六问、波导两模六场分量与四壁源、相交圆柱两种单柱及两/三柱体均展开。每题有题图、解答内过程图或解图及明确图号引用。',
corrections='source_audit.json记录规范差异、原式修正、模型补充及一次初稿Helmholtz辅助势符号修订，区分原件问题与本次初稿问题。',
style='学生正文无账/帐/帳比喻、TODO、课上描述或证明课上讲占位；未用条目汇总代替推导。',
physics_evidence='physics_checks.json共85组符号、数值积分、有限电荷极限、边界及守恒残差核对；包括孤立球完整力矩、焦盘离轴势、连续像源、Steinmetz表面积分磁矩、黄昆耦合和四壁表面连续性。此为有限范围验证，完整性与图形另行审查。',
unresolved_findings=[])
for name,data in [('visual_review.json',visual),('editorial_review.json',editorial)]:
 (R/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Editorial and visual records bound to final 40 sources and 38 rendered pages.')
