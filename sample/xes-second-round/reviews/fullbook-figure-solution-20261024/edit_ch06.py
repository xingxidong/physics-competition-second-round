"""Print the one-use chapter six binding patch from a fresh inventory."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='06')
qfig={
 'ex:001':r'\FullSixRodQ','ex:002':r'\FullSixSlopeQ{下滚方向}','ex:003':r'\FullSixSpoolQ',
 'ex:004':r'\FullSixEmbeddingQ','ex:005':r'\FullSixPrincipalQ','ex:006':r'\FullSixGyroQ',
 'pr:001':r'\FullSixTideQ','pr:002':r'\FullSixPoleQ','pr:005':r'\FullSixBilliardQ',
 'pr:007':r'\FullSixPulleyQ','pr:008':r'\FullSixUnwindQ','pr:009':r'\FullSixSlideQ','pr:010':r'\FullSixPlateQ'}
sfig={'pr:003':r'\FullSixTopS','pr:004':r'\FullSixCoinS','pr:006':r'\FullSixEllipseS'}
notes={
 'ex:001':'题图中 $C$ 是均匀杆中点，$O$ 到 $C$ 的偏置为 $d$；解答图中 $P$ 与 $J_O$ 是碰撞阶段的冲量，重力则决定碰撞前所问的小振动回复力矩。',
 'ex:002':'题图中的高度差 $h$ 用于能量关系；解答图中接触摩擦向斜面上方，对质心的力矩使滚动角速度增大，两个作用必须同时计入。',
 'ex:003':'两图中拉力都从内轴下侧的切点作用，力臂是 $r$；地面摩擦的力臂为 $R$，所以不能用拉力的水平分量单独判断滚动方向。',
 'ex:004':'题图中的球先撞到 $B$，解答图再标出摆起角；碰撞时固定铰链消去关于 $O$ 的外角冲量，碰后上升阶段才使用机械能守恒。',
 'ex:005':'题图把三种主轴初态分开，解答图放大中间轴附近的两个横向分量；稳定性由这两个分量耦合后的二阶方程决定。',
 'ex:006':'题图标的是沿对称轴的总角速度投影，解答图标的是绕竖直轴的进动；两者共同构成真实角速度，不能直接相加它们的大小。',
 'pr:001':'题图中圆轨道半径 $r$ 以地球为中心，解答图中的两项相反力矩表示内部交换；月球圆轨道的角动量与能量必须随 $r$ 一起改变。',
 'pr:002':'题图标出两个时刻的几何瞬心位置，解答图把位置迁移速度与刚体在该位置的零速度分别标示；动力学运输项使用前者。',
 'pr:003':'题图给出 $OC$ 与竖直轴的几何，解答矢量三角形中的负 $y$ 分量与正 $z$ 分量合成竖直角速度；两个主惯量要先从 $C$ 平移到 $O$。',
 'pr:004':'题图区分硬币半径与质心轨道半径，解答侧视图取切向入纸面；接触力矩改变角动量方向，不能只把向心合力与重力合成为一条沿硬币面的线。',
 'pr:005':'题图允许任意角速度方向，解答图把质心速度与接触处转动速度相加得到 $\\vect u$；摩擦与 $\\vect u$ 反向，通常不与 $\\vect v$ 反向。',
 'pr:006':'题图的 $F$ 是质心而 $O$ 是几何中心，解答图中三种 $QF$ 距离分别进入瞬心惯量；水平构形的斜边 $A$ 与竖直高度 $B$ 必须区别。',
 'pr:007':'题图中绳与轮无滑动，解答图的两侧张力差提供轮的角加速度；同一绳速同时决定两重物平动动能和滑轮转动动能。',
 'pr:008':'题图中的线端固定，解答图中的张力沿竖直切线作用；张力对平动和自转的功率相消，内轴半径 $r$ 才是解绕约束的半径。',
 'pr:009':'题图从零初转速出发，解答图画的是接触滑动速度 $u=v-a\\omega$；只有实线分支在有限时间到达零，不能把质心减速等同于停止滑动。',
 'pr:010':'题图的新轴相对板边旋转 $45^\\circ$，解答图中角动量偏向 $y$ 主轴；这个偏离由新矩阵的非对角元产生，恒速转动时轴承必须提供转向力矩。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):return item['label'].split('r2ch06:')[1]
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=q['start'];i=t.index('{',start+len(r'\begin{'+q['kind']+'}'));depth=1;j=i+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullSixBindNextFigure{full:c06:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}')
 prefix='\n\\FullSixBindNextFigure{full:c06:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c06:q:'+k+'}与解答图~\\ref{full:c06:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((pos,prefix))
p=B/'chapters/ch06.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch06.tex':
  t=t.replace(r'\input{chapters/ch06-diagrams.tex}',r'\input{chapters/ch06-diagrams.tex}'+'\n'+r'\input{chapters/ch06-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullSixOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')

