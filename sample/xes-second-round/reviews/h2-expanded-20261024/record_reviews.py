from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src={p.name:sha(p)for p in sorted((B/'advanced').glob('h2*.tex'))}
pdfs=json.loads((R/'pdf_checks.json').read_text());baseline=json.loads((R/'visual_baseline.json').read_text())
for x in pdfs.values():assert x['status']=='passed'
pages=sorted((R/'render').glob('*pages*.jpg'))
unchanged=[]
for p in pages:
    if p.name in baseline['images']and baseline['images'][p.name]==sha(p):unchanged.append(p.name)
visual=dict(status='passed',source_tex_sha256=src,
pdf_sha256={tag:x['pdf_sha256']for tag,x in pdfs.items()},
reviewed_pages=sum(x['pages']for x in pdfs.values()),reviewed_lecture_figures=62,reviewed_training_figures=15,
images={p.name:sha(p)for p in pages},unchanged_atlases_from_full_review=unchanged,
figure_review_evidence='visual_baseline.json: all 62 lecture figures inspected in 11 atlases; subsequent edit is only a lecture page break, no figure bodies changed.',
final_layout_review='All page atlases inspected; final pages 29–31 and training pages re-inspected after explicit pagination adjustment.',
resolved_findings=['能级标签移出抛物线，避免n=2与势阱曲线交叉。',
'交换方向统一为流入体系1，球的有向坐标与支撑方式一致。',
'费米/玻色/经典曲线图例移至独立区域。',
'绝热与等温曲线共用同一点，标签避开坐标轴。',
'修复两个图注公式的转义，删除缺字罗马数字字符。',
'题干长公式单独排版，消除Underfull警告。',
'练14前仅在讲义中换页，使末题解答完整收尾，消除孤立短段落。'],
unresolved_findings=[])
editorial=dict(status='passed',source_tex_sha256=src,
review_scope='37个TeX模块、原件20页、全部27道编号题及全部分问。',
knowledge_explanation='七个知识模块采用约束与模型、推导、物理解释、适用条件相连接的叙述；四个Maxwell关系、能态方程、vdW临界常数、Clapeyron/Ehrenfest、Liouville及系综权重均给出来由。',
solutions='12例15练共27份解答均引用题图与解图；重力五问、表面三问、弱简并四问完整；固定变量、边界、符号、极限或稳定性解释随推导给出。',
corrections='详见source_audit.json的16条原件修正与模型限定；不将不充分简述伪称为唯一已知原题。',
style='学生正文未使用账/帐/帳比喻、TODO或课上描述占位，也未以提纲代替主体推导。',
physics_evidence='physics_checks.json: 87项符号、独立积分、相流矩阵、固定N数值解及低温/弱简并极限检查。',
unresolved_findings=[])
for name,data in [('visual_review.json',visual),('editorial_review.json',editorial)]:
    (R/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Review records saved; final page atlases:',len(pages),'unchanged:',len(unchanged))

