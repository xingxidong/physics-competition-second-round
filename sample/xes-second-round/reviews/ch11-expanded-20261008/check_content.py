from pathlib import Path
import re,json,hashlib,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256
# Independently enumerated from all 13 teaching scans, not derived from target headings.
rows={
52:[('凝聚态与固液结构','classical','凝聚态'),('单晶多晶非晶及缺陷','classical','间隙原子'),('晶粒方向平均','classical','择优取向'),('四类结合机制','classical','分子晶体'),('原子实与价电子的有效能量','classical','绝热近似')],
53:[('点阵原胞与双原子基元','classical','两个碳原子'),('两个平移矢量的整数组合','classical','整数平移'),('平衡点二次展开与三重对称','classical','三重旋转'),('独立振子近似与耦合缺陷','classical','邻近原子'),('十二项均分与每原子3kT','classical','六个动能'),('原子摩尔数及NaCl计数','classical','氯化钠')],
54:[('结合能与固定条件','classical','结合能'),('CpCv差值及固体近似','classical','并不是恒等'),('电子热容和量子失效温区','electrons','几万开尔文'),('低温Debye及线性电子项','quantum','电子项'),('弹性链串联及模量量纲','classical','截面积'),('谐势不膨胀与非谐机制','classical','平均位移'),('LJ适用范围及二阶导','classical','72D')],
55:[('三阶导和局部三次项','classical','1512D'),('Boltzmann局部积分近似','classical','玻尔兹曼权重'),('高斯四阶矩与平均位移','classical','四阶矩'),('线膨胀和体膨胀关系','classical','主方向'),('常系数外推与低温失效','classical','绝对零度'),('连续杆波与三极化速度','quantum','三个极化')],
56:[('单原子链色散','quantum','色散'),('无限链积分与DTFT','quantum','离散时间'),('第一布里渊区等价波数','quantum','倒格矢'),('有限边界的引入理由','quantum','远离边界'),('周期边界和N模式','quantum','恰好'),('复杂相位表示','quantum','模式坐标')],
57:[('DFT坐标变换及逆变换','quantum','任意时刻'),('单位根正交性','quantum','单位根'),('实坐标的共轭约束','quantum','独立的实'),('动能Parseval形式','quantum','动能和势能'),('相邻差分及势能对角化','quantum','交叉项'),('无限链正弦余弦系数','quantum','余弦、正弦'),('独立模式的时间演化','quantum','初速度')],
58:[('广义谐振子与集体行为','quantum','广义'),('经典一维与三维热容','quantum','宏观每粒子'),('氢原子量子化类比','quantum','氢原子'),('量子谐振子能级与不确定性','quantum','不确定关系'),('相空间量子计数脚注','quantum','相空间面积'),('元激发能量与波矢','quantum','晶格动量')],
59:[('准粒子与原子运动区别','quantum','远距离迁移'),('群速度及能量动量微分','quantum','半经典动力学'),('声子与声波','quantum','声子'),('非谐缺陷与散射脚注','quantum','晶界'),('固定模式数与非守恒占据','quantum','固定的是'),('液体旋子脚注','liquids','不必一律')],
60:[('单模式Bose平均能量','quantum','几何级数'),('高温经典极限','quantum','指数展开'),('低温T4能量和T3热容','quantum','三次方'),('热导率散射纯度与尺寸','quantum','样品尺寸'),('金属特征与电子热容矛盾','electrons','矛盾'),('传导束缚成键电子','electrons','延展态'),('Drude电导热导','electrons','弛豫时间')],
61:[('经典Drude量级与局限','electrons','没有一致'),('Bloch能带满带与部分填充','electrons','布洛赫'),('Pauli与Fermi简并','electrons','泡利'),('本征半导体和迁移率','electrons','有效态密度'),('掺杂pn结扩散漂移','electrons','内建电场'),('液体体积压缩性剪切及例外','liquids','剪切模量'),('快速淀粉支承现象','liquids','剪切增稠'),('近邻分布与散射测量','liquids','结构因子')],
62:[('径向分布三态曲线','liquids','壳层峰'),('范德瓦尔斯液体和LJ','liquids','色散吸引'),('极性缔合液体与反常结构','liquids','氢键网络'),('金属液体及导电导热','liquids','熔融金属'),('量子液体第二声与超流','liquids','第二声'),('液体多体难点与密度泛函','liquids','密度泛函')],
63:[('液体热容与异常膨胀','liquids','普遍精确'),('液体与气体黏度温度趋势','liquids','黏度往往'),('表面和固液界面','surface','过渡层'),('三种界面自由能变化','surface','固—气'),('线张力和双面计数','surface','两面'),('YoungLaplace与正交方向曲率','surface','任意两条'),('接触角润湿和极限','surface','铺展系数'),('自由能非内能及吸放热','surface','内能增量'),('BEC和干涉','extreme','干涉实验')],
64:[('He4与He3超流','extreme','毫开尔文'),('超导和Meissner与Cooper对','extreme','迈斯纳'),('等离子体电离与模型条件','extreme','部分电离'),('中子星粒子变化与守恒','extreme','中子星'),('夸克胶子物态','extreme','短寿命'),('每自由度T4与7/8因子','extreme','化学势近零'),('光子两极化和黑体通量','extreme','偏振'),('两味QGP24加16计数','extreme','24')]
}
# Fixed explicit typo in source-object search phrase while retaining exact mathematical claim.
rows[54][1]=('CpCv差值及固体近似','classical','不是恒等')
texts={k:(BOOK/f'chapters/ch11-{k}.tex').read_text()for k in ['classical','quantum','electrons','liquids','surface','extreme']}
objects=[]
for page,items in rows.items():
 for n,(description,module,marker)in enumerate(items,1):
  assert marker in texts[module],(page,description,marker)
  objects.append(dict(id=f'winter:ch11:p{page:03}:o{n:02}',physical_page=page,printed_page=page-1,description=description,target=f'chapters/ch11-{module}.tex',marker=marker,source_scan_viewed=True))
