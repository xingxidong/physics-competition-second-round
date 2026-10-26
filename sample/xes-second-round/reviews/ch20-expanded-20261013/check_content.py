from pathlib import Path
import json,hashlib,re,sys
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
tex={p.name:p.read_text() for p in (B/'chapters').glob('ch20*.tex')};joined='\n'.join(tex.values())
labels=re.findall(r'\\label\{([^}]+)\}',joined);refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',joined)
assert len(labels)==len(set(labels));assert set(refs)<=set(labels)
assert len(re.findall(r'\\begin\{examplebox\}',joined))==10
assert len(re.findall(r'\\begin\{practicebox\}',joined))==24
assert len(re.findall(r'\\begin\{solution\}',joined))==34
assert not re.search(r'账|帐|帳|学而思|改编自|物理学大题典|TODO',joined)
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',joined)) for k in 'ABC'};assert levels=={'A':7,'B':13,'C':4}
solutions=set(re.findall(r'\\subsection\*\{练\\ref\{r2ch20:pr:(\d+)\}',tex['ch20-solutions.tex']));assert solutions=={f'{i:02d}' for i in range(1,25)}
write('content_checks.json',dict(status='passed',examples=10,practices=24,solutions=34,levels=levels,labels=len(labels),references_resolve=True,forbidden_language_hits=0,student_sources_do_not_name_sources=True,source_tex_sha256={k:sha(B/'chapters'/k) for k in tex}))
source=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
page_objects={
111:[['拟稳条件与导线、元件传播延迟','ch20-signals.tex'],['瞬时正弦量与KCL/KVL条件','ch20-signals.tex'],['有效值及平均发热','ch20-signals.tex'],['相量表示、阻抗极坐标和代数形式','ch20-signals.tex;ch20-networks.tex']],
112:[['复导纳、电导电纳','ch20-networks.tex'],['R/L/C的阻抗与相位','ch20-networks.tex'],['视在、有功、无功功率','ch20-power.tex'],['损耗角与余损耗角','ch20-networks.tex']],
113:[['串联RLC谐振、Q、元件电压与带宽','ch20-resonance.tex'],['有损并联的相位谐振及幅值条件','ch20-resonance.tex'],['图7.1串联和两损耗支路并联图','ChTwentyResonanceCircuits']],
188:[['题1a 单节LC电压转移','r2ch20:pr:08'],['题1b 无限LC输入阻抗及适用条件','r2ch20:pr:21'],['题1c 无损网络有功输入的能量解释','r2ch20:pr:21'],['题2 cos三次方输入与R串(R并L)','r2ch20:pr:17']],
189:[['题3a 二极管、电容整流滤波','r2ch20:pr:22'],['题3b 三组D/C及1:1隔离变压器共地三倍压','r2ch20:pr:22']],
190:[['题4 双T的电容比、陷波频率、Q','r2ch20:pr:20'],['题5a 调谐范围与整数匝数','r2ch20:pr:19'],['题5b 1151和1214 kHz串音','r2ch20:pr:19'],['题6a 有功无功视在量','r2ch20:pr:18'],['题6b 等效阻抗与功率因数','r2ch20:pr:18']],
191:[['题6c 串并联电容的完整允许区间','r2ch20:pr:18'],['题6d 串联补偿是否改变负载工作状态','r2ch20:pr:18'],['题7 开缝圆柱旋转电刷稳态波形','r2ch20:pr:24']]}
figures=[
{'source_page':113,'source':'图7.1 两子图','subpanels':2,'target':'ChTwentyResonanceCircuits','retained':'串联RLC电压源；并联电容/线圈各自串联损耗；源、元件标注','change':'并联相位零点与幅值峰不强行标为同一频率'},
{'source_page':188,'source':'题1两子图','subpanels':2,'target':'ChTwentyLCFilter;ChTwentyLadder','retained':'单节串L并C的输入输出；重复串L并C与无穷端','change':'分为练8和21；单节另加有负载计算'},
{'source_page':188,'source':'题2','subpanels':1,'target':'ChTwentyHarmonicCircuit','retained':'电源、串联R、并联R与L及电感输出','change':'增加输入输出标注'},
{'source_page':189,'source':'题3元件接口与连接框','subpanels':3,'target':'ChTwentyTriplerParts;ChTwentyTriplerSolution','retained':'三个四端D/C组；1:1变压器四端；输入输出及共地','change':'题图保留接口，解答另绘完整接线与浮置副边极性'},
{'source_page':190,'source':'题4双T','subpanels':1,'target':'ChTwentyTwinT','retained':'上支路R,R与中点C；下支路C,C与中点R/2；共同地和输入输出','change':'中点分别命名，明确源内阻为零、输出开路'},
{'source_page':191,'source':'题7开缝圆柱及电刷','subpanels':1,'target':'ChTwentySlit','retained':'轴线细线、高电压、转刷、缝、圆柱几何D/d与转速','change':'轴对称截面代替透视；a约D/2、h=(D-d)/2；电刷明确接低势端并与轴线绝缘，修正原文连线的短接歧义；增加Rg,Lg,Cg分析图'}]
modules=[]
for name,pages,targets in [('7.1 基础相量与元件',[111,112],['ch20-signals.tex','ch20-networks.tex','ch20-power.tex']),('7.2 谐振电路',[113],['ch20-resonance.tex'])]:
 old=sum(len(re.findall('[\u4e00-\u9fff]',(H/'source'/f'original-{p}.txt').read_text())) for p in pages);new=sum(len(re.findall('[\u4e00-\u9fff]',tex[t])) for t in targets)
 assert new>=old;modules.append(dict(module=name,source_pages=pages,target_files=targets,source_ocr_chinese_chars=old,target_chinese_chars=new,limitation='OCR字数仅作下限辅助；完整性由原页视觉审查、逐项映射和推导对照判断。'))
