from pathlib import Path
from PIL import Image
import json,hashlib
HERE=Path(__file__).resolve().parent;im=Image.open(HERE/'source/original-041.png').convert('RGB');mask=set()
for y in range(384,564):
 for x in range(117,341):
  r,g,b=im.getpixel((x,y))
  if b-r>15 and r<100 and b<200 and g<150:mask.add((x,y))
pts=[]
while mask:
 q=[mask.pop()];comp=[]
 while q:
  x,y=q.pop();comp.append((x,y))
  for dx,dy in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
   z=(x+dx,y+dy)
   if z in mask:mask.remove(z);q.append(z)
 if len(comp)>=10:
  xx=sum(z[0]for z in comp)/len(comp);yy=sum(z[1]for z in comp)/len(comp)
  pts.append(dict(pixel=[xx,yy],temperature_K=round(280+(xx-113)*280/230,2),surface_tension_mN_m=round((564-yy)*30/182,3)))
pts.sort(key=lambda p:p['temperature_K']);assert len(pts)==27
(HERE/'surface_digitization.json').write_text(json.dumps(dict(source='兴趣二阶寒假班.pdf',physical_page=41,original_figure='2.19',source_png_sha256=hashlib.sha256((HERE/'source/original-041.png').read_bytes()).hexdigest(),axes_pixels=dict(x280=113,x560=343,y0=564,y30=382),points=pts,precision='从扫描点中心读取的近似坐标，约±1.3K、±0.17mN/m；未获取独立实验数据或原始测量误差。'),ensure_ascii=False,indent=2)+'\n')
coords=' '.join(f'({p["temperature_K"]},{p["surface_tension_mN_m"]})'for p in pts)
p=HERE.parents[1]/'chapters/ch10-diagrams.tex';t=p.read_text();start=t.index('\\newcommand{\\figEntropySurface}');end=t.index('\\newcommand{\\figEntropyCrossTransport}',start)
t=t[:start]+r'''\newcommand{\figEntropySurface}{\rTwoEntropyFig{
\begin{axis}[width=8cm,height=5cm,xmin=280,xmax=560,ymin=0,ymax=30,
 xlabel={$T\ (\mathrm K)$},ylabel={$\sigma\ (\mathrm{mN/m})$},
 xtick={280,320,360,400,440,480,520,560},ytick={0,5,10,15,20,25,30},grid=both,
 minor tick num=1,grid style={RuleGray},tick label style={font=\scriptsize}]
\addplot[Blue,thick,mark=*,mark size=1.4pt] coordinates {''' +coords+r'''};
\end{axis}
}{苯的表面张力随温度变化；点为近似读数，用于显示变化趋势}{019}}
''' +t[end:]
# Isentropes use the same exponent and different constants, not a vertical translation.
t=t.replace(r'\foreach \s/\t in{0/$S_1$,.7/$S_2>S_1$}{\draw[Blue,domain=.75:3.8,samples=50]plot(\x,{1.7/(\x^1.25)+\s});\node[right]at(3.8,{1.7/(3.8^1.25)+\s}){\t};}',r'\foreach \c/\t in{1.7/$S_1$,3.0/$S_2>S_1$}{\draw[Blue,domain=.9:3.8,samples=50]plot(\x,{\c/(\x^1.4)});\node[right]at(3.8,{\c/(3.8^1.4)}){\t};}')
t=t.replace(r'\fill(1.3,1.225)',r'\fill(1.3,1.17767)').replace(r'(1.3,1.225)--(2.6,1.4)',r'(1.3,1.17767)--(2.6,1.4)')
t=t.replace(r'\foreach \s in{0,.5}{\draw[guide](.8,3.1+\s)..controls(1.5,1.4+\s)and(2.5,.7+\s)..(3.8,.4+\s);}',r'\foreach \c in{2.7,3.8}{\draw[guide,domain=1.1:3.8,samples=60]plot(\x,{\c/(\x^1.4)});}')
t=t.replace('直线路径的热量变号点与等熵线相切，必须检验切点位于给定区间','理想气体的可逆直线路径，虚线为等熵曲线')
p.write_text(t)
print('digitized',len(pts),'points')
