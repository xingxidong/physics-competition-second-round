"""One-use fresh-inventory placement; emits an apply_patch patch."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='17')
F='\\FullSeventeen'
qfig={f'ex:{i:02}':F+s for i,s in {2:'LoopQ',5:'BarrierQ',6:'MagQ',7:'DipoleQ',8:'InductanceQ'}.items()}
qfig.update({'pr:'+k:F+s for k,s in {'wire':'WireQ','quasi':'QuasiQ','rotating':'RotatingQ','nonuniform':'NonuniformQ','cavity':'CavityQ','loops':'LoopsQ'}.items()})
sfig={'pr:'+k:F+s for k,s in {'skew':'SkewS','wire':'WireS','quasi':'QuasiS','sphere':'BoundaryS','coax':'CoaxS','grav':'GravS','helmholtz':'HelmholtzS','arc':'ArcS','split':'SplitS','rotating':'RotatingS','nonuniform':'NonuniformS','loops':'LoopsS','gap':'GapS'}.items()}
notes={
'ex:01':'图中两角都从过$P$的垂线量起，积分中的$a$因此是同一个垂距；有向线元沿$+x$，其叉乘才给出统一的$+z$方向。',
'ex:02':'题图给定$z=R$的近轴截面，解答图将$B_r$和$B_z$分别投影到径向与轴向。径向展开系数由散度约束确定，轴向二阶系数还要用无源区旋度约束。',
'ex:03':'公共区的同一点$P$具有两条不同的径向位移$\\vect r_1,\\vect r_2$；它们之差是两轴心的位移，反向电流使场点位置在叠加中消失。',
'ex:04':'题图的两个薄导体限定场区$a<r<b$，解答图中的径向$E_r$和环向$B_\\varphi$分别进入高斯柱与安培圆。它们的平方再乘同一环带面积，得到每单位长度的储能。',
'ex:05':'入口位于$y=0$，题图尚未指定偏转；解答轨道对应$q>0$，向纸内的磁场使初始向上的速度逐步向左转，最深点处$v_y=0$。',
'ex:06':'侧面的径向外法线与轴向磁化相叉乘，给出解答图中的环向束缚电流。求场时需用这个表面源和远处条件，内部体旋度为零并不能排除磁场。',
'ex:07':'题图分别给出平移几何与转动夹角，解答势能曲线把$\\theta=0,\\pi$的两个平衡点区分开。平移力来自轴向梯度，转动力矩来自角度导数，两者不能混用。',
'ex:08':'题图中可动部件改变$L(x)$，解答过程图显示恒流时电源输入如何分为场能与机械功。恒磁链时改用无源过程，因而必须在各自约束下求导。',
'pr:skew':'题图按$A\\to B\\to D\\to C\\to A$闭合，解答图把每段贡献分别标出。两斜边的$z$分量相消，两个轴向投影则按同一$-x,+y$方向相加。',
'pr:wire':'题图把轴向电流与侧面旋转电荷分开，解答曲线也分别归一。轴向电流在柱内逐渐被安培圆包围，环向面电流则在侧面给轴向磁场一个跳变。',
'pr:quasi':'题图给色散和电场初始动量，解答图中的$\\vect p$与$\\vect v$始终同向。磁场只改变动量方向，电场只改变$p_x$，两种几何分别确定圆周半径与切线斜率。',
'pr:sphere':'题图的均匀远场提供$\\cos\\theta$角依赖，解答局部图把球面法向与切向分开。场强切向连续与磁感应强度法向连续分别给出一条独立系数方程。',
'pr:coax':'题图限定粒子在$a<r<b$内，解答有效势曲线使用题给螺旋轨道的实际参数。其横向极小值是在固定$\\ell,P_z$下得到，允许各速度分量随径向扰动一起改变。',
'pr:grav':'题图的赤道位矢垂直$\\vect S$，解答受力图以顺行为例标明引力与给定引磁项的方向。逆行时保留$\\Omega$的负号重新代入同一径向方程。',
'pr:helmholtz':'题图中两线圈关于$z=0$对称，解答曲线直接用完整轴线场作比较。对称先消去奇阶项，再选择间距消去二阶项，留下的四阶项决定中心附近的误差。',
'pr:arc':'题图的两直线均沿圆心半径，解答图把圆弧单独着色。直线电流元的位矢与线元平行，圆弧各元的场则统一向纸内，只有后者进入非零积分。',
'pr:split':'题图的$P,Q$是共同端点，解答图中两支电流分别沿相反绕向走到$Q$。两弧电阻与角长成正比，相同端电压使电流乘角长相等。',
'pr:rotating':'题图的纬圈半径为$a\\sin\\theta$，解答图把宽$a\\dd\\theta$的纬带抽出作为小电流环。电流与环面积相乘后得到$\\sin^3\\theta$权重，不能用赤道面积代表所有纬带。',
'pr:nonuniform':'题图中的磁化随$r^2$增长，解答曲线取$C>0$展示体电流与表面电流的相反方向。两类源共同决定内场的空间变化及侧面跳变。',
'pr:cavity':'题图规定远处介质中的$H_0$，解答图把腔内均匀场记为$h$。两区域的磁导率对调后，法向$B$连续方程中的系数也必须随之对调。',
'pr:loops':'题图的距离远大于线圈尺寸，解答图将两条完整回路的力同时标出。同向磁矩的力相向，场能之外维持电流的电源功决定正确的机械势能。',
'pr:gap':'题图中的窄隙与磁芯携带相同磁通，解答图把两段磁阻串联展开。每段的磁势降与能量均按各自长度和磁导率计算，不能只按长度判断气隙的作用。'}
texts={};edits={};keys={}
for kind in ['questions','solutions']:
 ex=0
 for x in row[kind]:
  p=B/x['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
  if x['file'].endswith('ch17-examples.tex'):ex+=1;k=f'ex:{ex:02}'
  else:k=x['label'].split('r2ch17:')[1]
  keys[(kind,x['file'],x['start'])]=k
def endgroup(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
for q in row['questions']:
 p=B/q['file'];t=texts[p];k=keys[('questions',q['file'],q['start'])];pos=endgroup(t,q['start']+len(r'\begin{'+q['kind']+'}'))
 prefix='\n\\FullSeventeenBindNextFigure{full:c17:q:'+k+'}\n'
 if k.startswith('ex:'):prefix+='\\label{r2ch17:'+k+'}\n'
 edits[p].append((pos,pos,prefix))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',pos,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',pos,q['end'])
  assert k in qfig,k;edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for sol in row['solutions']:
 p=B/sol['file'];k=keys[('solutions',sol['file'],sol['start'])]
 prefix='\n\\FullSeventeenBindNextFigure{full:c17:s:'+k+'}\n'
 if not sol['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c17:q:'+k+'}与解答图~\\ref{full:c17:s:'+k+'}，'+notes[k]+'\n\n'
 pos=sol['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,s in sorted(edits[p],key=lambda e:(e[0],e[1]),reverse=True):t=t[:a]+s+t[b:]
 # Old inline figures: labels belong inside the caption paragraph.
 t=re.sub(r'(\\bookcaption\{[^\n]+)(\}\s*\n\\label\{([^}]+)\})',lambda m:m[1]+r'\label{'+m[3]+'}}',t)
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
