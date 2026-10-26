"""One-use real caption binding and question-specific diagram links; do not rerun."""
from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
ex=[
r'观察点在轴上，孔边缘相对中心的路程差决定近似误差。',
r'同一焦面坐标对应同一个无量纲参数，零点、半高点和旁峰分别满足不同条件。',
r'上半缝的板只改相位，积分时要保留上下半区的相对负号。',
r'照明宽度决定相干求和的缝数，单缝宽度另外决定包络零点。',
r'两条谱线要在同一个存在且不缺级的方向比较峰距与单侧零点半宽。',
r'孔径限制角频带，焦距把该角尺度映射成探测器上的长度。',
r'源到孔与孔到观察点的两段二次相位须同时保留。',
r'带号同时计入开带和闭带，外缘半径由第100个边界确定。',
r'题中的角从晶面量起，探测器方向则相对原入射方向计量。',
r'题设给振幅透射率，远场振幅要先对带权孔径积分。']
pr=[
r'传播方向由单缝相消确定，平屏坐标还需与屏面求交。',
r'矩孔两边界分别约束两个方向的积分，不能把孔形直接投影成亮区。',
r'主级的传播范围和单缝包络零点是两个独立约束。',
r'新增缝带来新增入射功率，因此峰高变化须与峰宽一起比较。',
r'题设给孔直径，第一暗环公式给角半径和像面半径。',
r'相位板在整条缝内连续改变相位，传播核中的横向波数因此平移。',
r'观察点固定，扩孔只把积分的上边界移到下一半波带。',
r'中央包络采用严格开区间，边界上的两个干涉主级需要另作判断。',
r'入射和出射有向角共用法线，邻缝的总相位差须由两部分合成。',
r'传播端点不计，缺级还要求非零整数的单缝相消条件。',
r'两波长共享出射方向，却有各自的单缝相位宽度。',
r'有效缝数取实际相干照亮的宽度，附加光源角宽会引入额外展宽。',
r'有限照明的全宽场仍有自己的衍射结构，减去中央条后才是透射振幅。',
r'不透明盘遮住内圆，透射积分在盘外，须与圆孔振幅互补。',
r'点源球面相位、波带片会聚相位和后续传播共同决定像距。',
r'强度频率由两瞳点的坐标差决定，最大差等于整个瞳径。',
r'波带片边界和观察面均固定，变波长只改变该处的传播相位。',
r'孔径自身的平移、旋转要与照明场和焦面坐标分别跟踪。',
r'测量给的是两倍掠射角，各级计算须使用同一个晶面间距。',
r'观察者随银河系运动，题定的横向角速度来自两星系的相对运动。',
r'每一格内相位恒定，须先做单格积分，再求格间的有限级数。',
r'透光区的径向边界和方位角份额共同决定轴上复振幅。',
r'两种带均透明，效率由傅里叶系数模平方给出，需计入正负级。',
r'开放区为正半轴，几何阴影侧的符号决定菲涅耳积分的下限。']
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
print('*** Begin Patch')
for name in ['ch25-examples.tex','ch25-practice.tex','ch25-solutions.tex']:
 p=B/'chapters'/name;old=p.read_text();t=old;edits=[];typ='ex'if'examples'in name else'pr'
 for n,m in enumerate(re.finditer(r'\\begin\{(?:examplebox|practicebox)\}',t),1):
  edits.append((ge(t,m.end()),'\n\\FullTwentyFiveBindNextFigure{full:c25:q:'+f'{typ}:{n:02}'+'}\n'))
 for n,m in enumerate(re.finditer(r'\\begin\{solution\}',t),1):
  edits.append((m.end(),'\n\\FullTwentyFiveBindNextFigure{full:c25:s:'+f'{typ}:{n:02}'+'}\n题设图~\\ref{full:c25:q:'+f'{typ}:{n:02}'+'}中，'+(ex if typ=='ex'else pr)[n-1]+'\n'))
 for pos,v in sorted(edits,reverse=True):t=t[:pos]+v+t[pos:]
 t=t.replace('\\subsection*{练~','\\FullTwentyFiveSolutionHeading{练~')
 t=t.replace('\\section{分层训练}','\\par\\ifdim\\dimexpr\\pagegoal-\\pagetotal\\relax<10\\baselineskip\\newpage\\fi\n\\section{分层训练}')
 t=t.replace('\\section{分层训练详解}','\\par\\ifdim\\dimexpr\\pagegoal-\\pagetotal\\relax<10\\baselineskip\\newpage\\fi\n\\section{分层训练详解}')
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if z.startswith('@@')else z)
print('*** End Patch')
