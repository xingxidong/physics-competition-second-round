"""Print a one-use patch, based on a freshly generated inventory."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='04')
qfig={'ex:001':r'\FullFourCylinderQ','ex:002':r'\FullFourDrivenQ{\omega_0}{初始位移和速度均为零，$t=0$ 开始驱动}',
 'ex:003':r'\FullFourTwoMassQ','ex:004':r'\FullFourAsymmetricQ','ex:005':r'\FullFourPacketQ',
 'pr:007':r'\FullFourPhaseQ','pr:009':r'\FullFourPeaksQ','pr:010':r'\FullFourDrivenQ{\omega}{固定阻尼比：$\beta/\omega_0=1/2$}',
 'pr:013':r'\FullFourDiatomicQ','pr:014':r'\FullFourPendulumQ'}
sfig={'pr:001':r'\FullFourRopeS','pr:002':r'\FullFourGovernorS','pr:003':r'\FullFourChainS','pr:006':r'\FullFourExpansionS',
 'pr:008':r'\FullFourDryS','pr:009':r'\FullFourPeakEnergyS','pr:010':r'\FullFourResonanceS',
 'pr:011':r'\FullFourUnequalS','pr:013':r'\FullFourDiatomicS','pr:014':r'\FullFourPendulumS'}
notes={
 'ex:001':'弹簧的合力通过圆心，图中的地面静摩擦提供自转力矩，因此动能必须同时计入平动和转动。',
 'ex:002':'解答曲线由零初态建立；暂态与稳态在起点抵消速度，不能把稳态振幅直接当成释放后的包络。',
 'ex:003':'两个位移均向右为正，中间弹簧的相对伸长是 $x_2-x_1$；同向模和反向模必须分别投影初值。',
 'ex:004':'势阱左、右陡缓不同，位移修正中的常量项描述时间平均位置，不能把它与静态平衡点混同。',
 'ex:005':'色散图在中心波数处的原点连线和切线分别给出相速度与群速度；先由链的差分方程确定这条曲线。',
 'pr:001':'三条时刻线分别是松绳、左块停住和首次碰撞；速度连续，但各段加速度随约束状态改变。',
 'pr:002':'两条有效势在同一 $h_0$ 处极小，固定角动量时曲率更大；几何惯性系数仍须由球的径向和竖直速度共同计算。',
 'pr:003':'曲线的半幅点由 $1/(1+\\tau)$ 给出；衰减系数须从链环并入和停止的实际能量损失导出。',
 'pr:004':'支持力曲线的第二个极大发生于 $3\\pi/\\Omega$，第二个极小在 $4\\pi/\\Omega$，只有后一个时刻才使用落地条件。',
 'pr:005':'面内箭头对应一个内部形变，三个出纸面的标记对应伞形模；整体转动的三个零模还要另行计数。',
 'pr:006':'$x,y$ 的零点都在平衡点，图中两箭头先表示线性回复力；由准确长度展开所得的 $x^2y$ 项才负责两方向的能量交换。',
 'pr:007':'状态沿相圆顺时针运行，初态在右上象限；到达左下目标状态前先经过右侧转折点。',
 'pr:008':'浅色静摩擦带只在速度为零时用于判停；四个半周期的转折位置决定总路程和耗能。',
 'pr:009':'两个正侧峰都位于速度零轴，故峰值机械能只由弹性势能决定；两峰之间的瞬时能量仍随相位变化。',
 'pr:010':'左图位移峰在 $u=1/\\sqrt2$，右图功率峰在 $u=1$；右图半高点之间的横向距离才是所求功率带宽。',
 'pr:011':'反相模中轻球的角振幅为重球的两倍且方向相反；以 $m,2m$ 加权以后，两模才正交。',
 'pr:012':'三行箭头分别表示三个相对振幅向量，固定端是零位移边界；中间质点的初态只激发两种对称模。',
 'pr:013':'两条曲线在区边分别终止于声学带顶和光学带底，浅色区为禁带；声速则由区中心声学支的斜率求出。',
 'pr:014':'能量线与势能曲线相交处速度为零，正是原周期积分的奇性端点；换元要同时处理分子和分母。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):return item['label'].split('r2ch04:')[1]
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=q['start'];i=t.index('{',start+len(r'\begin{'+q['kind']+'}'));depth=1;j=i+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullFourBindNextFigure{full:c04:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}')
 prefix='\n\\FullFourBindNextFigure{full:c04:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c04:q:'+k+'}与解答图~\\ref{full:c04:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((pos,prefix))
p=B/'chapters/ch04.tex';texts[p]=p.read_text();edits[p]=[]
new={}
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch04.tex':
  t=t.replace(r'\input{chapters/ch04-examples.tex}',r'\input{chapters/ch04-examples.tex}'+'\n'+r'\input{chapters/ch04-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullFourOriginalCaption\n'
 new[p]=t
print('*** Begin Patch')
for p,t in new.items():
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:
  print('@@'if line.startswith('@@')else line)
print('*** End Patch')
