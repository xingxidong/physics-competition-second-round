"""One-use caption binding, premise links, solution headings and full CIE locus."""
from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
ex=[
r'两条窄谱线分别给出总功率，视觉加权时应逐线相乘后相加。',
r'端点色度只决定混色线，分点位置还取决于各自三刺激值之和。',
r'接收面的法线竖直，离轴距离同时改变斜距与投影因子。',
r'实体孔板位于透镜后方，物方看到的等效孔口还须经过反向成像。',
r'光学筒长从两焦点量起，须由此确定中间像和机械镜距。',
r'眼瞳位于出瞳平面，同心截取的通量应由两个圆截面的面积比较。',
r'入口口径固定，近摄调焦改变像距，也改变同一像点收到的锥角。',
r'两把标尺的读数对应同一段物像长度，题定的两项标准不确定度独立。']
pr=[
r'辐射功率与电输入功率不同，两个光效分母需要分别保留。',
r'圆盘是扩展光源，接收点所见角锥决定近场照度。',
r'虚像到眼的距离已固定，须先减去眼与镜的间隔才能得到镜的像距。',
r'两束光的$Y$相同而色度不同，恢复$X,Z$后才能相加。',
r'视网膜像面固定，调节改变的是焦距，而不是像面位置。',
r'光阑删去一部分方向，亮度传递与角度积分分别决定通过光线和像面照度。',
r'两条波长轴代表两种独立刺激，混合不等于产生新的谱线。',
r'后负镜在前组焦点之前截获会聚束，后顶点焦距须从后镜量起。',
r'场镜正好位于中间像面，该面高度与入口孔径位置无关。',
r'近点观察使中间像偏离目镜前焦面，物镜倍率也须随之重新计算。',
r'离焦孔板截到有限圆束，后焦面边框则直接截取离轴像点。',
r'眼瞳在虚出瞳之外的真实平面，要在该处检查离轴束的偏移。',
r'同一物体重新对焦后像面积改变，不能把总通量比直接作为照度比。',
r'光圈数决定像方锥角，照度对其相对误差的灵敏度为$-2$。',
r'所有入口方向都必须被接纳，出口半球限制可用的角度空间。',
r'力心与光源都在$O$，但径向方向一般不同于墙面法线。',
r'分辨细节和完整米尺分别约束口径与视场，有限物距还改变调焦位置。',
r'像素在像面计量，物方分辨尺度须先经横向倍率换算。']
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
print('*** Begin Patch')
for name in ['ch23-examples.tex','ch23-practice.tex','ch23-solutions.tex']:
 p=B/'chapters'/name;old=p.read_text();t=old;edits=[];typ='ex'if'examples'in name else'pr'
 for n,m in enumerate(re.finditer(r'\\begin\{(?:examplebox|practicebox)\}',t),1):
  edits.append((ge(t,m.end()),'\n\\FullTwentyThreeBindNextFigure{full:c23:q:'+f'{typ}:{n:02}'+'}\n'))
 for n,m in enumerate(re.finditer(r'\\begin\{solution\}',t),1):
  edits.append((m.end(),'\n\\FullTwentyThreeBindNextFigure{full:c23:s:'+f'{typ}:{n:02}'+'}\n题设图~\\ref{full:c23:q:'+f'{typ}:{n:02}'+'}中，'+(ex if typ=='ex'else pr)[n-1]+'\n'))
 for pos,v in sorted(edits,reverse=True):t=t[:pos]+v+t[pos:]
 t=t.replace('\\subsection*{练23.','\\FullTwentyThreeSolutionHeading{练23.')
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if z.startswith('@@')else z)
p=B/'assets/ch23/locus-path.dat';old=p.read_text()
xyz=[]
for ln in (B/'assets/ch23/CIE_xyz_1931_2deg.csv').read_text().splitlines():
 vals=list(map(float,ln.split(',')));total=sum(vals[1:]);xyz.append(f'{vals[1]/total:.12g} {vals[2]/total:.12g}')
t='\n'.join(xyz)+'\n';print('*** Update File: '+str(p))
for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if z.startswith('@@')else z)
print('*** End Patch')
