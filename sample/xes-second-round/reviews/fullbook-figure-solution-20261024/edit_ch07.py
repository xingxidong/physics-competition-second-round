"""Print the one-use chapter seven binding patch from a fresh inventory."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='07')
qfig={
 'ex:001':r'\FullSevenTaperQ','ex:002':r'\FullSevenPulseQ','ex:003':r'\FullSevenInterfaceQ',
 'ex:004':r'\FullSevenRodQ','ex:005':r'\FullSevenPipeQ','ex:006':r'\FullSevenEchoQ',
 'pr:003':r'\FullSevenRadialQ','pr:007':r'\FullSevenMaterialQ','pr:009':r'\FullSevenModesQ','pr:011':r'\FullSevenChainQ','pr:012':r'\FullSevenFrequencyQ'}
sfig={
 'ex:002':r'\FullSevenPulseS','ex:003':r'\FullSevenInterfaceS','ex:005':r'\FullSevenPipeS','ex:006':r'\FullSevenEchoS',
 'pr:001':r'\FullSevenRopeS','pr:002':r'\FullSevenPointS','pr:004':r'\FullSevenSonometerS','pr:006':r'\FullSevenDoorS',
 'pr:007':r'\FullSevenMaterialS','pr:008':r'\FullSevenReflectionS','pr:009':r'\FullSevenModesS','pr:010':r'\FullSevenTubeS','pr:011':r'\FullSevenChainS','pr:012':r'\FullSevenFrequencyS'}
notes={
 'ex:001':'题图直接画出截面积随材料坐标的变化，解答图再从杆内截取微段；同一个轴向内力作用于不同截面，故应变须按 $1/S(x)$ 逐点积分。',
 'ex:002':'题图只给一个静止鼓包，解答上图的两包由这一初值演化而来；下图的非零初速度则属于单向原振幅波的另一种初态，不能混用两者的能量。',
 'ex:003':'题图中的入射方向固定，解答图由同一个时间相位计算两侧总弦形；位移和横向力连续同时决定反射的负号与两侧波长之比。',
 'ex:004':'题图的端质量可以沿棒轴移动，解答图的端位移必须与质量位移相同；它的惯性由棒端应力提供，不能把右端同时当作自由端。',
 'ex:005':'题图的左闭右开边界在解答的两行中分别作用于位移和声压；压强来自空间导数，因此两种变量的节腹位置互换。',
 'ex:006':'题图中的反射面向右远离，解答图比较它两次向左发射的波前；旧波前与新发射位置分离得更快，返回波长包含 $c+V$。',
 'pr:001':'题图中的 $X$ 给材料点编号，解答两条曲线都沿同一个原长坐标绘制；外端张力为零对应 $r^{\\prime}(L_0)=1$，实际半径却是所求伸长后的 $L$。',
 'pr:002':'题图只定义三个传播方向，解答图才画同一时刻的真实弦形；质点两侧位移相同而斜率不同，二者之差进入横向合力。',
 'pr:003':'题图的完整圆环包含不同周长的内、外边界，解答图只在波源外的远场显示包络；对环带列力保留 $1/r$ 项，才能判断这一包络的误差。',
 'pr:004':'题图的音叉端需要另定驱动模型，解答两列曲线用相同波腹数比较两种端点；它们分别产生整数谱和奇数谱，而非同一个谱的单位换算。',
 'pr:005':'题图中的向下 $y$ 坐标与解答状态图保持一致；另一个受力图~\\ref{r2ch07:fig:acrobat-forces}取不可伸长分支末态，两侧等张力合成后由重力和水平控制力平衡。',
 'pr:006':'题图的表面材料线记录相对扭转，解答左图记录它达到阈值后的重置；右图的底面环带既有面积因子又有力臂，必须对半径积分。',
 'pr:007':'题图中两种侧向条件使同一轴向形变对应不同应力，解答图的两条斜率正是这两种纵向刚度；波速用各自刚度除以同一个密度后开平方。',
 'pr:008':'题图的末端没有向右透射通道，解答相位曲线却仍随频率改变；在 $D=0$ 处等效为自由端，指的是弦端横向力为零的动态边界。',
 'pr:009':'题图两行分别是位移与速度初值，解答曲线则是各自模式的位移系数；第二系数经过零值时仍有非零斜率，所以该模式的动能并未消失。',
 'pr:010':'题图的面积突变约束声压与体积流率，解答图把声压符号、传播方向和有向流率分别标清；反射声压为负，恰好使其流率振幅沿正方向。',
 'pr:011':'题图的每根弹簧只比较相邻位移，解答图在 $ka=\\pi/2$ 处同时作割线与切线；两种斜率分别给相速度与群速度，使用同一组坐标单位。',
 'pr:012':'题图两次声源速率相同且方向相反，解答图显示对称的是频率的倒数；倒数中点给出 $1/f_s$，再取倒数才得到所求自身频率。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):return item['label'].split('r2ch07:')[1]
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=q['start'];i=t.index('{',start+len(r'\begin{'+q['kind']+'}'));depth=1;j=i+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullSevenBindNextFigure{full:c07:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}')
 prefix='\n\\FullSevenBindNextFigure{full:c07:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c07:q:'+k+'}与解答图~\\ref{full:c07:s:'+k+'}，'+notes[k]+'\n\n'
 edits[p].append((pos,prefix))
p=B/'chapters/ch07.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch07.tex':
  t=t.replace(r'\input{chapters/ch07-extra-diagrams.tex}',r'\input{chapters/ch07-extra-diagrams.tex}'+'\n'+r'\input{chapters/ch07-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullSevenOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')


