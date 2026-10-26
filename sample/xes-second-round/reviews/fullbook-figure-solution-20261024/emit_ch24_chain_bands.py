"""One-use editable TikZ coordinates for the two N=2020 half-height passbands."""
from pathlib import Path
import math
R=Path(__file__).resolve().parent;B=R.parents[1]
target=B/'chapters/ch24-review-band-data.tex'
epsilon=math.acos(2**(-1/4038))/math.pi
lines=[r'% Numerical coordinates of the exact normalized equal-path discrete model.',
 r'\newcommand{\IPbandsComputed}{\begin{tikzpicture}[font=\scriptsize]']
for j,(m,left,right)in enumerate([(4,398,402),(3,530,537)]):
 center=1600/m;lo=1600/(m+epsilon);hi=1600/(m-epsilon)
 options=r'width=6.3cm,height=4.9cm,xlabel={$\lambda/\mathrm{nm}$},ymin=0,ymax=1.12,scaled x ticks=false'
 options+=f',xmin={left},xmax={right},xtick={{{lo:.10f},{center:.10f},{hi:.10f}}}'
 options+=r',xticklabels={'+f'{lo:.2f},{center:.2f},{hi:.2f}'+'}'
 options+=r',title={$m='+str(m)+'$}'
 if j==0:options+=r',ylabel={$I(O)/I_{\max}$}'
 else:options+=r',at={(6.7cm,0)},anchor=south west'
 lines.append(r'\begin{axis}['+options+']')
 coords=[]
 for k in range(801):
  x=left+(right-left)*k/800;c=abs(math.cos(math.pi*1600/x));y=math.exp(4038*math.log(c))if c else 0
  coords.append(f'({x:.10f},{y:.12g})')
 # Insert the exact line center and half-height abscissae into the sampled curve.
 for x,y in [(center,1),(lo,.5),(hi,.5)]:coords.append(f'({x:.10f},{y:.12g})')
 coords.sort(key=lambda q:float(q[1:q.index(',')]))
 lines.append(r'\addplot[DeepBlue,thick]coordinates{')
 lines.extend(''.join(coords[k:k+5])for k in range(0,len(coords),5));lines.append('};')
 lines.append(r'\addplot[TextGray,dashed,domain='+str(left)+':'+str(right)+r']{.5};')
 for x in [lo,hi]:
  lines.append(r'\draw[TextGray,dotted](axis cs:'+f'{x:.10f}'+r',0)--(axis cs:'+f'{x:.10f}'+r',.5);')
  lines.append(r'\fill[DeepBlue](axis cs:'+f'{x:.10f}'+r',.5)circle(1.2pt);')
 lines.append(r'\end{axis}')
lines.append(r'\end{tikzpicture}}')
print('*** Begin Patch\n*** Add File: '+str(target))
for line in lines:print('+'+line)
print('*** End Patch')
