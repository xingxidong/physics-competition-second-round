from pathlib import Path
import json,re,hashlib,shutil
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v):(H/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def chinese(t):return len(re.findall('[\u4e00-\u9fff]',t))
tex={p.name:p.read_text() for p in (B/'chapters').glob('ch21*.tex')};alltext='\n'.join(tex.values())
labels=re.findall(r'\\label\{([^}]+)\}',alltext)+re.findall(r'\\OCfigure\{([^}]+)\}',alltext)
refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',alltext)
assert len(labels)==len(set(labels));assert set(refs)<=set(labels)
examples=re.findall(r'\\begin\{examplebox\}(.*?)\\end\{examplebox\}',tex['ch21-examples.tex'],re.S)
practices=re.findall(r'\\begin\{practicebox\}(.*?)\\end\{practicebox\}',tex['ch21-practice.tex'],re.S)
esols=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',tex['ch21-examples.tex'],re.S)
psols=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',tex['ch21-solutions.tex'],re.S)
assert len(examples)==len(esols)==10;assert len(practices)==len(psols)==24
coverage=[]
for kind,qs,sols in [('e',examples,esols),('p',practices,psols)]:
    for i,(q,sol) in enumerate(zip(qs,sols),1):
        qlabel=f'r2ch21:fig:{kind}{i:02d}q';slabel=f'r2ch21:fig:{kind}{i:02d}s'
        assert '\\OCfigure{'+qlabel+'}' in q,(kind,i,'question diagram')
        assert '\\OCfigure{'+slabel+'}' in sol,(kind,i,'solution diagram')
        assert '\\ref{'+slabel+'}' in sol,(kind,i,'solution figure reference')
        coverage.append(dict(item=f'{kind}{i:02d}',question_figure=qlabel,solution_figure=slabel,explicit_solution_reference=True))
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',alltext)) for k in 'ABC'}
assert levels==dict(A=7,B=13,C=4)
assert not re.search(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO',alltext)
write('content_checks.json',dict(status='passed',examples=10,practices=24,solutions=34,levels=levels,
    figures=len(re.findall(r'\\OCfigure\{',alltext)),question_and_solution_diagrams=coverage,
    all_references_resolve=True,forbidden_terms=0,source_tex_sha256={p:sha(B/'chapters'/p) for p in tex}))

src={i:(H/'source'/f'winter-{i:03d}.txt').read_text() for i in range(78,88)}
cut84=re.search(r'6\.2[^\n]*光线方程',src[84]).start()
cut86=list(re.finditer(r'6\.3',src[86]))[-1].start()
old1=''.join(src[i] for i in range(78,84))+src[84][:cut84]
old2=src[84][cut84:]+src[85]+src[86][:cut86]
old3=src[86][cut86:]+src[87]
sections=dict(re.findall(r'\\subsection\{([^}]+)\}(.*?)(?=\\(?:subsection|section)\{|\Z)',tex['ch21-rays.tex'],re.S))
supp=dict(re.findall(r'\\subsection\{([^}]+)\}(.*?)(?=\\(?:subsection|section)\{|\Z)',tex['ch21-interpretation.tex'],re.S))
new1=tex['ch21-waves.tex']+tex['ch21-interface.tex']+supp['省略时间因子后保留了什么']+supp['基矢与界面守恒的交叉检查']
new2=''.join(sections[n] for n in ['切向与法向分量','一维分层介质的守恒量','辅助参数不是真实时间','中心对称介质中的角动量型不变量'])+supp['局部折射与连续光路的衔接']
new3=sections['光程取平稳值']+sections['平稳条件还须配合边界与二阶检验']
modules=[]
for name,old,new in [('6.1 光波、界面和全反射',old1,new1),('6.2 光线方程和光力类比',old2,new2),('6.3 费马原理',old3,new3)]:
    oc,nc=chinese(old),chinese(new);assert nc>=oc,(name,oc,nc)
    modules.append(dict(name=name,original_ocr_chinese=oc,current_theory_chinese=nc,pass_not_compressed=True,
        limitation='字数仅为辅助下限；公式、图形、限定条件与纠错依照原页逐项核对。'))

page_map={
78:['电磁波谱、经典与量子描述范围、平面横波；ch21-waves'],
79:['复振幅、单色、偏振、局部波矢、频率/波长、球面/柱面幅度；ch21-waves'],
80:['三类波面、相干性、光线/光强、界面s/p基矢；ch21-waves及interface'],
81:['时间和切向相位匹配、Snell、非磁介质边界、Fresnel、R/T；ch21-interface'],
82:['四组曲线、半波损失、布儒斯特角；ch21-interface'],
83:['布儒斯特窗、倏逝根、相位、深度、p椭圆与受抑全反射；ch21-interface'],
84:['GH/IF光束修正、光线方程及切/法向分量；ch21-interface及rays'],
85:['层状不变量、轨迹方程、辅助力学与零能量；ch21-rays'],
86:['中心场、Kepler、J、定端点变分与光程；ch21-rays及interpretation'],
87:['鞍型平稳、程函、波矢、光线方程与光程；ch21-rays，例8'],
124:['原题1→例10；原题2→练8；原题3→练22'],
125:['原题4→练13；原题5→练10'],
126:['原题6→练14（全部亮暗、方向与消反光任务）'],
127:['原题7→练15；原题8两问→练23'],
128:['原题9→练24（分布、间距、衬比）']}
fm=[
['6.1',78,2,'OCSpectrum','保留频率/波长反向标度、电磁谱、可见区放大；色带为定性TikZ重绘'],
['6.2',78,1,'OCEMWave','横向电场、磁场及波矢的投影关系'],
['6.3',80,3,'OCWavefronts','平面、柱面、球面三个子图与光线方向及面积扩张'],
['6.4',80,1,'OCInterface','入反透三方向、法线及s/p基矢；统一坐标约定'],
['6.5',82,4,'OCFresnelCurves','正反两种入射的R/T与r/t四面板，Brewster和临界分支'],
['6.6',82,1,'OCInterface/Brewster','反射与透射垂直、自然入射和偏振选择'],
['6.7',83,1,'OCEvanescent','全反射与切向实波数、法向虚波数及衰减'],
['6.8',84,1,'OCGH','几何反射与包络中心、界面位移及投影方向'],
['6.9',84,1,'OCCurvature','光线、P、切线、主法线、折射率梯度及分量'],
['6.10',86,1,'OCVariation','两个固定端点、原路径与扰动路径、内部位移'],
['6.11',87,1,'OCSaddle','鞍面与两个方向的相反二阶变化'],
['题2',124,1,'OCReciprocal','x/y轴、原点、平板厚度、A及出射角'],
['题6照片组',126,2,'OCWindow','将照片重绘为同一窗面的两状态技术图；保留亮暗与检偏方向，背景景物不作为定量数据'],
['题8',127,1,'OCWaveguide','三层、厚度、内外支路与角；解图另加横向往返相位'],
['题9',128,1,'OCTwoBeams','两方向、屏、三坐标轴、相反圆偏振及共同坐标比较']]
primary=W/'参考资料/学而思资料/二轮/兴趣二阶寒假班.pdf'
atlas=W/'参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf'
cui=W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf'
first=W/'sample/xes-original/restructured-complete/generated/chapters/ch27.tex'
write('source_audit.json',dict(status='reviewed',review_date='2026-10-21',primary=dict(path=str(primary.relative_to(W)),
    sha256=sha(primary),theory_pages=list(range(78,88)),practice_pages=list(range(124,129)),
    physical_to_printed='理论物理页78—87对应印刷77—86；配套习题在同一PDF后部。',
    scope='15个教学页逐页核对；页77、88、123、129只用于章节边界。其余接触表预览不代表审查整本。'),
    original_questions=9,page_object_mapping=page_map,original_figure_groups=15,original_subpanels=sum(f[2] for f in fm),
    figure_mapping=[dict(source=f[0],physical_page=f[1],subpanels=f[2],target=f[3],review=f[4]) for f in fm],
    theory_modules=modules,additional_sources=[
      dict(path=str(atlas.relative_to(W)),sha256=sha(atlas),selected_pages=[10,11,32],models=['1.2棱镜最小偏向：例4增加存在性、凸性与误差传播','1.31等温大气圆光路：练13保留n并独立推导']),
      dict(path=str(cui.relative_to(W)),sha256=sha(cui),selected_pages=[129],author='崔宏滨',use='费马平稳条件、路径积分、适用尺度；不将文件目录名称误作书籍作者'),
    ],web_primary=[dict(url='https://arxiv.org/abs/1107.1768',scope='已读作者摘要，核对鱼眼与球面立体投影关系；本章只证明几何光路，不引申为无限分辨波动成像。')],
    first_round_comparison=dict(path=str(first.relative_to(W)),sha256=sha(first),
      retained_basics='波长、Snell和Fresnel定义为必要先修回顾；原九题保留，未用去重名义删题。',
      new_training='例4误差传播；例6精确振幅相关焦点；费马二阶变化；相位导数光束位移；联合端点和存在性；偏振共轭条件及欠定分量比；非对称波导截止；中心场与等光程。'),
    corrections=[
      '源84页GH公式含额外n因子；以D=-partial(phi)/partial(k_parallel)重导，并用复边界条件系数数值差分核验。',
      '源87页把可变方向导数与梯度直接交换、进而将任意路径都写为等光程的论证不成立；改用变分及无旋梯度恒等式。',
      '圆/柱面幅度模型加远场条件；能流区分归一化标量幅度和峰值电场。',
      '原题6的30°C改正为角度30°；补黑背景、只测前表面、忽略返回光条件。',
      '原题7文字未定义形状/旋向基矢，且未给足以唯一确定s/p比值的数据；明确Jones共轭任务并证明幅值比自由。',
      '原题8区分射线全反射、模式相位、偏振、真空/芯内波长；截止上界不当作仍严格束缚的等号状态。',
      '原题9仅同频不足以有稳定条纹；补互相干及探测量定义，按共同空间坐标作矢量干涉。',
      '鱼眼的径向直线为圆族退化情况，限定从边界向内首过，不声称任意有限球内点都有内部共轭。',
    ],source_tex_sha256={p:sha(B/'chapters'/p) for p in tex}))
prev=H/'previous';prev.mkdir(exist_ok=True)
for file,name in [(B/'chapter_status.json','chapter_status.json'),(B/'README.md','book-README.md')]:
    if not (prev/name).exists():shutil.copy2(file,prev/name)
print('content/diagram coverage passed:',len(coverage),'questions,',len(coverage),'solution references; theory modules',[(x['original_ocr_chinese'],x['current_theory_chinese']) for x in modules])