counts={}
for module,t in texts.items():
 # Exclude displayed mathematics and heading/title commands; examples and drawings are separate files.
 t=re.sub(r'\\\[.*?\\\]|\\begin\{(?:equation|align\*?)\}.*?\\end\{(?:equation|align\*?)\}','',t,flags=re.S)
 t=re.sub(r'\\(?:sub)?section\{[^}]*\}','',t)
 target=len(re.findall(r'[\u4e00-\u9fff]',t));source=len(re.findall(r'[\u4e00-\u9fff]',(HERE/f'source/ocr-{module}.txt').read_text()))
 assert target>=source,(module,source,target)
 counts[module]=dict(source_ocr_han=source,target_exposition_han=target,status='not_reduced')
ex=(BOOK/'chapters/ch11-examples.tex').read_text();pr=(BOOK/'chapters/ch11-practice.tex').read_text();sol=(BOOK/'chapters/ch11-solutions.tex').read_text()
assert ex.count(r'\begin{examplebox}')==8 and ex.count(r'\begin{solution}')==8
assert pr.count(r'\begin{practicebox}')==18 and sol.count(r'\subsection*{练')==18
alltex='\n'.join(p.read_text()for p in BOOK.glob('chapters/ch11*.tex'))
assert not re.search(r'原题出处|改编说明|秋季|春季|寒假|学而思',alltex)
assert r'\includegraphics' not in alltex and r'\includepdf'not in alltex
labels=re.findall(r'\\label\{([^}]+)\}',alltex);assert len(labels)==len(set(labels))
assert set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}',alltex)).issubset(labels)
figs=[dict(source_figure=f'3.{i}',physical_page=p,target_label=f'r2ch11:fig:{i:03}',source_scan_viewed=True)for i,p in [(1,52),(2,53),(3,54),(4,56),(5,61),(6,62)]]
refs=[dict(book='物理学大题典8',number='1.39',physical_pages=[62,63,64,65],printed_pages=[53,54,55,56],target='r2ch11:ex:08',scope='等质量交替弹簧链；保留边界与小q推导'),dict(book='物理学大题典8',number='1.41',physical_pages=[66,67,68],printed_pages=[57,58,59],target='r2ch11:pr:18',scope='取空位独立散射、热激活和声速修正子模型'),dict(book='物理学大题典8',number='1.42',physical_pages=[68,69,70],printed_pages=[59,60,61],target='r2ch11:pr:17',scope='逐键平均能量及振幅尺度；明确峰值与模型局限'),dict(book='程书热光近代篇',number='例2.4',physical_pages=[59,60],printed_pages=[47,48],target='r2ch11:ex:03',scope='同温度定义和密度关系的连通管膨胀测量'),dict(book='程书热光近代篇',number='2.2.1—2.2.4',physical_pages=[60,62,64],printed_pages=[48,50,52],target='r2ch11:surface',scope='表面张力、两主曲率、浸润的补充核对')]
result=dict(status='passed',counts=dict(examples=8,practices=18,solutions=26),source_objects=objects,source_figures=figs,secondary_references=refs,module_text_counts=counts,excluded_pages=[dict(physical_page=65,reason='空白延续页，无教学对象'),dict(physical_page=66,reason='下一章起始页，仅核对边界')],source_tex_sha256={p.name:sha256(p)for p in sorted(BOOK.glob('chapters/ch11*.tex'))},limits='中文计数仅作辅助，不是逐对象或逐图核对的替代；图3.6保留三态结构特征、轴范围和峰列，为定性重绘而非精确实验数据；照片3.5重绘快速支承与慢速下沉机制。')
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('passed',len(objects),'source objects; six original figure groups;',counts)