extras=[('物理学大题典/物理学大题典 2 电磁学与电动力学 第二版__14493113.pdf',[345,348,349,351,352],[['3.27 无限梯形LC','练21，加入因果取根、色散与回波条件'],['3.28 L串(R并C)','例3，区分支路电流与端口相位'],['3.29 互感与电容联合优化','例10，重新联立优化并校验M上界与C正性'],['3.31 RC模拟互感转移','练13，限定开路、频率和相位误差'],['3.32 三元件黑箱','练11，明确理想谐振奇点条件后求唯一拓扑']]),('程书/中学奥林匹克竞赛物理教程 电磁学篇 第二版 程稼夫.pdf',[541],[['练5-5 串联谐振','例5，扩展到精确半功率点及电容电压峰']])]
extra_records=[]
for path,pages,models in extras:
 p=W/'参考资料'/path;extra_records.append(dict(path=str(p.relative_to(W)),sha256=sha(p),selected_physical_pages=pages,models=models))
first=W/'sample/xes-original/restructured-complete/generated/chapters/ch25.tex'
write('source_audit.json',dict(status='reviewed',completed_on='2026-10-14',primary=dict(path=str(source.relative_to(W)),sha256=sha(source),pages=224,theory_physical_pages=[111,112,113],practice_physical_pages=[188,189,190,191],blank_excluded_pages=[114,192],scope='本章逐页核对7个教学页；预览目录中其他页仅用于定位章节及筛选参考，不能据此认定整本已审查。'),page_object_map=page_objects,original_questions=7,original_figure_groups=6,original_figure_subpanels=10,figure_mapping=figures,theory_modules=modules,additional_sources=extra_records,first_round_deduplication=dict(path=str(first.relative_to(W)),sha256=sha(first),findings='基础定义、相量和谐振参数作为必要回顾保留；例1改为多频RL功率并与同有效值正弦驱动作比较，避免重复一轮的同一电阻均方算例。例5新增电容峰，例6显式求实际线圈阻抗峰；重点新题为负载RC、黑箱识别、有限误差的转移等效、联合互感匹配、谐波失真、LC传播、双T及倍压。原配套7题全部保留求解任务，分层基础题承担前置检查。'),corrections=[
'原111页的UI发热式限定纯电阻同相；学生正文明确一般P=UI cosφ。',
'原112页容抗量纲错误：改为XC=-1/(ωC)，容抗大小1/(ωC)，ωC是电纳大小。',
'原无功功率写绝对值；正文采用带符号Qr，并明确S与复功率的区别。',
'有损并联相位零点与阻抗峰严格分算。',
'题5为由横截面积估算每匝周长补圆截面条件；保留原极简直流电阻模型并说明高Q不代表真实收音机。',
'题6补50 Hz和线性感性条件，求不少于0.95的完整电容区间；串联补偿改变原负载电压与功率。',
'题7明确电源回流及绝缘，保留环向自感和周期冲激条件；RC为条件近似，不能把实际电晕看成任意恒定电导。',
'大题典3.29的分项最小化不能当作联合极值；以实际两回路方程和功率不等式重新求解。',
'黑箱原来的有限大电流描述不足以构成精确理想奇点，现题干明确采用理想频率扫描模型。'],source_tex_sha256={k:sha(B/'chapters'/k) for k in tex}))
# Verify the existing ten-chapter delivery against its saved release fingerprints.
sys.path.insert(0,str(B/'tools'));from quality import fingerprints
items={i['number']:i for i in json.loads((B/'book.json').read_text())['chapters']};preserved=[]
for n in range(10,20):
 m=json.loads((B/f'reviews/chapter-{n:02d}-sample.json').read_text());assert fingerprints([items[n]])==m['inputs']
 for a in m['artifacts'].values():assert sha(W/a['path'])==a['sha256']
 preserved.append(n)
write('previous_chapters_check.json',dict(status='passed',chapters=preserved,checked='当前源文件与20份交付PDF均匹配第10—19章已保存的最终指纹。'))
print('content/source mapping and previous ten-chapter fingerprints passed',modules)
