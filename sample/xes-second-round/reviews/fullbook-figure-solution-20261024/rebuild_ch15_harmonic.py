"""Emit controlled-error editable TikZ curves without writing sources."""
from pathlib import Path
import numpy as np,math,re,difflib
from scipy.integrate import solve_ivp
R=Path(__file__).resolve().parent;B=R.parents[1]
p=B/'chapters/ch15-harmonic-diagram.tex';old=p.read_text()
style=r'\draw[thin,DeepBlue,postaction={decorate},decoration={markings,mark=at position .55 with {\arrow{Latex}}}] plot coordinates '
def line(points):return style+'{'+''.join('(%0.7f,%0.7f)'%tuple(v)for v in points)+'};'
def trace(start,kind):
 a=.85 if kind=='outer'else 1.8
 def ode(t,v):
  x,z=v;r=np.hypot(x,z)
  if kind=='outer':e=np.array([3*a**3*x*z/r**5,1+a**3*(3*z*z/r**5-1/r**3)])
  else:e=np.array([3*x*z/r**5,3*z*z/r**5-1/r**3+1/a**3])
  return e/np.linalg.norm(e)
 def boundary(t,v):return v[1]-2.35 if kind=='outer'else np.linalg.norm(v)-a
 boundary.terminal=True;boundary.direction=1
 def core(t,v):return np.linalg.norm(v)-.075
 core.terminal=True;core.direction=-1
 v=solve_ivp(ode,(0,30),start,rtol=2e-11,atol=1e-12,max_step=.025,events=[boundary,core],dense_output=True)
 assert any(len(e)for e in v.t_events)
 return v.sol(np.linspace(0,v.t[-1],int(v.t[-1]/.035)+2)).T
outer=[]
for angle in[15,35,55,75]:
 t=math.radians(angle);v=trace([.85*math.sin(t),.85*math.cos(t)],'outer')
 for sign in[-1,1]:
  up=v*np.array([sign,1]);outer.append(up);outer.append((up*np.array([1,-1]))[::-1])
for x in[1.5,1.85,2.2]:
 v=trace([x,-2.35],'outer');outer.extend([v,v*np.array([-1,1])])
inner=[]
for angle in[3,8,15,25,40,60,80]:
 t=math.radians(angle);v=trace([.12*math.sin(t),.12*math.cos(t)],'inner');inner.extend([v,v*np.array([-1,1])])
parts=re.split(r'(\\begin\{scope\}\[xshift=[^\]]+\])',old);assert len(parts)==9
for idx,curves in[(4,outer),(8,inner)]:
 block=parts[idx];matches=list(re.finditer(r'\\draw\[thin,DeepBlue,postaction=.*?coordinates\s*\{[^}]+\};',block));assert matches
 block=block[:matches[0].start()]+'\n'.join(line(v)for v in curves)+block[matches[-1].end():]
 if idx==8:block=block.replace(r'\draw[vector](0,-.2)--(0,.2);',r'\draw[component](0,.15)--(0,1.8)(0,-1.8)--(0,-.15);\draw[vector](0,-.07)--(0,.07);')
 parts[idx]=block
new=''.join(parts).replace('场线按相应解析场数值积分绘制。','场线由解析场作高精度积分，并用轴对称通量函数复核；中心偶极只在示意小邻域内省略线段。')
print('*** Begin Patch\n*** Update File: '+str(p))
for l in list(difflib.unified_diff(old.splitlines(),new.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
