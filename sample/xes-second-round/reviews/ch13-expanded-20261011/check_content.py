from pathlib import Path
import json,re,sys
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256
modules=['probability','moments','entropy','ensemble','maxwell','equipartition','workheat']
texts={m:(BOOK/f'chapters/ch13-{m}.tex').read_text() for m in modules}
rows={
68:[('样本空间的不同、互斥、完备结果','probability','样本空间'),('事件是结果的子集','probability','A\\subset'),('有限古典概型及等概率条件','probability','各点确实等可能'),('几何概型及可测集合','probability','可测事件'),('联合空间是直积','probability','直积'),('概率作为模型权重','probability','指定每个点的概率'),('事件的点概率相加','probability','事件概率')],
69:[('互斥加法与概率公理','probability','可数可加'),('连续密度及归一性','probability','密度可以'),('条件概率','probability','P(B\\mid A)'),('独立及对称性','probability','独立性是对称'),('连续联合密度乘积','probability','f_{X,Y}'),('变量变换雅可比','moments','绝对值不能省略'),('高斯速度平方的正负分支','moments','x_\\pm')],
70:[('能量变换须合并分支','moments','少一半'),('样本平均','moments','样本平均'),('期望与大数律','moments','大数律'),('方差及相对涨落','moments','相对方差'),('平均方差缩减','moments','切比雪夫'),('一般函数的期望','moments','g(X)'),('信息熵及信息可加性','entropy','I(ab)'),('柯西分布平均不存在','moments','柯西分布')],
71:[('对数信息量推导','entropy','aI\'(a)'),('确定事件的信息为零','entropy','I(1)=0'),('细分事件熵增','entropy','pq_j'),('条件熵加权','entropy','组内熵必须乘'),('分组熵链式法则','entropy','链式法则')],
72:[('独立变量的熵相加','entropy','p_iq_j'),('联合熵不超过边缘熵之和','entropy','H(X,Y)\\leq'),('Jensen不等式方向','entropy','凹函数'),('互信息','entropy','互信息'),('振动方向投影的相关信息','entropy','平面振动')],
73:[('有限概率模型与几何模型','probability','几何概率'),('球面几何分布','probability','球面方向'),('独立的四种补事件组合','probability','四种组合'),('随机变量与均值方差','moments','期望是分布加权'),('连续信息熵','entropy','参考分辨率'),('固定方差高斯最大熵及速度方差','entropy','最大微分熵')],
74:[('边缘密度及独立最大联合熵','entropy','边缘密度'),('经典确定性与宏观无序','ensemble','经典孤立体系'),('时间反演和有限精度','ensemble','速度精确反向'),('系综与单状态','ensemble','系综是'),('外在随机性及混沌边界','ensemble','自由度多不自动等于混沌'),('内在随机性及衰变涨落','ensemble','生存概率'),('等概率原理','ensemble','微正则'),('振子位置停留及相空间测度','ensemble','时间均匀对应相角均匀'),('Liouville定理及其限度','ensemble','Liouville')],
75:[('最概然分布','ensemble','Stirling'),('分子混沌及H定理','ensemble','分子混沌'),('三维Maxwell速度密度','maxwell','三维速度密度'),('独立高斯速度分量','maxwell','三个独立高斯'),('球壳速率密度','maxwell','4\\pi v^2'),('平均与方均根速率','maxwell','v_{\\rm rms}'),('粒子通量及动量压强','maxwell','单向粒子数通量'),('光子气通量与压强','maxwell','光子气体')],
76:[('近独立子系统及平均场','equipartition','平均场'),('玻尔兹曼分布','equipartition','正则密度'),('平均能量归一积分','equipartition','平均能量就是'),('每个二次项均分','equipartition','分部积分'),('重力、离散能级及偶极非均分','equipartition','三维定长电偶极子'),('内能是温度及外参量的函数','workheat','外参量'),('绝热功及分布不变的适用条件','workheat','充分条件'),('热是占据重排','workheat','重新分配概率'),('熵与可逆热关系','workheat','\\delta Q_{\\rm rev}')]
}
objects=[]
for page,entries in rows.items():
 for i,(desc,mod,mark) in enumerate(entries,1):
  assert mark in texts[mod],(page,desc,mark)
  objects.append(dict(id=f'winter:ch13:p{page:03}:o{i:02}',physical_page=page,printed_page=page-1,description=desc,target=f'chapters/ch13-{mod}.tex',marker=mark,source_scan_viewed=True))
sources={n:(HERE/f'source/original-{n:03}.txt').read_text() for n in range(68,77)}
split74=sources[74].rfind('5.2');split75=sources[75].rfind('5.3');split76=sources[76].find('5.5')
assert min(split74,split75,split76)>0
groups=[('数学基础','\n'.join(sources[n] for n in range(68,74))+sources[74][:split74],['probability','moments','entropy']),
 ('统计假设',sources[74][split74:]+sources[75][:split75],['ensemble']),
 ('麦克斯韦分布',sources[75][split75:],['maxwell']),
 ('能均分',sources[76][:split76],['equipartition']),
 ('功热熵',sources[76][split76:],['workheat'])]
