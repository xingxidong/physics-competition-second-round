"""One-use chapter fourteen figure placement and real caption binding patch."""
from pathlib import Path
import json,re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='14')
qfig={f'ex:{i:02}':r'\FullFourteen'+n+'Q'for i,n in [(2,'Graded'),(4,'Cavity'),(5,'Expansion'),(6,'Response'),(8,'Polarized'),(10,'Opposed')]}
qp={1:'Triangle',2:'Cube',3:'Screened',4:'Saddle',6:'Decreasing',7:'ThickShell',8:'Slab',9:'Cylinder',10:'Planes',12:'Origin',13:'RingOsc',14:'BallEnergy',15:'Contraction',16:'RadialPolar',17:'CavityField',18:'Coaxial',23:'Perpendicular'}
qfig.update({f'pr:{i:02}':r'\FullFourteen'+n+'Q'for i,n in qp.items()})
sfig={f'ex:{i:02}':r'\FullFourteen'+n+'S'for i,n in [(1,'Rod'),(3,'Disk'),(4,'Cavity'),(6,'Response'),(7,'Tilted'),(8,'PolarizedEnergy'),(9,'RingLine')]}
sp={1:'Triangle',2:'Cube',4:'Saddle',5:'Arc',7:'ThickShell',11:'Quadrupole',12:'Origin',13:'RingOsc',14:'BallEnergy',15:'Contraction',16:'RadialPolar',17:'CavityField',18:'Coaxial',19:'Sectors',20:'TwoLines',21:'Trihedron',24:'Hemisphere',25:'Scattering'}
sfig.update({f'pr:{i:02}':r'\FullFourteen'+n+'S'for i,n in sp.items()})
notes={
'ex:01':r'题图的相对矢径从棒元指向P，解答图将同一对称源元的场放在P相加；横向分量先抵消，纵向分量的投影因子再留入积分。',
'ex:02':r'题图给密度随半径增加的球，解答图显示场在球内按半径平方增加；内高斯面只包围一部分电荷，球面势值还须接上外区积分。',
'ex:03':r'题图把圆盘分成同心薄环，解答图分别保留轴线两侧；势的绝对值项使电势连续，却在负导数中产生单侧场的符号和跃变。',
'ex:04':r'题图只标两球心和空腔边界，解答图中的均匀场来自正、负密度球的叠加；腔内每一点同时位于两球内部，线性位置项相消。',
'ex:05':r'题图的两个半径对应同一个总电量，解答图中的向外压力作用在整个球面；统一径向位移乘面积后才与自能对半径的变化对应。',
'ex:06':r'题图给相同外势，解答图分别用两种物体各自的力尺度归一；永久偶极的大小固定，诱导偶极必须先把内部极化自由度极小化。',
'ex:07':r'题图以两个投影视图区分真实极角和方位角，解答图先求A在B的场再确定B的稳定取向；小振动只改变允许转轴上的偏角，不能继续保持原极角。',
'ex:08':r'题图固定均匀极化而未预先给电荷，解答图中的退极化场和外部偶极场属于同一分布；束缚电荷的角投影决定偶极矩，完整能量还包括球外部分。',
'ex:09':r'题图的半无限线沿圆环轴线延伸，解答图比较同一积分区间的两个核；力核比势核多衰减一次幂，因此合力有限而完全分离参考的交叉能不有限。',
'ex:10':r'题图只固定偶极与外场相反的方向，解答图的球面由通量函数零值确定；球面法向分量消失后，切向分量仍把场线由南极引向北极。',
'pr:01':r'题图的三条边对应三个无序电荷对，解答图将被移走电荷参与的两项能量单独标出；保留的底边能量在初末状态都存在。',
'pr:02':r'题图在同一立方体内移动电荷，解答图把总通量与各面立体角分开；偏心不改变包围电量，却破坏各面之间的等价性。',
'pr:03':r'题图的原点未给定源电量，解答曲线在半径趋零时仍从有限正值开始；这就是中心点电荷的通量，随后连续负电荷使累计量下降。',
'pr:04':r'题图允许比较不同的位移约束，解答图分别标出正电荷在三个方向的力；负电荷全部反向，因此受限轴向稳定与自由三维稳定必须分别判断。',
'pr:05':r'题图的源角从正轴向两边量取，解答图的圆心电场却反向于源矢径；对称元的竖直分量抵消，只剩负轴分量进入积分。',
'pr:06':r'题图的密度在球面降为零，解答图的场峰却在内部；先按球壳体积累计电量，再除以高斯面积，才能判断场的极值。',
'pr:07':r'题图给两个半径边界，解答图分别画出零场内腔、带电层和球外；常势内腔的势值来自整个外层，不能因场为零重新设零点。',
'pr:08':r'题图以中面为参考，解答图的奇场和偶势分别接入板外常场、线性势；两界面上的连续性同时核对分段积分常数。',
'pr:09':r'题图给同轴高斯柱的横截面，解答图中的直线和反比例场在表面连续；求势需从同一表面参考向内、向外分别积分。',
'pr:10':r'题图两条截线代表正负无限电荷面，解答图在每个象限叠加有符号的法向场；跨越电荷面后方向折转，不能用一条固定斜线贯穿全图。',
'pr:11':r'题图的净电量与偶极矩相消，解答图显示领头四极项的角因子；轴向的精确势可核对远场幅度，而特殊角度还会消去这个二阶项。',
'pr:12':r'两图保持真实电荷位置不动，解答图只改变坐标标签；净电量乘原点位移给偶极矩的差，中性体系才没有这一项。',
'pr:13':r'题图把负电荷限制在环轴，解答图同时给轴向恢复与横向失稳；小振动频率由轴向线性项决定，机械约束排除了另外两种位移。',
'pr:14':r'题图的虚线外区仍有电场，解答条形图按真实能量比例分开球内外；组装积分止于电荷边界，场能积分却必须延伸到无穷远。',
'pr:15':r'题图以固定总电量缩小半径，解答两条曲线分别显示能量和压力的不同幂次；压力乘真实球面积后才与半径虚功相连。',
'pr:16':r'题图的向外箭头表示极化，解答图的向内箭头才表示电场；负体电荷和正面电荷总量抵消，内部场仍由所包围负电荷决定。',
'pr:17':r'题图给宏观场和同向极化，解答图把极化换算成同一电场单位后首尾相加；这只得到移去球内平均贡献后的远邻场。',
'pr:18':r'题图区分两种取向，解答图分别画偶极方向与中心受力；对间距求导时方向保持不变，反转一个偶极会反转交叉能和轴向力。',
'pr:19':r'题图规定共同圆形截断，解答图将两扇形的径向对数项分别保留；只有同一个截断参数才能在相加后消去，不能把有限主值说成绝对收敛。',
'pr:20':r'题图的两种距离属于相反号线源，解答图沿连接两线的横向方向显示势的对数比；相同长度截断消掉共同发散项，中面参考随之固定。',
'pr:21':r'题图的三条棱由相同极角和等间隔方位角给出，解答图把其方向送到单位球；三段大圆弧的有向边界积分给矢量面积，再乘径向积分长度。',
'pr:22':r'题图中的环可以反冲，解答图将相对椭圆与地面漂移分开；两质量相同使相减运动方程的恢复系数加倍，质心则保持匀速。',
'pr:23':r'题图的偶极和外场垂直，解答图另把零点附近的位移坐标转到势的主轴；场沿正曲率轴进入零点，沿负曲率轴离开，混合项不能直接丢掉。',
'pr:24':r'题图保留上半空间源，解答图把对称源元产生的场放在球心叠加；横向相消而竖直投影同向，半体球还需再累计径向薄层。',
'pr:25':r'题图固定入射直线、碰撞参数和吸引中心，解答图保留同一零阶双曲线；弱辐射部分再加入能量流图，中性导体部分则另用诱导偶极图说明不同的力律。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):
 kind,number=it['label'].split('r2ch14:')[1].split(':')
 return kind+':'+f'{int(number):02d}'
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
for q in row['questions']:
 p=B/q['file'];t=texts[p];j=group_end(t,q['start']+len(r'\begin{'+q['kind']+'}'))
 k=key(q);edits[p].append((j,j,'\n\\FullFourteenBindNextFigure{full:c14:q:'+k+'}\n'))
 if k=='ex:04':
  i=t.index(r'\rTwoFourteenFigure{cavity}',j,q['end']);z=i+len(r'\rTwoFourteenFigure');z=group_end(t,z);z=group_end(t,z)
  edits[p].append((i,z,qfig[k]))
 elif not q['has_figure']:
  assert k in qfig
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 prefix='\n\\FullFourteenBindNextFigure{full:c14:s:'+k+'}\n'
 if not s['has_figure']or k=='pr:25':prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c14:q:'+k+'}与解答图~\\ref{full:c14:s:'+k+'}，'+notes[k]+'\n\n'
 if s['bare']:
  edits[p].append((s['start'],s['start'],'\n\\begin{solution}'+prefix));edits[p].append((s['end'],s['end'],'\n\\end{solution}\n\n'))
 else:
  pos=s['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
p=B/'chapters/ch14.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if p.name=='ch14.tex':
  t=t.replace(r'\input{chapters/ch14-diagrams.tex}',r'\input{chapters/ch14-diagrams.tex}'+'\n'+r'\input{chapters/ch14-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullFourteenOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
