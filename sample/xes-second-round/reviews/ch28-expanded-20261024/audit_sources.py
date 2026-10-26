from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
primary=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
theory=[
 dict(topic='黑体总能流、Planck角频率谱、朗伯方向分布、Kirchhoff定律',source_page=143,target='ch28-radiation.tex',review='由模态占据、角度投影和谱积分展开，明确频率/波长雅可比及热平衡条件。'),
 dict(topic='光子能动量、玻色占据及光电效应',source_page=143,target='ch28-radiation.tex',review='区分截止能量与饱和电流；光电效应中的最大动能不当作所有电子动能。'),
 dict(topic='精细结构常数、库仑力学与作用量条件',source_page=143,target='ch28-atom.tex',review='采用约化质量，推导半径、速度和能谱。'),
 dict(topic='定态跃迁、能级与三种特征长度',source_page=144,target='ch28-atom.tex',review='保留关系并纠正能级符号与长度比；解释玻尔模型的限度。'),
 dict(topic='物质波、波函数概率解释和不确定关系',source_page=144,target='ch28-waves.tex',review='采用自洽相位符号，补归一化、标准差、连续性方程和边界条件。')]
topics=['短寿命顶夸克库仑模型两小问','一维有限费米气体四小问','无限深势阱波函数与能级','轻靶核反冲微分截面与动能','中子重力干涉仪两出口','磁场作用量、能级和角动量','光学力学作用量类比四小问']
pages=[[217],[217,218],[218],[219],[219,220],[220],[221]]
mapping=[dict(original_problem=i+1,physical_pages=pages[i],target_practice=i+14,topic=topics[i],status='reviewed')for i in range(7)]
figures=[
 dict(source_page=219,object='实验室与质心系散射示意',target=['p17q','p17s'],retained='保留共同入射轴、弹丸/靶核出射方向、theta_L/phi_L/theta_C/phi_C四角。补速度矢量和，原phi_L=30度未改为弹丸散射角。'),
 dict(source_page=220,object='倾转菱形中子干涉仪',target=['p18q','p18s'],retained='保留菱形边长、两臂夹角、三晶片作用点、两个出口、底边旋转角和高度投影。明确50:50晶片振幅及离开回路的分束。')]
source_pages=[143,144,*range(217,222)]
record=dict(status='reviewed',primary=dict(path=str(primary.relative_to(W)),sha256=sha(primary)),
 original_theory=dict(physical_pages=[143,144],printed_pages=[139,140],mapping=theory),
 original_questions=7,question_mapping=mapping,original_figure_objects=2,figure_mapping=figures,
 viewed_source_pages=source_pages,viewed_source_image_sha256={str((R/'source'/f'spring-{n:03d}.png').relative_to(R)):sha(R/'source'/f'spring-{n:03d}.png')for n in source_pages},
 corrections=['原角频率辐射谱分母的4pi^3改为4pi^2，由模态计数及Stefan常数积分交叉验证。','原能级公式右端的正号纠正为负号，能量零点明确。','原alpha=a0/re关系纠正为re/a0=alpha^2，普通与约化康普顿波长区分。','势阱原题的经典粒子措辞改为非相对论量子粒子，保留原势能区间。','磁场中机械动量与正则动量改用pi和P，按P=pi+qA保持一致。','不把费马驻相路径宣称为单光子的唯一真实轨迹，区分固定能量与固定时端点。','奇数费米子自旋简并不自动视为零熵混合，全部N精确求和。','顶夸克参数按题定值作模型估算，不作为当前质量、寿命或完整强相互作用谱的测量陈述。'],
 external_primary_sources=[
 dict(url='https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2016/a565b327f85c7721b18f1074dbd69ede_MIT8_04S16_LecNotes11.pdf',use='无限深势阱的归一化和能谱交叉核对'),
 dict(url='https://www.damtp.cam.ac.uk/user/tong/aqm/aqm.pdf',use='带电粒子哈密顿量、规范和朗道能级定义参考；本章另作作用量核验'),
 dict(url='https://physics.nist.gov/cuu/pdf/all.pdf',use='精细结构常数、玻尔半径、Rydberg常数定义交叉核对，计算题使用题给近似值'),
 dict(url='https://www.nist.gov/laboratories/tools-instruments/neutron-interferometry-and-optics-facilities',use='晶体中子干涉的分路与相位物理图景交叉核对，不引用设备现时参数')],
 first_round_deduplication=dict(path='sample/xes-original/restructured-complete/generated/chapters/ch32.tex',sha256=sha(W/'sample/xes-original/restructured-complete/generated/chapters/ch32.tex'),decision='一轮已有光电、玻尔谱与德布罗意基础。本章保留原二轮理论并深化边界、作用量、反冲、有限N和外场，不搬入一轮核衰变等额外章节。'),
 source_tex_sha256={p.name:sha(p)for p in sorted((B/'chapters').glob('ch28*.tex'))},
 retention_scope='原两页理论及七道综合题逐项映射，保留核心条件和全部小问；补充使答案唯一的模型，纠正原物理和符号错误。',unresolved_findings=[])
texts=''.join((B/'chapters'/f).read_text()for f in ['ch28-radiation.tex','ch28-atom.tex','ch28-waves.tex','ch28-semiclassical.tex'])
record['new_theory_cjk']=len(re.findall('[\u4e00-\u9fff]',texts))
record['source_theory_cjk_ocr']=sum(len(re.findall('[\u4e00-\u9fff]',(R/'source'/f'spring-{n:03d}.txt').read_text()))for n in [143,144])
(R/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Reviewed source mapping: 2 theory pages, 7 problems, 2 figure groups.')
