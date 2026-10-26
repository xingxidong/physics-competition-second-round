"""Emit a source patch for actual disjoint space curves with known linking."""
from pathlib import Path
import math,re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
p=B/'chapters/ch17-diagrams.tex';old=p.read_text()
start=old.index(r'\newcommand{\ChSeventeenLinking}')
end=old.index(r'\newcommand{\ChSeventeenCanonical}',start)
lines=[r'\newcommand{\ChSeventeenLinking}{%',r'\begin{chseventeenfigure}\begin{tikzpicture}[scale=.85,font=\small]',
r'\draw[thick,DeepBlue](0,1)ellipse(1.5 and .5);\fill(2.4,0)circle(2pt)node[right]{$P$};',
r'\draw[vector](2.4,0)--(-1.3,1.2)node[midway,above]{$\vect R$};\draw(2.4,0)--(1.3,1.2);',
r'\draw[component](-.3,1.5)--(.5,1.5)node[midway,above]{$\dd\vect l\,{}^{\prime}$};\draw[vector](2.4,0)--(2.7,.7)node[right]{$\dd\vect r$};',
r'\node at(.5,-1){立体角的窄带改变};',
r'\begin{scope}[xshift=6cm]\draw[thick,DeepBlue](0,0)circle(.85);\draw[thick,Blue](2,0)circle(.85);\node at(1,-1.5){$L=0$};\end{scope}']
def xyz(t,turns):
 rho=.65+(0 if turns==1 else .1*math.cos(t/2))
 return .65+rho*math.cos(t),0 if turns==1 else .1*math.sin(t/2),-rho*math.sin(t)
def path(points,style):return r'\draw['+style+']plot coordinates{'+''.join(f'({x:.6f},{y:.6f})'for x,y in points)+'};'
for turns,sign,xshift,yshift in[(1,1,10.5,0),(1,-1,6,-3.7),(2,1,10.5,-3.7)]:
 lines+=[f'\\begin{{scope}}[xshift={xshift}cm,yshift={yshift}cm]',f'% Actual curve: x=.65+rho*cos(t), y=.1*sin(t/2) for two turns, z=-rho*sin(t); rho=.65+.1*cos(t/2). Projection X=x,Y=y+.8*z; black circle (.85*cos(u),.85*sin(u),0). Orientation sign={sign}.']
 segments=[]
 for half in range(2*turns):
  pts=[]
  for j in range(61):
   t=(half+j/60)*math.pi;x,y,z=xyz(t,turns);pts.append((x,y+.8*z))
  segments.append((half%2==1,pts))
 for front,pts in segments:
  if not front:lines.append(path(pts,'thick,Blue'))
 lines+=[r'\draw[thick,DeepBlue](0,0)circle(.85);']
 for front,pts in segments:
  if front:lines+=[path(pts,'white,line width=4pt'),path(pts,'thick,Blue')]
 lines+=[r'\draw[component](-.85,0)--(-.83,-.18);']
 t0=.08 if sign==1 else -.08;t1=.3 if sign==1 else -.3
 x0,y0,z0=xyz(t0,turns);x1,y1,z1=xyz(t1,turns)
 lines+=[f'\\draw[component]({x0:.6f},{y0+.8*z0:.6f})--({x1:.6f},{y1+.8*z1:.6f});',f'\\node at(.4,-1.7){{$L={"+"if sign>0 else "-"}{turns}$}};',r'\end{scope}']
lines+=[r'\end{tikzpicture}\bookcaption{立体角构造与环绕数；三幅非零环绕图由互不相交的三维闭曲线投影，跨越处留白区分前后，箭头确定符号。}\end{chseventeenfigure}}','']
new=old[:start]+'\n'.join(lines)+old[end:]
print('*** Begin Patch\n*** Update File: '+str(p))
for l in list(difflib.unified_diff(old.splitlines(),new.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
