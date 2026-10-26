"""Emit quotient TikZ graphs by counting actual resistor edges."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,combinations
import difflib
R=Path(__file__).resolve().parent;B=R.parents[1];p=B/'chapters/ch16-review-figures.tex';old=p.read_text()
def agg(vertices,edges,key):
 out=Counter()
 for a,b in edges:
  u,v=key(a),key(b)
  if u!=v:out[tuple(sorted([u,v]))]+=1
 return out
def macro(name,coords,labels,edges,caption,note):
 lines=['\\newcommand{\\'+name+'}{\\FullSixteenFigure{']
 keys=list(coords);idx={k:i for i,k in enumerate(keys)}
 for k,(x,y)in coords.items():lines.append('\\coordinate(P%d)at(%g,%g);'%(idx[k],x,y))
 for (u,v),m in edges.items():
  lines.append('\\draw(P%d)--(P%d)node[pos=.32,above,fill=white,inner sep=1pt,font=\\scriptsize]{$%d$};'%(idx[u],idx[v],m))
 for k,label in labels.items():lines.append('\\node[draw,fill=white,inner sep=2pt,font=\\footnotesize,align=center]at(P%d){%s};'%(idx[k],label))
 lines.append(note);lines.append('}{'+caption+'}}')
 return '\n'.join(lines)+'\n'
vertices=[v for v in product(range(4),repeat=3)if any(c in(0,3)for c in v)]
edges=[(a,b)for a,b in combinations(vertices,2)if sum(abs(a[i]-b[i])for i in range(3))==1]
assert len(vertices)==56 and len(edges)==108
key=lambda v:''.join(map(str,sorted(v)))
groups=defaultdict(list)
for v in vertices:groups[sum(v)].append(key(v))
coords={}
for layer in sorted(groups):
 ks=sorted(set(groups[layer]));assert len(ks)<=2
 for i,k in enumerate(ks):coords[k]=(1.2*layer,0 if len(ks)==1 else 1-2*i)
volts={'000':'1','001':'a','002':'b','003':'c','011':'d','012':'e','013':'f','022':'g','023':'1-f','113':'1-g','033':'1-c','123':'1-e','133':'1-b','223':'1-d','233':'1-a','333':'0'}
labels={k:'$'+k+r'$\\$'+volts[k]+'$'for k in coords}
new=macro('FullSixteenSurfaceS',coords,labels,agg(vertices,edges,key),'按坐标置换合并后的16类节点；边上数字$m$表示$m$条相同电阻$R$并联，电导为$m/R$',r'\node at(5.4,-2.3){方框内依次为代表坐标与电势；线的非端点交叉处不连接};')
corners=list(product([-1,1],repeat=3));faces=[tuple(sign if i==j else 0 for i in range(3))for j in range(3)for sign in[-1,1]];center=(0,0,0)
vertices=corners+faces+[center]
edges=[(f,c)for f in faces for c in corners if sum(f[i]*c[i]for i in range(3))==1]+[(center,c)for c in corners]
assert len(edges)==32
def key(v):
 if v==center:return 'C'
 if v in faces:return 'f'if sum(v)<0 else 'h'
 return {-3:'S',-1:'c',1:'d',3:'T'}[sum(v)]
coords={'S':(0,0),'f':(2,1.2),'c':(4,1.2),'d':(2,-1.2),'h':(4,-1.2),'T':(6,0),'C':(3,-3.3)}
labels={'S':'源端$1$','f':r'$f$\\$19/30$','c':r'$c$\\$8/15$','d':r'$1-c$\\$7/15$','h':r'$1-f$\\$11/30$','T':'汇端$0$','C':'体心$1/2$'}
new+=macro('FullSixteenRhombicS',coords,labels,agg(vertices,edges,key),'32条实际电阻按对称类合并；每条图边的数字给并联条数，中心与六个对称类的连接全部保留',r'\node at(3,2.4){每条实际支路为$R$，图边数字$m$对应电导$m/R$};')
assert r'\newcommand{\FullSixteenSurfaceS}'not in old
after=old.rstrip()+'\n'+new
print('*** Begin Patch\n*** Update File: '+str(p))
for l in list(difflib.unified_diff(old.splitlines(),after.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
