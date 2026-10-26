"""One-use question/solution figure placement using fresh inventory positions."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='16')
F='\\FullSixteen'
qex={1:'WireQ',2:'RadialQ',3:'ExThreeQ',5:'StarQ',6:'LoadQ',7:'CubeQ',8:'CompensatedQ'}
qpr={1:'AluminumQ',3:'AtmosphereQ',5:'PrFiveQ',6:'PrSixQ',10:'HypercubeQ',15:'PrFifteenQ',16:'AreaQ',17:'VariationQ',18:'CompleteQ',20:'DiffusionQ'}
qfig={**{f'ex:{i:02}':F+n for i,n in qex.items()},**{f'pr:{i:02}':F+n for i,n in qpr.items()}}
sex={1:F+'WireS',3:F+'SourcePowerS',4:F+'ExFourS',5:r'\ChSixteenStarMesh',6:F+'LoadS',7:F+'CubeS',8:F+'CompensatedS',9:F+'WeightedS'}
spr={1:'AluminumS',2:'StoppingS',3:'AtmosphereS',4:'MHDS',5:'HallSignS',6:'SheetS',7:'RelaxationS',8:'PrEightS',10:'HypercubeS',11:'CircularModesS',12:'RhombicS',13:'SurfaceS',14:'PrFourteenS',15:'PrechargedS',16:'AreaS',17:'VariationS',18:'CompleteS',19:'LadderS',20:'DiffusionS'}
sfig={**{f'ex:{i:02}':n for i,n in sex.items()},**{f'pr:{i:02}':F+n for i,n in spr.items()}}
replace={'ex:05':r'\ChSixteenStarMesh','ex:07':r'\ChSixteenCubeNetwork','pr:05':r'\ChSixteenHall'}
notes={
'ex:01':r'题图的薄片面积随位置增大，解答曲线显示同一总电流下的密度与场随之降低。相邻薄片的电势降串联相加，局部耗散也应乘回各自体积。',
'ex:02':r'两图保留相同球形边界。连续性固定穿过每个高斯球的总电流，本构再给电场；随半径变化的电导率使电场的散度不为零。',
'ex:03':r'题图的源输出电流统一向上，解答图则按理想源的能量转换分别核算。较低源的负输出不等于负内阻热，它同时吸收储能并在自身内阻发热。',
'ex:04':r'题图的桥臂位于两个分压节点之间，解答等效图把较高的$Y$画在上端。有向电流仍为$Y\to X$，对应原图向上的检流计电流，位置重排不改变端口关系。',
'ex:05':r'题图只给原来的三个星支路，解答图再连接三个外端形成等效三角形。中心无额外注入使其电势可由KCL消去，端口关系要对任意三端电势同时成立。',
'ex:06':r'题图明确唯一的串联内阻，解答曲线分别比较负载功率与能量利用比例。它们使用同一个电流，却有不同的极值位置。',
'ex:07':r'题图给真实八节点和十二条棱，解答图把等势节点按汉明层合并。每两层间的真实边数给并联电导，不能只数三维图中可见的边。',
'ex:08':r'题图保留两类载流子，解答图显示它们的横向响应相消后纵向电阻仍随磁场增大。横向开路约束的是总电流，不是分别令两类横向速度为零。',
'ex:09':r'题图每个节点都连到一个输入支路，解答图对应三条KCL再逐步消元。输出开路排除了负载电流，所得权重因此属于指定端口条件。',
'pr:01':r'题图给电流和材料参数，解答图把常规电流与电子漂移方向分开。随机运动只贡献速率分布，不能把其平均速率直接当成定向漂移。',
'pr:02':r'题图的绕制方向确定惯性驱动的有向积分，解答图仅以单向RL衰减示例说明总通过电量对应波形面积。计算总量所需的是初末电流相同，具体波形不必预先求出。',
'pr:03':r'题图的径向坐标向外，地表场却指向地面；解答图同时保留有向场、电流和地球净电荷的符号。球对称连续性先固定$r^2J_r$，再由本构和高斯定律得到空间电荷。',
'pr:04':r'题图中流动、磁场与横向电流两两垂直，解答图把磁阻力与流动方向对照。通道压差供给的机械功必须同时支付黏性耗散和电路输出。',
'pr:05':r'题图未给横向场预定符号，解答图用一组明确迁移率比说明符号翻转。一般结果仍须由两种电导张量相加，再施加总横向开路条件得到。',
'pr:06':r'题图给二维样品和复场，解答图把两种互斥的横向边界并列。张量求逆后再施加开路条件，面密度与面电流的单位须一直保持。',
'pr:07':r'题图中的内球和无限外介质有各自传导参数，解答图分别追踪体电荷、包围总电荷及它们的差。界面积累由内外法向传导电流之差决定。',
'pr:08':r'题图保留五条实际电阻，解答桥口等效图只替换断桥后的四臂及电源。等效图中$Y$重排在上端，$Y\to X$仍对应原图向上的电流。',
'pr:09':r'题图中的重合线只计一次，解答图则对一个角块的开路内角作节点消元。角块的电导随尺寸缩小而放大三倍，连接角块的中间线段也要采用同一比例。',
'pr:10':r'题图给二进制邻接的三维示例，解答图将体对角线分层与一般端点的模式筛选分开。一般$k$时只有与差集相交为奇数的模式承担源投影。',
'pr:11':r'题图的激励端相差一格，解答图显示上下圈同相和反相的局部模式。径向支路只对反相模式增加电势差，源位置的一格相差则进入傅里叶相位。',
'pr:12':r'题图的浅色立方体棱只是坐标辅助，解答商图把32条真实电阻按对称类合并。图边数字$m$表示电导$m/R$；若写单个代表节点的KCL，还须除以该类的实际节点数。',
'pr:13':r'题图的六面组成同一个网络，解答商图保留16个对称类和全部类间电导。反演成对的电势互补，使图中的14个未知类只需七个独立变量；每边数字都来自实际小边计数。',
'pr:14':r'题图有主端口和桥端口两对不同端子，解答等效图以$A_2,B_2$为桥口。计算$R_*$时关闭的是主端口测试电流源，必须开路，不能套用关闭电压源的短接条件。',
'pr:15':r'题图的第二源输出电流按向上取正，解答曲线用一组参数展示它的过零点。过零时该内阻无电势降，端电压等于第二电动势。',
'pr:16':r'题图的面积与电阻率按相同比例变化，解答图将单位长度与单位体积耗散分别归一。面积乘回功率密度后，等长小段的耗散恰好保持相同。',
'pr:17':r'题图选出一条可变电阻及其所在回路，解答图的附加环流不改变源汇注入。真实电压与无源环流的交叉功为零，留下正的二阶耗散，才可对极小值求参数导数。',
'pr:18':r'题图的完全图可交换所有非激励端，解答图保留直接支路和经过等势中间节点的间接支路。中间节点之间的电阻无电流，删去后每条间接路径为$2R$。',
'pr:19':r'题图每段先串联再并联，解答图从开路和短路两种有限端接方式追踪同一递推。可实现的正极限由两侧夹逼选定，而不是任取二次方程的代数根。',
'pr:20':r'题图的电子浓度向右降低，解答图中电子扩散所带的常规电流向左。内建电场引起同样大小的向右漂移电流，所以开路并不要求电场为零。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):
 if it['file'].endswith('ch16-solutions.tex'):
  m=list(re.finditer(r'\\subsection\*\{练16\.(\d+)\}',texts[B/it['file']][:it['start']]))[-1];return f'pr:{int(m[1]):02}'
 kind,n=it['label'].split('r2ch16:')[1].split(':');return kind+':'+f'{int(n):02}'
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
for q in row['questions']:
 p=B/q['file'];t=texts[p];k=key(q);pos=ge(t,q['start']+len(r'\begin{'+q['kind']+'}'))
 edits[p].append((pos,pos,'\n\\FullSixteenBindNextFigure{full:c16:q:'+k+'}\n'))
 if k in replace:
  i=t.index(replace[k],pos,q['end']);edits[p].append((i,i+len(replace[k]),qfig[k]))
 elif not q['has_figure']:
  assert k in qfig,k
  stop=t.find(r'\begin{solution}',pos,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',pos,q['end'])
  edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for sol in row['solutions']:
 p=B/sol['file'];k=key(sol);assert k in notes
 prefix='\n\\FullSixteenBindNextFigure{full:c16:s:'+k+'}\n'
 if not sol['has_figure']or k=='pr:13':assert k in sfig,k;prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c16:q:'+k+'}与解答图~\\ref{full:c16:s:'+k+'}，'+notes[k]+'\n\n'
 pos=sol['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
 if k=='pr:13':
  t=texts[p];i=t.index(r'\ChSixteenSurfaceReduction',sol['start'],sol['end']);edits[p].append((i,i+len(r'\ChSixteenSurfaceReduction'),''))
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
