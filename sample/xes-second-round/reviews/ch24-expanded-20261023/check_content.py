from pathlib import Path
import json,re,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=sorted((B/'chapters').glob('ch24*.tex'));text='\n'.join(p.read_text() for p in files)
assert len(files)==10
counts=dict(examples=text.count(r'\begin{examplebox}'),practices=text.count(r'\begin{practicebox}'),
 solutions=text.count(r'\begin{solution}'),figures=len(re.findall(r'\\IPfig\{',text)))
assert counts==dict(examples=12,practices=30,solutions=42,figures=105),counts
ids=re.findall(r'\\IPfig\{([^{}]+)\}',text);assert len(ids)==len(set(ids))
expected={f't{i:02d}' for i in range(1,22)}
expected|={f'e{i:02d}{s}' for i in range(1,13) for s in ['q','s']}
expected|={f'p{i:02d}{s}' for i in range(1,31) for s in ['q','s']}
assert set(ids)==expected
refs=set(re.findall(r'\\ref\{r2ch24:fig:([^}]+)\}',text));assert refs<=set(ids)
for f,prefix,n,env in [('ch24-examples.tex','e',12,'examplebox'),('ch24-practice.tex','p',30,'practicebox')]:
    s=(B/'chapters'/f).read_text();blocks=re.findall(r'\\begin\{'+env+r'\}.*?\\end\{'+env+r'\}',s,re.S)
    assert len(blocks)==n
    for i,b in enumerate(blocks,1):assert r'\IPfig{'+f'{prefix}{i:02d}q'+'}' in b
for f,prefix,n in [('ch24-examples.tex','e',12),('ch24-solutions.tex','p',30)]:
    blocks=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',(B/'chapters'/f).read_text(),re.S)
    assert len(blocks)==n
    for i,b in enumerate(blocks,1):
        for x in [r'\ref{r2ch24:fig:'+f'{prefix}{i:02d}q'+'}',r'\IPfig{'+f'{prefix}{i:02d}s'+'}',r'\ref{r2ch24:fig:'+f'{prefix}{i:02d}s'+'}']:assert x in b,(i,x)
