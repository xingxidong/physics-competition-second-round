from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files={p.name:p.read_text() for p in (B/'chapters').glob('ch23*.tex')}
text='\n'.join(files.values());assert len(files)==9
assert not re.search(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO|\x00',text)
coverage=[]
for kind,qf,sf,env,n in [('e','ch23-examples.tex','ch23-examples.tex','examplebox',8),('p','ch23-practice.tex','ch23-solutions.tex','practicebox',18)]:
    questions=re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',files[qf],re.S)
    solutions=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',files[sf],re.S)
    assert len(questions)==len(solutions)==n
    for i,(q,s) in enumerate(zip(questions,solutions),1):
        qid=f'{kind}{i:02d}q';sid=f'{kind}{i:02d}s'
        assert '\\OIfig{'+qid+'}' in q
        assert '\\OIfig{'+sid+'}' in s and '\\ref{r2ch23:fig:'+sid+'}' in s
        coverage.append(dict(item=f'{kind}{i:02d}',question_figure=qid,solution_figure=sid,solution_reference=True))
figs=re.findall(r'\\OIfig\{([^}]+)\}',text)
assert len(figs)==len(set(figs))==69
labels=[x for x in re.findall(r'\\label\{([^}]+)\}',text) if '#' not in x]+['r2ch23:fig:'+x for x in figs]
refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',text)
assert len(labels)==len(set(labels)) and set(refs)<=set(labels),set(refs)-set(labels)
levels={c:len(re.findall(r'\\begin\{practicebox\}\{'+c+'｜',files['ch23-practice.tex'])) for c in 'ABC'}
assert levels==dict(A=5,B=10,C=3)
original={str(i):len(re.findall('[\u4e00-\u9fff]',(H/'source'/f'winter-{i:03d}.txt').read_text())) for i in range(100,109)}
current={name:len(re.findall('[\u4e00-\u9fff]',files[name])) for name in ['ch23-color.tex','ch23-photometry.tex','ch23-apertures.tex','ch23-instruments.tex']}
assert sum(current.values())>=sum(original.values())
source=W/'参考资料/学而思资料/二轮/兴趣二阶寒假班.pdf';expected='7576f82186b6c6ffeca89e9ae99c969349b5c4642535f4c6ed2c9d6b49a5cc14';assert sha(source)==expected
texhash={n:sha(B/'chapters'/n) for n in files}
assets={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch23').iterdir()) if p.is_file()}
data=__import__('numpy').genfromtxt(B/'assets/ch23/CIE_sle_photopic.csv',delimiter=',')
table=(B/'assets/ch23/v-table.tex').read_text();numbers=[]
for line in table.splitlines():
    if re.match(r'^\d+ &',line):
        cells=line.split('&')
        for j in [0,2,4]:
            w=int(cells[j].strip());v=float(cells[j+1].replace('\\','').strip());numbers.append(w)
            assert abs(v-data[w-360,1])<5e-7
assert numbers==list(range(380,781,5))
out=dict(status='passed',examples=8,practices=18,solutions=26,figures=69,practice_levels=levels,coverage=coverage,
    source_tex_sha256=texhash,assets_sha256=assets,forbidden_terms=0,theory_chinese_characters=current,
    original_theory_ocr_chinese_characters=original,V_table_entries=len(numbers),
    quantity_limit='字符数仅为辅助下限，不能代替原理论、原题及图形的逐项核对。')
(H/'content_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
mapping=[(1,135,'练23.6','保留亮度证明及孔径/距离讨论，补同介质无损和远物近似，给有限共轭反例'),
 (2,135,'练23.16','保留Cassini曲线、反七次方力证明、点源恒照度证明；限定奇点之外、过光源截面及无遮挡点'),
 (3,135,'练23.7','保留混合紫与单色紫比较，分开光谱与色度解释'),
 (4,136,'练23.8','保留a远物倍率、b正负组长焦机制与作图、c76/-25/60mm数值'),
 (5,136,'练23.9','保留三镜焦距、孔径、10cm/2cm位置及场镜作用/出瞳；加完整照明视场比较'),
 (6,137,'练23.10','保留2/20/153/250mm及近点倍率、焦深讨论；补精确共轭、焦深判据缺失及调节定义'),
 (7,137,'练23.17','保留a物镜最小直径、b两焦距、c完整米尺视场所需目镜；补波长依赖、有限物距和无渐晕定义')]
theory={
 '100':['辐射度量/光度量、探测器差别、锥体与视杆、适应状态','ch23-color.tex'],
 '101':['浦金野现象、标准观察者、三刺激、色匹配与光谱积分','ch23-color.tex'],
 '102':['色度归一化、xy图、亮度与色度的区分','ch23-color.tex'],
 '103':['可实现色域、紫色边界、白点、混色、Planck轨迹、RGB矩阵与色域差异','ch23-color.tex'],
 '104':['SI坎德拉、V函数、精确683与约683.002的区别、谱加权','ch23-photometry.tex'],
 '105':['光度/辐射量单位对应及全部原5nm表点','ch23-photometry.tex及assets/ch23/v-table.tex'],
 '106':['光通量、光效、电输入区别、黑体约95lm/W、强度、照度、亮度、朗伯面、光扩展量','ch23-photometry.tex'],
 '107':['光学不变量、亮度守恒条件、孔径/视场光阑、光瞳、人眼、放大镜、显微镜','ch23-apertures.tex/ch23-instruments.tex'],
 '108':['开普勒/伽利略及三种反射望远镜、角倍率','ch23-instruments.tex']}
fm=[('8.1',100,'t01',1,'改用明确标注的CIE锥体/暗视觉标准响应，避免把受体分子吸收谱与标准视见函数混为一谈'),
 ('8.2',101,'t02',3,'照片改为保留红花/绿叶/背景及三种适应状态的TikZ机制图，不作个人视觉精确模拟'),
 ('8.3',101,'t03',1,'按CIE原数据重绘三条共同尺度色匹配函数'),
 ('8.4',102,'t04',1,'保留坐标、光谱/紫边界、白点、黑体轨迹及波长/温度标签；底色仅示意'),
 ('8.5',103,'t05',1,'保留CIE1931 RGB三角形、等能白点、光谱边界与波长'),
 ('8.6',104,'t06',1,'按标准数据重绘V并增加暗视觉比较'),
 ('题2',135,'p16q/p16s',1,'重绘Cassini曲线族并补局部径向/法线'),
 ('题5',136,'p09q/p09s',1,'保留三镜位置孔径，增加实际光路与出瞳')]
audit=dict(status='reviewed',review_date='2026-10-23',primary=dict(path=str(source.relative_to(W)),sha256=expected,
    theory_pages=list(range(100,109)),practice_pages=list(range(135,138)),boundary_pages=[99,109,134,138,139],
    scope='9理论页与3习题页逐页查看；其余预览仅用于边界识别。'),original_questions=7,
    original_subparts_preserved=mapping,theory_page_mapping=theory,original_figure_groups=8,original_subpanels=10,figure_mapping=fm,
    original_tables=2,V_table_original_wavelengths=list(range(380,731,5)),V_table_current_entries=81,
    theory_quantity=dict(original_ocr=original,current=current,limitation='仅作辅助下限。'),
    source_tex_sha256=texhash,assets_sha256=assets,
    corrections=['原孔径光阑与视场光阑作用写反，现正确区分通光角和视场。',
    '亮度守恒补n²与透过率，照度的物距无关性限定于远物等条件。',
    '三刺激值不直接等于三锥体信号，统一参考白点与线性混色权重，去掉未定义面积空间的色域百分比。',
    '受体吸收与标准响应分开，去掉个体生理差异的过度概括；保留对应视觉机制。',
    '显微镜近点倍率重算物镜共轭，焦深说明所缺参数并给有明确定义的调节区间。',
    '望远镜原题缺波长，先给关系再在明确550nm假设下计算；有限物距与目镜无渐晕均保留。',
    'Cassini恒照度限定过光源截面，不能外推到离开该截面的三维墙面。'],
    official_sources=dict(CIE='https://cie.co.at/data-tables',SI='https://www.bipm.org/en/si-base-units/candela',
      photometry='https://www.nist.gov/pml/sensor-science/optical-radiation/realization-candela',
      Rayleigh='https://sciencedemonstrations.fas.harvard.edu/presentations/telescope-resolution'),
    limits='仅将第23章列为审阅样章，不提升其他章与全书发布状态；允许纠正原件错误并明确机制/非比例图。')
(H/'source_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print('26 questions and 26 solutions have separate referenced TikZ figures; 7 original questions and subparts mapped.')
print('Theory CJK:',sum(current.values()),'vs original OCR',sum(original.values()),'; figures:',len(figs),'; V entries:',len(numbers))
