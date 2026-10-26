"""Print the one-use chapter five binding patch from a fresh inventory."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='05')
qfig=dict(zip(['ex:001','ex:002','ex:003','ex:004','ex:005','pr:002','pr:003','pr:004','pr:005','pr:006'],
 [r'\FullFiveLaunchQ',r'\FullFiveHookeQ',r'\FullFiveRadialQ',r'\FullFiveTransferQ',r'\FullFiveCaptureQ',r'\FullFiveExplosionQ',r'\FullFiveLRLQ',r'\FullFiveDustQ',r'\FullFivePerturbQ',r'\FullFiveDragQ']))
sfig={'pr:001':r'\FullFiveHalleyS'}
notes={
 'ex:001':'题图中初速度与径向垂直；解答椭圆取所问的 $\\lambda^2=3/2$ 分支。起点虽然满足 $\\dot r=0$，仍需径向加速度的符号来区分两种拱点。',
 'ex:002':'初速度沿 $+y$，使运动从长轴正端逆时针开始；解答图中的 $O$ 是椭圆中心，故不能把平方反比力的焦点几何用于本题。',
 'ex:003':'题图的释放位置 $r_0$ 与解答图的中间位置 $r$ 在同一射线上；向内速度为负，而到达表面的时间取正，积分上下限须相应处理。',
 'ex:004':'沿上半个转移椭圆从右侧 $P_1$ 到左侧 $P_2$，局部速度由向上变为向下；解答图的两次增量都沿当地速度方向。',
 'ex:005':'题图中的 $b$ 在无穷远来流线上量取；临界解答图中 $R_*$ 指向实际切点，该处径向速度为零，才可把角动量转成全部切向动能。',
 'pr:001':'题图以 $SP_0$ 为固定极轴，解答速度三角形则把径向分量和切向分量首尾相接；$\\alpha$ 从当前径向量起，$\\psi$ 从近日点方向量起。',
 'pr:002':'题图中相同的速度箭头表示爆炸前后速度连续，解答图只示意 $M=2m$ 的一个质量比；束缚判断使用两星的相对速度，不含剩余质心的平动能。',
 'pr:003':'题图的 $\\uvec e_r,\\uvec e_\\theta$ 随质点转动，$\\vect L$ 垂直纸面；解答图中固定的 $\\vect e$ 与转动径向之间的夹角才是轨道公式中的 $\\theta$。',
 'pr:004':'题图右侧环带给出质量流率，解答图左侧轨迹给出偏折角；轴对称环带中横向动量抵消，累积成阻力的是沿来流的动量变化。',
 'pr:005':'题图的外向线性力削弱圆轨道所需的向心力，解答图的两条近心方向则相隔一径向周期的进动角；进动来自径向与角向频率之差。',
 'pr:006':'题图中阻力与切向速度严格反向；解答图的三条相似椭圆代表缓慢演化的密切轨道，不代表质点沿某条闭合椭圆走完所有阶段。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):return item['label'].split('r2ch05:')[1]
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=q['start'];i=t.index('{',start+len(r'\begin{'+q['kind']+'}'));depth=1;j=i+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullFiveBindNextFigure{full:c05:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}')
 prefix='\n\\FullFiveBindNextFigure{full:c05:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c05:q:'+k+'}与解答图~\\ref{full:c05:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((pos,prefix))
p=B/'chapters/ch05.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch05.tex':
  t=t.replace(r'\input{chapters/ch05-diagrams.tex}',r'\input{chapters/ch05-diagrams.tex}'+'\n'+r'\input{chapters/ch05-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullFiveOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