p=(B/'chapters/ch24-practice.tex').read_text()
assert [len(re.findall(r'\\begin\{practicebox\}\{'+level+'｜',p)) for level in ['A','B','C']]==[8,16,6]
assert not re.search('账|帐|帳|TODO|\\x00',text)
assert r'\includegraphics' not in text
theory=['waves','wavefront','amplitude','polarization','coherence']
cn=lambda s:len(re.findall(r'[\u4e00-\u9fff]',s))
theory_cn=sum(cn((B/'chapters'/f'ch24-{x}.tex').read_text()) for x in theory)
original_cn=sum(cn((H/'source'/f'spring-{x}.txt').read_text()) for x in range(121,130))
assert theory_cn>=original_cn*.95,(theory_cn,original_cn)
hashes={p.name:sha(p) for p in files}
mapping=[
 dict(source='第12讲第1题',pages=[207],target='p09',preserved=['半球、球心发光、930nm、3.4/1、裸反射率、膜折射率及膜厚'],clarification='薄膜近似，内部出射按传播顺序重编号'),
 dict(source='第12讲第2题',pages=[207],target='p10',preserved=['20初环、吞20环、末10环、初中心级次、末第5环、632.8nm、谱宽1e-3nm、1/8周期、精度与量程'],clarification='保留原数据，揭示整数环数歧义；另列初末边缘均亮的补充条件下唯一答案；精确余弦避免大角度误用傍轴'),
 dict(source='第12讲第3题',pages=[208],target='p27',preserved=['半球凸起、y偏振、几何反射、局部周期、方位旋转后可见度'],clarification='明确角度从水平径向起算、局部电场平方探测响应；不假设强度相等，给出一般式及等强特例'),
 dict(source='第12讲第4题',pages=[209],target='p16',preserved=['两个外凸正交圆柱面、R1/R2、垂直入射、反射、条纹形状与级次'],clarification='明确气隙为两曲率正项相加，所得为椭圆；补数值检验'),
 dict(source='第12讲第5题',pages=[209],target='p28',preserved=['2020双缝、D/L/L0/L1、同宽、改单缝I0、a中心强度、b最亮可见波长、c半高波段五位有效数字、d白光颜色间距级次'],clarification='明确离散等幅傍轴模型和可见区380—780nm，说明形式增益与基准通光损耗；有限谱宽限制高阶可见度'),
 dict(source='第12讲第6题',pages=[210],target='p29',preserved=['窄单缝、对称双凸镜R30cm/n1.5、双棱镜30角分/n1.005、500nm、一级30角分、首零点间宽度0.1mm、所需数目及布局、四位有效数字'],clarification='原布局未限定，补横向周期拼接、实物实像模型并给53个构造；不宣称任意布局全局最少，不凭空假设轴向倍增'),
 dict(source='第12讲第7题a,b',pages=[211,212],target='p30',preserved=['移动光栅、第m级频移、圆周N线、正负一级、静态相消、转角与拍信号数'],clarification='定义正级次与频移符号，完整强度周期计一次；区分单通道计数和方向识别'),
 dict(source='第13讲第2题',pages=[213],target='p24',preserved=['x最大1.5I0、y强度I0、四分之一波片快轴y、新最大方向30度、原相干度、新检偏分布'],clarification='明确+30度、e^-iωt、J与gamma共轭顺序，给复相干度而不只给模')
]
page_map={
121:'波动方程；平面、柱面、球面波；柱面远区形式纠正',
122:'时间约定、复振幅、亥姆霍兹方程、线性与局部平面波',
123:'源与观察平面、傍轴展开、球面曲率和局部方向',
124:'近似的相位误差、远场边界、相干和不相干叠加',
125:'杨氏、双面镜、双棱镜及公共照明区',
126:'劳埃德、比累对切透镜、散斑、迈克耳孙、等厚与等倾',
127:'等倾观察、多光束FP、等比级数、复相干度',
128:'相干矩阵、线/圆/椭圆、自然光、部分偏振、检偏投影；修正圆偏振重复矩阵及偏振/相干混同',
129:'波片相位、空间与时间相干、谱宽尺度；补宽度定义'
}
figures={
'9.1':['t01','3种波前'],
'9.2':['t02','源/观察两平面与球面展开'],
'9.3':['t04','t05','t06','t07','t08','杨氏及4种虚光源装置'],
'9.4':['t12','迈克耳孙分束与补偿板'],
'9.5':['t10','t11','t21','薄膜两路、点源和扩展源观察'],
'9.6':['t13','等倾光路与圆环'],
'9.7':['t14','FP准直腔会聚观察'],
'9.8':['t14','t15','多次透射与Airy曲线']}
source=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
audit=dict(status='reviewed',primary=dict(path=str(source.relative_to(W)),sha256=sha(source),pages=224,
 theory_pages=list(range(121,130)),practice_pages=list(range(207,213)),cross_chapter_polarization=dict(page=213,question=2),
 boundary_pages=dict(p120='前章末空白',p130='干涉章末空白',p131='衍射章起',p206='相对论习题末',p213='第13讲第2题偏振归本章，其余题留相应后章')),
 original_questions=8,original_subparts_preserved=mapping,theory_page_map=page_map,original_figure_mapping=figures,
 original_figure_groups=8,original_theory_subpanels=16,original_practice_diagrams=6,
 source_tex_sha256=hashes,assets_sha256={},
 numerical_reference_checks=[
 dict(url='https://ocw.mit.edu/courses/2-71-optics-spring-2014/9f1cabaaa8aca1b730d3c329ad63658d_MIT2_71S14_lec11_notes.pdf',purpose='复场叠加、迈克耳孙往返、多光束FP求和核对'),
 dict(url='https://ocw.mit.edu/courses/2-71-optics-spring-2014/c683c04243df558f6048cc11924ff44f_MIT2_71S14_lec22_notes.pdf',purpose='Jones投影、波片和相位延迟核对；不复制其图'),
 dict(url='https://www.maths.tcd.ie/~dbennett/kazan/fresnel.pdf',purpose='双棱镜两虚源、周期和实验光路核对')])
for i in list(range(121,130))+list(range(207,214)):
    assert (H/'source'/f'spring-{i}.png').exists() and (H/'source'/f'spring-{i}.txt').exists()
(H/'source_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
(H/'content_checks.json').write_text(json.dumps(dict(status='passed',**counts,levels=dict(A=8,B=16,C=6),
 theory_cjk=theory_cn,original_theory_ocr_cjk=original_cn,figure_ids=ids,source_tex_sha256=hashes,assets_sha256={},
 complete_question_solution_figure_pairs=42,original_questions=8,
 limitation='OCR字数只作辅助下界，内容保留以逐页人工映射及原题小问映射为准'),ensure_ascii=False,indent=2)+'\n')
print('12 examples + 30 practices; 42 independent question/solution TikZ pairs; 105 figures.')
print('8 original questions mapped with all subparts and explicit model clarifications.')
print('Theory CJK:',theory_cn,'vs original OCR',original_cn)