han=lambda t:len(re.findall('[\u4e00-\u9fff]',t))
def exposition(t):
 t=re.sub(r'\\\[.*?\\\]|\\begin\{(?:equation|align\*?)\}.*?\\end\{(?:equation|align\*?)\}','',t,flags=re.S)
 return re.sub(r'\\(?:sub)?section\{[^}]*\}','',t)
counts={}
for name,src,mods in groups:
 a=han(src);b=han('\n'.join(exposition(texts[m]) for m in mods));assert b>=a,(name,a,b)
 counts[name]=dict(source_ocr_han=a,target_exposition_han=b,target_modules=mods,status='not_reduced')
ex=(BOOK/'chapters/ch13-examples.tex').read_text();pr=(BOOK/'chapters/ch13-practice.tex').read_text();sol=(BOOK/'chapters/ch13-solutions.tex').read_text()
assert ex.count(r'\begin{examplebox}')==ex.count(r'\begin{solution}')==10
assert re.findall(r'r2ch13:ex:(\d+)',ex)==[f'{n:02}' for n in range(1,11)]
assert pr.count(r'\begin{practicebox}')==sol.count(r'\subsection*{练')==20
assert re.findall(r'r2ch13:pr:(\d+)',pr)==[f'{n:02}' for n in range(1,21)]
alltex='\n'.join(p.read_text() for p in BOOK.glob('chapters/ch13*.tex'))
assert not re.search(r'原题出处|改编说明|秋季|春季|寒假|学而思|\x00',alltex)
assert r'\includegraphics' not in alltex and r'\includepdf' not in alltex
diagram=(BOOK/'chapters/ch13-diagrams.tex').read_text()
tags=re.findall(r'\}\{([a-z0-9]+)\}\}',diagram)
assert len(tags)==len(set(tags))
labels=re.findall(r'\\label\{([^}#]+)\}',alltex)+['r2ch13:fig:'+m for m in tags]
assert len(labels)==len(set(labels))
assert set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}',alltex)).issubset(labels)
refs=[
 dict(book='程书热光近代篇',number='1.7.2',physical_pages=[37],target='chapters/ch13-maxwell.tex',scope='速率分布、升温曲线与区间面积'),
 dict(book='程书热光近代篇',number='1.7.3、例1.21',physical_pages=[38,39,40],target='r2ch13:ex:05',scope='碰壁柱体及粒子通量；用完整Maxwell积分，避免将平均分量与方均根混用'),
 dict(book='物理学大题典5',number='6.3',physical_pages=[227],target='r2ch13:pr:14',scope='固定能量振子的随机时刻位置分布'),
 dict(book='物理学大题典5',number='6.5',physical_pages=[227,228],target='r2ch13:pr:15',scope='有偏晶格随机游走的平均位置和涨落'),
 dict(book='物理学大题典5',number='6.12',physical_pages=[231,232],target='r2ch13:pr:18',scope='两能级态计数、负温度条件和热流方向'),
 dict(book='物理学大题典5',number='7.5',physical_pages=[247,248],target='r2ch13:pr:09',scope='正则能量涨落和热容，宏观相对涨落'),
 dict(book='物理学大题典5',number='7.9',physical_pages=[251],target='r2ch13:pr:19',scope='单端拉链的有限几何级数，保留有限节数高温极限'),
 dict(book='物理学大题典5',number='7.1',physical_pages=[244],target='r2ch13:ex:09',scope='有限三能级模型；明确每粒子非简并状态及约束，采用正确有限单粒子配分函数，不沿用原解无界几何级数')]
result=dict(status='passed',counts=dict(examples=10,practices=20,solutions=30),source_objects=objects,source_figures=[],secondary_references=refs,module_text_counts=counts,
 corrections=['概率密度允许零，变换含绝对雅可比及全部分支','连续熵采用参考尺度，原高斯熵符号更正','ln是凹函数，互信息证明保留零概率支撑','多自由度不必然混沌，Liouville不自动证明遍历或弛豫','区分细粒化熵与碰撞H定理的粗粒化描述','绝热不意味着原坐标下的密度形状不变','平均速度分量不得用方均根代替','有限三能级的配分函数与无界振子区分'],
 excluded_pages=[dict(physical_page=77,reason='空白页，仅保留页眉页脚'),dict(physical_page=78,reason='光波与光线新章起始')],
 source_tex_sha256={p.name:sha256(p) for p in sorted(BOOK.glob('chapters/ch13*.tex'))},
 source_scan_sha256={f'source/original-{n:03}.png':sha256(HERE/f'source/original-{n:03}.png') for n in range(68,79)},
 limits='中文OCR计数仅辅助；原9教学页全部目视核对。原章没有插图，所有本章图均为新增矢量分析图；分布曲线按明确方程绘制，示意图不冒充定量数据。')
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('passed',len(objects),'objects;',counts)
