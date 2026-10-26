"""One-use binding patch; run only against the pre-binding fresh inventory."""
from pathlib import Path
import json,re,difflib
R=Path(__file__).resolve().parent; B=R.parents[1]
row=next(r for r in json.loads((R/'inventory.json').read_text())['chapters']if r['chapter']=='10')
qnames=['Carnot','Diesel','Brayton','Finite','Available','Mix','Vdw','Film','Reaction','Cooler']
pn={1:'Impossible',2:'CarnotPractice',3:'Lenoir',4:'Compare',5:'Stirling',7:'Cv',8:'Load',9:'Contact',10:'RootC',12:'Distinguish',13:'Consistent',14:'Response',16:'Dimer',17:'House',19:'Conduction',20:'Matrix'}
qfig={f'ex:{i:03}':r'\FullTen'+n+'Q'for i,n in enumerate(qnames,1)}
qfig.update({f'pr:{i:03}':r'\FullTen'+n+'Q'for i,n in pn.items()})
sfig={f'ex:{i:03}':r'\FullTen'+n+'S'for i,n in [(2,'Diesel'),(4,'Finite'),(5,'Available'),(9,'Reaction')]}
sfig.update({f'pr:{i:03}':r'\FullTen'+n+'S'for i,n in pn.items()if i!=8})
sfig.update({'pr:006':r'\FullTenLineS','pr:015':r'\FullTenRubberS','pr:018':r'\FullTenTriangleS'})
notes={
'ex:001':r'题图把共同的 $A,C$ 两态固定，解答图分别闭合两种气体的四个状态；绝热体积比由各自的 $\gamma$ 决定，而每周功取决于高温等温段的体积比。',
'ex:002':r'两图的横轴都采用体积的对数，$2\to3$ 等压使温度与体积同比增大，$3\to4$ 必须回到与状态1相同的横坐标；用这一闭合关系确定 $T_4$ 后，才累计各段热量。',
'ex:003':r'题图把两条等压段的温差显出，解答图再用准确的 $p$--$V$ 曲线表示最优循环；$T_2=xT_L,T_4=T_H/x$ 同时随压比改变，所以应对净功整体求导。',
'ex:004':r'两图的热机都在两个有限物体之间取功，终温须由二者总熵不变确定；热体失去的能量与冷体得到的能量之差，沿向下的功箭头输出。',
'ex:005':r'题图的箭头沿热体降温方向移动，解答图的函数给每一小段热量可转成的功比例；阴影的积分包含效率随温度降低而下降，不能以初始效率乘全部热量。',
'ex:006':r'题图的两室宽度对应初始体积比，解答图中的两张膜分别让 $A$、$B$ 通过；每张膜仅受被阻挡组分的净推力，逐组分的可用体积因而分别扩大到总体积。',
'ex:007':r'题图的气体和真空各占总容积的一半，解答图撤板后的外壁仍固定；没有热与外功，温降来自非理想气体内能的体积项，不能套理想气体等温结论。',
'ex:008':r'两图中的可动边长为 $l$，移动 $\Delta x$ 同时增加两面的面积；图上拉力给功，表面张力的温度导数另给熵与可逆热，两项共同构成内能增加。',
'ex:009':r'两图的容器维持同一 $T,p$，箭头只改变 $A,B$ 的组成；平衡要求沿这一反应方向的 $\mu_B-\mu_A$ 为零，并由二阶导数确认是极小值。',
'ex:010':r'题图的三支能流采用同一个模块边界，解答抛物线给固定两端温度下的冷端吸热率；先对该曲线求最大值，再用电功补齐热端排热与熵收支。',
'pr:001':r'两图的三个能量箭头完全相抵，但解答图标出的两个热源熵变之和为负；循环工作物质不留下熵变化，因而不能补偿这个负值。',
'pr:002':r'题图的水平边分别位于600 K与300 K，解答图的两条竖边熵不变；两段绝热把体积比固定下来，两条等温边再交换同样大小、方向相反的熵。',
'pr:003':r'两图的等容边先把压强提高八倍，绝热边一直延伸至初压；返回边等压，因此其体积比也等于 $T_3/T_1$，这把闭合条件带入放热量。',
'pr:004':r'两图把等容吸热与等压吸热区分，末体积都回到共同的压缩前体积；比较效率时保留截断比 $a$，不能把两种加热段的热容混用。',
'pr:005':r'题图两条弯边为等容过程，解答图把这些过程的热量移到工质与回热器之间；完全回热时，它们不穿过整机的外边界，外部吸热只剩高温等温段。',
'pr:006':r'题图的直线给实际 $p(V)$，解答图把它转换为热量微分系数；系数过零后转为放热，两个有向三角形必须分开求面积。',
'pr:007':r'题图的热容直线在解答图中仍是同一函数，熵积分要先除以对应温度；体积加倍产生的 $R\ln2$ 另加，不能与内能积分混淆。',
'pr:008':r'题图的外载骤降，解答图给实际末态与可逆末态两支；实际功使用恒定外压乘体积增量，随后用能量守恒求温度，末态确定后才计算熵。',
'pr:009':r'题图允许选择传热或取功，解答图显示两种选择的不同终温；直接接触保能量，可逆热机保整体熵，不能共用同一个末温。',
'pr:010':r'两图中的同一条 $C(T)$ 曲线分别进入能量积分与熵积分；前者积分 $T^{1/2}$，后者积分 $T^{-1/2}$，因此对应不同的温度平均。',
'pr:011':r'题图的初温沿杆长线性变化，解答图中的400 K水平线只对应没有功输出的均温过程；若通过微型热机可逆取功，须改以各小段总熵不变求较低终温。',
'pr:012':r'两图上下两组容器具有相同温度与压强，区别只在右室粒子的种类；不同气体各自扩大可用体积，同种气体撤板则没有可测的组成变化。',
'pr:013':r'题图两条等温线的温度系数与理想气体不同，解答图由 $Tp_T-p$ 确定内能的体积导数；再对温度求导，直接检验题给热容能否与该物态式相容。',
'pr:014':r'题图在同一参考态比较等温与等熵的微小压缩，解答图的等熵线较平；其斜率绝对值之比等于 $C_V/C_p$，与热容差的计算相互核对。',
'pr:015':r'题图的外拉力输入 $X\dd L$，解答图的直线下三角形给等温输入功；温度依赖的斜率还决定熵减少，因而等温拉伸同时向外放热。',
'pr:016':r'题图把两个单体结合成一个二聚体，解答图保留 $n_A+2n_B$ 的守恒；总压增大有利于粒子数较少的一侧，但总物质的量本身并不守恒。',
'pr:017':r'题图的热泵向室内排热、墙壁向室外漏热，解答图让这两支热流在稳态相等；室温升高同时降低热泵性能并增大漏热，决定平衡与稳定性。',
'pr:018':r'题图的三条边在解答图中围成净功三角形；斜边下面还包含放热矩形，吸热量为二者之和，不能仅把三角形面积当作吸热量。',
'pr:019':r'两图的热流从400 K端流向300 K端，解答曲线随温度下降而上升；局部熵产生用同一热流除以当地温度的平方，积分后等于两端熵流之差。',
'pr:020':r'题图的椭圆说明 $L_A$ 对所有力方向都有非负熵产生，解答图另外标出指定的力向量；$L_B$ 沿图示直线却给负值，故对角元为正仍不足以保证可行。'}
texts={}; edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):
 if item['label']:return item['label'].split('r2ch10:')[1]
 n=re.findall(r'\\subsection\*\{练10\.(\d+)',texts[B/item['file']][:item['start']])[-1]
 return f'pr:{int(n):03}'
for q in row['questions']:
 p=B/q['file'];t=texts[p];i=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));d=1;j=i+1
 while d:
  if t[j]in'{}'and t[j-1]!='\\':d+=1 if t[j]=='{'else -1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullTenBindNextFigure{full:c10:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 prefix='\n\\FullTenBindNextFigure{full:c10:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c10:q:'+k+'}与解答图~\\ref{full:c10:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((s['start']+len(r'\begin{solution}'),prefix))
p=B/'chapters/ch10.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,a in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+a+t[i:]
 if p.name=='ch10.tex':
  t=t.replace(r'\input{chapters/ch10-diagrams.tex}',r'\input{chapters/ch10-diagrams.tex}'+'\n'+r'\input{chapters/ch10-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullTenOriginalCaption\n'
 if p.name=='ch10-examples.tex':t=t.replace(r'\bookcaption{最优压比下的布莱顿循环，$2\to3$ 与 $4\to1$ 等压，另两段可逆绝热}\label{r2ch10:fig:brayton-opt}',r'\bookcaption{最优压比下的布莱顿循环，$2\to3$ 与 $4\to1$ 等压，另两段可逆绝热\label{r2ch10:fig:brayton-opt}}')
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
