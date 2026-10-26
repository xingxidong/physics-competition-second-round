from pathlib import Path
import numpy as np
out=[r'\newcommand{\ChFifteenHarmonics}{%',r'\begin{center}\begin{minipage}{\linewidth}\centering\begin{tikzpicture}[scale=.67]']
for panel in range(4):
 out.append(r'\begin{scope}[xshift='+str(5.3*panel)+'cm]')
 inside=panel>=2;dipole=panel%2
 if inside:out.append(r'\fill[RuleGray](-2.4,-2.4)rectangle(2.4,2.4);\filldraw[fill=white](0,0)circle(1.8);')
 else:out.append(r'\filldraw[fill=RuleGray](0,0)circle(.85);')
 if not dipole:
  for th in np.linspace(0,2*np.pi,12,endpoint=False):
   lo=.15 if inside else .85;hi=1.8 if inside else 2.25
   x1,z1=lo*np.cos(th),lo*np.sin(th);x2,z2=hi*np.cos(th),hi*np.sin(th)
   out.append(fr'\draw[component]({x1:.3f},{z1:.3f})--({x2:.3f},{z2:.3f});')
  if inside:out.append(r'\node[fill=white]at(0,0){$q$};')
 else:
  a=1.8 if inside else .85
  def field(t,v):
   x,z=v;r=np.hypot(x,z)
   if r<.08:r=.08
   # Dipole along +z with positive uniform field. Outside p=a^3, inside p=1.
   p=1. if inside else a**3; uniform=1/a**3 if inside else 1.
   Ex=3*p*x*z/r**5;Ez=uniform+p*(3*z*z/r**5-1/r**3)
   norm=np.hypot(Ex,Ez)
   return [Ex/norm,Ez/norm] if norm>1e-9 else [0,0]
  seeds=[]
  if inside:
   seeds=[(.12*np.sin(th),.12*np.cos(th)) for th in [.04,.07,.10,.13,.16,.20,.25,.32,.40,.55,.80,1.15]]
  else:
   seeds=[(x,-2.3) for x in np.linspace(.2,2.2,7)]+[(a*1.008*np.sin(th),a*1.008*np.cos(th)) for th in [.15,.45,.75,1.1]]
  for seed in seeds:
   pts=[]
   pos=np.array(seed,dtype=float)
   for iteration in range(2200):
    x,z=pos
    r=np.hypot(x,z)
    if abs(x)>2.35 or abs(z)>2.35 or (inside and (r>a+.01 or r<.09)) or (not inside and r<a*.999):break
    pts.append((x,z))
    dt=.005 if inside else .015
    k1=np.array(field(0,pos));k2=np.array(field(0,pos+dt*k1/2));k3=np.array(field(0,pos+dt*k2/2));k4=np.array(field(0,pos+dt*k3));pos+=dt*(k1+2*k2+2*k3+k4)/6
   if len(pts)<4:continue
   variants=[(pts,1),(pts,-1)]
   if inside and np.hypot(*pts[-1])>a-.04:
    lower=[(x,-z) for x,z in reversed(pts)]
    variants += [(lower,1),(lower,-1)]
   for path,sign in variants:
    coords=' '.join(f'({sign*x:.3f},{z:.3f})' for x,z in path[::3])
    out.append(r'\draw[thin,DeepBlue,postaction={decorate},decoration={markings,mark=at position .55 with {\arrow{Latex}}}] plot coordinates {'+coords+'};')
  if inside:out.append(r'\draw[vector](0,-.2)--(0,.2);\node[right,fill=white]at(.15,0){$\vect p$};')
 out.append(r'\node[fill=white]at(0,-2.9){'+('内问题' if inside else '外问题')+fr' $l={dipole}$'+'};')
 out.append(r'\end{scope}')
out += [r'\end{tikzpicture}\bookcaption{球面边界的四种低阶场。外问题分别为单极场与均匀外场中的导体球；内问题分别在腔心放点电荷与偶极子。场线按相应解析场数值积分绘制。}\end{minipage}\end{center}}']
Path(__file__).resolve().parents[2].joinpath('chapters/ch15-harmonic-diagram.tex').write_text('\n'.join(out))
