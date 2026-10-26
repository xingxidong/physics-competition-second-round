"""Emit editable affine cube stages, including every original rod."""
from pathlib import Path
import numpy as np,itertools
R=Path(__file__).resolve().parent;B=R.parents[1]
coords={'A':(0,0,0),'B':(1,0,0),'C':(1,1,0),'D':(0,1,0),'E':(0,0,1),'F':(1,0,1),'G':(1,1,1),'H':(0,1,1)}
edges=[(a,b)for a,b in itertools.combinations(coords,2)if sum(abs(x-y)for x,y in zip(coords[a],coords[b]))==1]
n=np.ones(3)/np.sqrt(3);ex=np.array([1,-1,0])/np.sqrt(2);ey=np.array([1,1,-2])/np.sqrt(6)
lines=[r'\newcommand{\FullEighteenCubeS}{\FullEighteenFigure{']
for stage,(kp,ka,title)in enumerate([(1,1,'初始立方体'),(0,np.sqrt(3),'最长体对角线'),(np.sqrt(1.5),0,'端点重合')]):
 lines+=[f'\\begin{{scope}}[xshift={stage*4.8}cm]',f'\\node at(0,3){{{title}}};']
 for key,v in coords.items():
  r=np.array(v)-.5;r=kp*(r-np.dot(r,n)*n)+ka*np.dot(r,n)*n
  X=1.6*(r@ex+.25*(r@ey));Y=1.6*(.9*(r@n)+.6*(r@ey))
  lines+=[f'\\coordinate({key})at({X:.7f},{Y:.7f});']
 for a,b in edges:lines+=[f'\\draw[thick]({a})--({b});']
 if stage==1:
  for p,txt,anchor in [('A','A','left'),('B','B,E,D','right'),('F','H,F,C','right'),('G','G','left')]:lines+=[f'\\fill({p})circle(.035)node[{anchor}]{{$'+txt+'$};']
 elif stage==2:
  lines+=[r'\fill(A)circle(.04)node[below left]{$A,G$};']
  for key in 'BCDEFH':lines+=[f'\\fill({key})circle(.035)node[above right]{{$'+key+'$};']
 else:
  for key in coords:
   anchor='above left'if key in'ADFG'else'below right'
   lines+=[f'\\fill({key})circle(.035)node[{anchor}]{{$'+key+'$};']
 vals=[r'$\rho/l=\sqrt{2/3},\quad h/l=1/\sqrt3$',r'$\rho/l=0,\quad h/l=1$',r'$\rho/l=1,\quad h/l=0$'][stage]
 lines+=[f'\\node at(0,-3){{{vals}}};',r'\end{scope}']
lines+=[r'}{同一个八节点、十二杆网络的真实线性形变投影；终态有重合的杆或节点，电路身份仍分别保留}}',r'\renewcommand{\ChEighteenCubeReduction}{\FullEighteenCubeS}','']
p=B/'chapters/ch18-cube-stages.tex'
print('*** Begin Patch\n*** Add File: '+str(p))
for l in lines:print('+'+l)
print('*** End Patch')
