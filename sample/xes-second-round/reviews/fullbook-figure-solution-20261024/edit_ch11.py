"""One-use patch from a fresh inventory; move existing external figures and bind every Q/S."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='11')
qfig={f'ex:{i:02}':f'\\{n}'for i,n in enumerate(['FullElevenAtomsQ','FullElevenSeriesQ','rTwoElevenUTube','rTwoElevenFilm','rTwoElevenBubble','FullElevenInclinedQ','FullElevenFitQ','rTwoElevenAlternating'],1)}
pn={1:'Oxide',2:'Ruler',4:'Gap',5:'Hole',6:'Split',8:'RingPull',9:'Signed',10:'Young',11:'Plates',12:'Bridge',14:'Merge',16:'Einstein',17:'Amplitude'}
qfig.update({f'pr:{i:02}':r'\FullEleven'+n+'Q'for i,n in pn.items()})
sfig={f'ex:{i:02}':f'\\{n}'for i,n in [(1,'FullElevenAtomsS'),(2,'FullElevenSeriesS'),(3,'FullElevenUTubeS'),(5,'FullElevenBubbleS'),(6,'FullElevenInclinedS'),(7,'rTwoElevenFit')]}
sn={1:'Oxide',2:'Ruler',3:'Parallel',4:'Gap',6:'Split',7:'TwoBubble',8:'RingPull',9:'Signed',12:'Bridge',13:'Washburn',14:'Merge',16:'Einstein',17:'Amplitude',18:'Vacancy'}
sfig.update({f'pr:{i:02}':r'\FullEleven'+n+'S'for i,n in sn.items()})
notes={
'ex:01':r'题图的一个计量单元含两种原子实，解答图把单元数乘以每单元的原子数；晶格能量的三个方向属于每个原子，不属于每个化学式单位。',
'ex:02':r'题图中的两端间距固定而接头可以移动，解答图将每根杆的热伸长与弹性缩短分别画出；两段实际变化相消，共同轴向力由这个长度约束确定。',
'ex:03':r'题图的两液面从同一水平量高，解答图把两臂截成独立液柱；上端均受大气压，底部压强相等，所以较热、较轻的一臂必须更高。',
'ex:04':r'题图标出活动边向右的外拉力与向左的液膜合力，解答图的窄条是每面新增面积；两面的面积同时增加，而热量另由表面熵变化确定。',
'ex:05':r'题图保持气体数量和温度，解答曲线按外压下降方向追踪平衡半径；始终使用气体内压等于外压加薄膜压差，外压为零时内压仍不为零。',
'ex:06':r'两图均取管轴与水平成30度；竖直压头使用 $h$，沿管距离使用 $\ell$，二者由直角三角形相连，管径与接触角只决定毛细压差。',
'ex:07':r'题图只标已测两点，解答图才把相同数据连成直线并外推；横坐标是 $T^2$，因而直线斜率给晶格系数，截距给电子系数。',
'ex:08':r'题图明确强键在原胞内部、弱键跨原胞连接，解答图的两支频率来自这两类相邻作用；两个零波数振型分别同相、反相，不能将两支计数再乘原子数。',
'pr:01':r'题图逐个标出两个铝原子与三个氧原子，解答图按五个原子实的振动计热容；低温时变化的是各模式的热占据，化学计量数本身不变。',
'pr:02':r'题图的两行刻度对应同一把钢尺的不同温度，解答图把读到的格数乘以升温后的格长；修正的是尺的单位长度，物体自身的热膨胀仍需额外物性条件。',
'pr:03':r'题图允许端板轴向平移并约束其保持平行，解答图把同一端板施于两杆的相反轴向力画出；共同应变与总轴力为零必须同时满足。',
'pr:04':r'题图的间隙容纳最初的自由伸长，解答图的应力在接触前保持零；闭合间隙后，额外热应变才由弹性压缩抵消。',
'pr:05':r'题图给出晶体的两个主方向，解答图只将两方向的长度增量以相同倍率放大；圆孔边界也随材料映射，真实半轴由各自主膨胀系数决定。',
'pr:06':r'两图的大滴与八个小滴具有相同总体积；半径缩至一半使每滴面积变为四分之一，乘上八滴后才得到总面积增加。',
'pr:07':r'题图先给阀门开启前的两个半径，解答图在相同外压下比较薄膜压差；小泡失气会使半径差进一步扩大，因而等半径状态受到正反馈扰动。',
'pr:08':r'两图从略倾斜的上方分开显示环的内缘、外缘；两条接触线各贡献一个周长的向下张力，合计后才与扣除环重的附加拉力平衡。',
'pr:09':r'两图把柱面的直母线方向与鞍面的两个正交弯曲方向区分；压差使用带符号的曲率和，零和并不要求每一个曲率为零。',
'pr:10':r'题图与解答局部图都从液体内部量角，三种界面沿各自方向施力；求角度用水平分量平衡，求黏附功则改按单位面积界面的替换计算。',
'pr:11':r'两图以板间距 $d$ 和板宽 $w$ 定义液柱，弯月面沿板宽的曲率为零；上拉来自两条板边接触线，重力来自截面 $dw$，所以不能引入圆管截面。',
'pr:12':r'两图的切向箭头都具有0.80的竖直投影，解答图另把上板所受压差作用画出；接触线张力与接触圆盘压力属于不同边界贡献，方向相同后相加。',
'pr:13':r'题图沿管轴定义增长的液柱长，解答图改画同一长度的平方；恒毛细压差与随液柱长增加的阻力相平衡，给出直线斜率而非匀速前进。',
'pr:14':r'两图的箭头都从八滴指向一滴，面积减少在输入功与表面熵变化中保持同一负号；机械功可回收，热量同时从液滴流向恒温热源。',
'pr:15':r'题图的环只表示四个一维位移的周期连接，解答图改画实际的正负初位移；两支共轭波数合成实驻波，能量仍按四根键各计一次。',
'pr:16':r'题图给同一特征温度下的热容函数，解答图标出 $T/\Theta_E=1/3$ 与1两点；每个点都使用完整占据因子，不能在这些温度先取低温极限。',
'pr:17':r'题图选区边相位使相邻原子位移反向，解答图把峰值 $A$ 带入每根键的相对伸长；周期平均之后再以每原子总能量等于 $k_BT$ 定义特征温度。',
'pr:18':r'题图的空位将入射声波散射，解答图在同一传播距离上比较两温度的声强；升温增加散射中心，使指数衰减更快，其长度与振幅衰减长度的定义须分开。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):return it['label'].split('r2ch11:')[1]
outside={3:r'\rTwoElevenUTube',5:r'\rTwoElevenBubble',7:r'\rTwoElevenFit',8:r'\rTwoElevenAlternating'}
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));depth=1;j=start+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else -1
  j+=1
 k=key(q);edits[p].append((j,j,'\n\\FullElevenBindNextFigure{full:c11:q:'+k+'}\n'))
 if not q['has_figure']:
  assert k in qfig;stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end']);edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
 if k.startswith('ex:')and int(k.split(':')[1])in outside:
  macro=outside[int(k.split(':')[1])];i=t.index(macro,q['end']);assert i-q['end']<10;edits[p].append((i,i+len(macro),''))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 prefix='\n\\FullElevenBindNextFigure{full:c11:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c11:q:'+k+'}与解答图~\\ref{full:c11:s:'+k+'}，'+notes[k]+'\n\n'
 if s['bare']:
  edits[p].append((s['start'],s['start'],'\n\\begin{solution}'+prefix));edits[p].append((s['end'],s['end'],'\n\\end{solution}\n\n'))
 else:
  pos=s['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
p=B/'chapters/ch11.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if p.name=='ch11.tex':
  t=t.replace(r'\input{chapters/ch11-diagrams.tex}',r'\input{chapters/ch11-diagrams.tex}'+'\n'+r'\input{chapters/ch11-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullElevenOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
