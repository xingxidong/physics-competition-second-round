from pathlib import Path
import json,re,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={p.name:p.read_text() for p in (B/'chapters').glob('ch22*.tex')}
text='\n'.join(files.values())
assert not re.search(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO',text)
coverage=[]
for kind,qfile,sfile,env,count in [('e','ch22-examples.tex','ch22-examples.tex','examplebox',10),('p','ch22-practice.tex','ch22-solutions.tex','practicebox',24)]:
    qs=re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',files[qfile],re.S)
    ss=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',files[sfile],re.S)
    assert len(qs)==len(ss)==count
    for i,(q,s) in enumerate(zip(qs,ss),1):
        qid=f'r2ch22:fig:{kind}{i:02d}q';sid=f'r2ch22:fig:{kind}{i:02d}s'
        assert r'\IMfig{'+qid+'}' in q
        assert r'\IMfig{'+sid+'}' in s and r'\ref{'+sid+'}' in s
        coverage.append(dict(item=f'{kind}{i:02d}',question_figure=qid,solution_figure=sid,solution_reference=True))
labels=re.findall(r'\\label\{([^}]+)\}',text)+re.findall(r'\\IMfig\{([^}]+)\}',text)
refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',text)
assert len(labels)==len(set(labels))
assert set(refs)<=set(labels),(set(refs)-set(labels))
assert len(re.findall(r'\\IMfig\{',text))==82
levels={x:len(re.findall(r'\\begin\{practicebox\}\{'+x+'｜',files['ch22-practice.tex'])) for x in 'ABC'}
assert levels==dict(A=7,B=13,C=4)
source=W/'参考资料/学而思资料/二轮/兴趣二阶寒假班.pdf'
expected='7576f82186b6c6ffeca89e9ae99c969349b5c4642535f4c6ed2c9d6b49a5cc14';assert sha(source)==expected
original_counts={str(i):len(re.findall('[\u4e00-\u9fff]',(H/'source'/f'winter-{i:03d}.txt').read_text())) for i in range(88,100)}
current_counts={name:len(re.findall('[\u4e00-\u9fff]',files[name])) for name in ['ch22-foundations.tex','ch22-systems.tex','ch22-matrix.tex']}
assert sum(current_counts.values())>=sum(original_counts.values())
current={name:sha(B/'chapters'/name) for name in files}
out=dict(status='passed',examples=10,practices=24,solutions=34,figures=82,practice_levels=levels,
    coverage=coverage,source_tex_sha256=current,forbidden_terms=0,
    theory_chinese_characters=current_counts,original_theory_ocr_chinese_characters=original_counts,
    quantity_limit='字数只作辅助下限，公式、条件和图形依据逐页对象映射核对。')
(H/'content_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
mapping=[
(1,129,'练22.24','保留运动介质推导；更正角比倒置并明确相位角与能流角'),
(2,'129—130','练22.22','保留a最近点及共轭判定、b受力和力矩及自旋可忽略条件；限定近轴可确定阶次'),
(3,130,'练22.21','保留卵形面方程、二次曲面及齐明点；补有向光程和真实透射根检查'),
(4,130,'练22.8','保留R、棒长、棒到平面距离、两像相接及折射率反求'),
(5,131,'练22.9','保留n、a、物高、6cm物距、两焦距及10cm/5cm镜距、像虚实正倒'),
(6,131,'练22.10','保留a两个正立等大位置、b位移反求焦距；补两根不同和正位置条件，两可行焦距均列出'),
(7,132,'练22.11','保留厚度、两端波长与平均色散率；区分有效焦距和固定后顶点焦点的消色差'),
(8,132,'练22.12','保留a反求两凸透镜焦距、b移动两凹透镜到另一像高、四间隔及两物像高'),
(9,133,'练22.13','保留玻璃球焦点主点、等效证明、表面小物成像及作图验证'),
(10,133,'练22.14','保留焦点主点、指定物距下高斯/牛顿两法与像大小虚实正倒'),
(11,134,'练22.23','保留最少器件、光路图、各元件最小尺寸与焦距条件；明确光强截面及室外可自由放置')
]
theory_mapping={
'88':['物像定义、等光程及波动解释、光轴和近轴条件','ch22-foundations.tex'],
'89':['实虚物像、球面折射/反射、光程二次展开、共轭和放大率','ch22-foundations.tex'],
'90':['光焦度、两焦距、牛顿公式、符号规则、反射轴转换','ch22-foundations.tex'],
'91':['四类符号、薄透镜两面密接、光焦度相加','ch22-foundations.tex/ch22-systems.tex'],
'92':['有间隔组合、光学间隔、等效主平面、理想映射定义','ch22-systems.tex/ch22-matrix.tex'],
'93':['平面共轭、主点焦点、特殊线和一般线作图','ch22-systems.tex'],
'94':['共轭线与点、角放大率；纠正倒数关系','ch22-systems.tex'],
'95':['基点基面、节点、同介质退化、球面/平面极限、六类透镜','ch22-systems.tex'],
'96':['厚透镜主点、同心/共焦极限、纵向倍率及坐标符号','ch22-systems.tex/ch22-matrix.tex'],
'97':['四种特殊厚透镜、平板平移、齐次坐标和射影引入','ch22-systems.tex/ch22-matrix.tex'],
'98':['射影矩阵、非退化条件、无焦与有焦、横纵角倍率','ch22-matrix.tex'],
'99':['焦点坐标下牛顿式、焦距比与折射率约束','ch22-foundations.tex/ch22-matrix.tex']}
figs=[
('7.1',88,'t02',1),('7.2',88,'t01',1),('7.3',89,'t03及p10q/p10s',2),
('7.4',90,'t04及t07',2),('7.5',91,'t04/t05及e03q/e03s',1),('7.6',92,'t06/t07及e04q/e04s',2),
('7.7',93,'t07',2),('7.8',94,'t04/t07',2),('7.9',94,'t09及p06q/p06s',1),
('7.10',95,'t08',1),('7.11',95,'t05',6),('7.12',97,'t10及p04/p13/p15',4),('7.13',97,'t13',2),
('题4',130,'p08q/p08s',1),('题5',131,'p09q/p09s',1),('题6',131,'p10q/p10s',1),
('题8',132,'p12q/p12s',1),('题11',134,'p23q/p23s',1)]
audit=dict(status='reviewed',review_date='2026-10-23',primary=dict(path=str(source.relative_to(W)),sha256=expected,
    theory_pages=list(range(88,100)),practice_pages=list(range(129,135)),
    boundary_pages=[87,100,128,135],scope='12个理论页及6个配套题页逐页查看；其他预览页只用于边界识别。'),
    original_questions=11,original_subparts_preserved=mapping,theory_page_mapping=theory_mapping,
    original_figure_groups=18,original_subpanels=32,figure_mapping=figs,
    theory_quantity=dict(original_ocr=original_counts,current=current_counts,limitation='字数只为辅助下限，不替代逐页概念、公式、限定条件与图形核对。'),
    source_tex_sha256=current,corrections=[
    '平面/球面顶点不统称任意系统的光心，主点和节点分别定义。',
    '角放大率采用n′mgθ=n，纵向同向坐标导数为(n′/n)m²。',
    '原运动介质题角比倒置，现改为sinθt/sinθi；θt明确为相位角。',
    '凸透镜—凹面镜题的两个镜位需满足适用条件；位移绝对值允许f=5或6cm。',
    '厚透镜消色差明确比较参考面，避免把有效焦距相同误认为固定后焦点重合。',
    '三维理想投影题限定近轴阶次，避免把高阶单位化误差当作物理轴向力矩。'],
    limits='不改变全书其他章节或全书发布状态；原图均以TikZ重绘，投影、非比例或等效图已在正文/图注注明。')
(H/'source_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print('34 questions + 34 solutions: complete referenced diagrams; 11 original questions and all subparts mapped.')
print('Theory Chinese characters:',sum(current_counts.values()),'vs original OCR',sum(original_counts.values()))
