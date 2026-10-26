"""One-use source patch emitter: bind all 34 pairs and correct diagram geometry."""
from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1];C=B/'chapters';texts={};changed={}
def get(name):
 p=C/name;texts.setdefault(p,p.read_text());return p,texts[p]
def rep(t,a,b):
 assert a in t,a
 return t.replace(a,b)
p,t=get('ch21-diagrams.tex')
t=rep(t,'4/3/{X射线},7/2.5/{紫外},10/4/{红外}', '4/3/{X射线},7/2.579784/{紫外},9.875061/4.124939/{红外}')
t=rep(t,r'\draw[fill=DeepBlue](9.45,.2)rectangle(9.8,.75);\draw[guide](9.45,.18)--(5,-1.0)(9.8,.18)--(17,-1.0);',r'\draw[fill=DeepBlue](9.579784,.2)rectangle(9.875061,.75);\draw[guide](9.579784,.18)--(5,-1.0)(9.875061,.18)--(17,-1.0);')
t=rep(t,r'\foreach \x/\c in {5/violet,7/blue,9/green,11/yellow,13/orange,15/red}\fill[\c!75](\x,-1.5)rectangle(\x+2,-1.0);',r'\foreach \l/\r/\c in {380/450/violet,450/495/blue,495/570/green,570/590/yellow,590/620/orange,620/750/red}\fill[\c!75]({5+12*(\l-380)/370},-1.5)rectangle({5+12*(\r-380)/370},-1.0);')
t=rep(t,r'\foreach \x/\s in {5/380,7/450,9/495,11/570,13/590,15/620,17/750}\node[below]at(\x,-1.52){\s};',r'\foreach \l in {380,450,495,570,590,620,750}\node[below]at({5+12*(\l-380)/370},-1.52){\l};')
t=rep(t,r'\draw[curve](0,.6)--(3.5,1.7);',r'\draw[curve,domain=0:3.5]plot(\x,{.6+.3*\x});')
t=rep(t,r'\draw[guide](0,0)--(.3,.65)node[midway,right]{$r$};',r'\draw[guide](0,0)--(120:{.64/(1+.6*cos(120))})node[midway,left]{$r$};')
t=rep(t,r'\draw[guide](0,0)--(1,1)node[midway,above]{$r$};\node at(-.2,1.5){$\psi=\text{常数}$};',r'\coordinate(SP)at(240:{.25*exp(.004*240)});\draw[guide](0,0)--(SP)node[midway,left]{$r$};\draw[guide](SP)--++(240:.7);\draw[component](SP)--++({240+atan(pi/.72)}:.6);\draw($(SP)+(240:.3)$)arc(240:{240+atan(pi/.72)}:.3);\node at($(SP)+(280:.6)$){$\psi$};\node at(-.2,1.5){$\psi=\text{常数}$};')
t=rep(t,r'\coordinate(P)at(.333,0);',r'\coordinate(P)at({1/3},0);')
t=rep(t,r'\draw[guide](1,0)--(1,.625);\node[below]at(1,0){$1/\kappa$};',r'\node[left]at(0,1.7){$1$};\draw[guide](1,0)--(1,{1.7/exp(1)});\node[below]at(1,0){$1/\kappa$};')
changed[p]=t
notes_ex=[
'固定的是$A,B$，界面交点$P$仍可沿水平方向移动。',
'入射、反射和折射各有自己的$p$基矢，功率须比较同一界面的法向能流。',
'玻璃、水、空气依次排列，第一界面存在传播支路并不能保证第二界面也存在。',
'顶角约束把两个内部角联系为$r_1+r_2=A$，真正的最小值还需凸性检验。',
'初始切向沿$+x$，所以不变量$p$恰等于原点折射率$n_0$。',
'初始高度$b$改变当地折射率，也就改变同一介质中每条光线的$p$。',
'所测间距沿界面，因此相位导数要对切向波数求取。',
'两个端点始终在轴上，变化函数在端点为零，内部却可以任意小幅偏离。',
'中心$O$是Kepler椭圆的焦点，径向转向点需同时满足原介质的有效区域。',
'地面不能穿越，极限光线应在发射点处水平相切。']
notes_pr=[
r'波面法向由相位梯度给出，图中的$\vect k$不代表电场振动方向。',
'正入射的两条传播方向共线反向，反射$p$基矢也随之反向。',
'交换入射介质以后，临界比值也必须交换。',
'同一反射光只旋转检偏方向，自然光的两个正交分量应分别投影功率。',
'切向波数保持实数，法向波数的虚部符号由远处衰减决定。',
'仰角从水平量起，水平切向分量$nt_x$不变。',
'镜面只占粗线段，反射点必须落在给定有限区间内。',
'介质沿$y$不变，但上表面的切向为$x$，两个匹配方向不能混用。',
'两交点均可沿各自平界面移动，三段光路共享同一个$p$。',
'出射方向来自两次折射和一次内反射，需先将三个偏转角相加。',
'第一表面后还有第二表面，各次出射保持共线而按时间区分。',
'每种波长都重新调到对称透射，入射角随最小值的位置改变。',
'局部光路切向为圆周方向，折射率梯度沿径向，全部梯度参与弯曲。',
'两张照片只改变检偏器方向，背景与背面反射已由题设排除。',
'两个非零分量分别比较模与相位，整体相位不决定椭圆分量幅值比。',
r'轨迹只访问$y\ge0$，但给定介质仅依赖$y$，可将沿轨迹的约束扩展至同高度各点。',
'上升、转向、返回属于同一平滑光路，平方方程还需恢复切向的符号。',
'端面法线沿轴，侧壁法线垂直轴，两处角度互余。',
'两表面平行而传播介质互换，所以第二面的内入射角应代入逆向布儒斯特条件。',
'径向与切向分量共同确定光线方向，转动不变量$J$保持不变。',
'各光线在球面处$n=1$连续，球外直线段也属于从共同波面起算的光程。',
'发射点在边界球面，向内圆弧经立体投影对应辅助球面的大圆半周。',
'三层均须满足场边界条件，几何全反射尚未选择芯内的横向模式。',
'两个圆偏振定义在不同横截面，必须先还原到同一空间坐标。']
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
for name in['ch21-examples.tex','ch21-practice.tex','ch21-solutions.tex']:
 p,t=get(name);edits=[];typ='ex'if'examples'in name else'pr'
 for n,m in enumerate(re.finditer(r'\\begin\{(?:examplebox|practicebox)\}',t),1):
  pos=ge(t,m.end());edits.append((pos,'\n\\FullTwentyOneBindNextFigure{full:c21:q:'+f'{typ}:{n:02}'+'}\n'))
 for n,m in enumerate(re.finditer(r'\\begin\{solution\}',t),1):
  note=(notes_ex if typ=='ex'else notes_pr)[n-1]
  text='\n\\FullTwentyOneBindNextFigure{full:c21:s:'+f'{typ}:{n:02}'+'}\n题设图~\\ref{full:c21:q:'+f'{typ}:{n:02}'+'}中，'+note+'\n'
  edits.append((m.end(),text))
 for pos,v in sorted(edits,reverse=True):t=t[:pos]+v+t[pos:]
 if name=='ch21-examples.tex':
  t=rep(t,r'\OCLayers{$n_1=1.5,n_2=4/3,n_3=1$\\$\theta_1=45^\circ$；界面平行}{2}',r'\FullTwentyOneLayersQ')
 if name=='ch21-practice.tex':
  t=rep(t,r'\OCInterface{1}{1.5}{0}{0}{第一表面后还有第二平行表面\\各次返回的功率相加，非振幅相加}{0}',r'\FullTwentyOneNormalSlabQ')
 changed[p]=t
print('*** Begin Patch')
for p,t in changed.items():
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
