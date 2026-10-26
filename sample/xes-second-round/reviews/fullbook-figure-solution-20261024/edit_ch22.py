"""One-use 34-pair figure binding and question-to-solution geometry links."""
from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
notes_ex=[
r'球心位于顶点右侧，因此$R>0$，物点在左侧给$u<0$。',
r'输入束原会聚点位于透镜右侧，必须按虚物取$u>0$。',
r'同一镜片两面曲率固定，改变的是两侧外介质的折射率。',
r'第二镜位于第一镜原会聚点之前，截获的是会聚入射束。',
r'两个顶点间的厚度必须在玻璃中传播，不能当作空气间隔。',
r'物与屏固定，镜片位置改变同时改变正物距和正像距。',
r'实验室物、镜坐标同时变化，相对物距应先作两速度之差。',
r'后面的发散镜在第一镜原焦点之前截获光束，无焦还须检查矩阵$C$。',
r'矩阵的前、后参考面相隔20cm，像距应从后参考面起量。',
r'每条孔径光线先与真实球面相交，局部法线再由交点与球心确定。']
notes_pr=[
r'物位于液体侧而出射方向向右，虚像应沿出射线反向延长确定。',
r'球面顶点是物像坐标共同的零点，两个外界折射率不同。',
r'透镜功率为负，真实出射光与其反向延长线需要分别画出。',
r'平板替换了原来的空气段，比较焦点须保持同一束入射光。',
r'两镜密接且同时浸水，曲率因子保持不变，外介质因子则同时进入光焦度和焦距换算。',
r'横向倍率已给定，角宽须按同一有向横向轴定义。',
r'物点位置是相对前焦点给出的，代入高斯式前须先换成相对透镜的坐标。',
r'两种反射支路都从左侧观察，返回方向与实验室$x$轴相反。',
r'光在棱镜内只走两段各$a/2$的主线，反射后横向轴随主线一起搬运。',
r'每条光线依次经过透镜、凹面镜和返回透镜，最终倍率包含三个成像阶段。',
r'曲率和厚度固定，折射率变化同时改变光焦度与主平面。',
r'四片镜保持给定顺序，物面与屏固定，变倍时还要同时保持成像条件。',
r'两个球面有共同球心，指向该点的光线在两面都沿法线传播。',
r'物在第一镜前焦面，第一级的平行输出还会被第二镜继续改变。',
r'第一面无曲率功率，但仍有一段玻璃内的约化传播。',
r'两次清晰像使用同一固定物屏距离，两根只交换正物距与正像距。',
r'初始时物与像等大，镜片随后的位移仍会改变倍率。',
r'物高先相对于移动后的镜片中心定义，计算结束再换回实验室坐标。',
r'边缘线在正后镜系统内交叉，在负后镜系统内则提前恢复为平行。',
r'矩阵使用空气中的高度和倾角约定，应先由不变量固定未知$D$。',
r'孔径点$Q$必须既在等光程曲面上，也位于满足前向透射的有效曲面片。',
r'入射与出射中心线是三维斜线，距轴最近不等于物像共轭。',
r'压束后的窄光束再经平面镜折为水平，透镜与镜面的通光投影不同。',
r'界面沿切向运动而形状静止，需分别保留频率、切向相位及静止系色散关系。']
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
print('*** Begin Patch')
for name in['ch22-examples.tex','ch22-practice.tex','ch22-solutions.tex']:
 p=B/'chapters'/name;old=p.read_text();t=old;edits=[];typ='ex'if'examples'in name else'pr'
 for n,m in enumerate(re.finditer(r'\\begin\{(?:examplebox|practicebox)\}',t),1):
  edits.append((ge(t,m.end()),'\n\\FullTwentyTwoBindNextFigure{full:c22:q:'+f'{typ}:{n:02}'+'}\n'))
 for n,m in enumerate(re.finditer(r'\\begin\{solution\}',t),1):
  note=(notes_ex if typ=='ex'else notes_pr)[n-1]
  edits.append((m.end(),'\n\\FullTwentyTwoBindNextFigure{full:c22:s:'+f'{typ}:{n:02}'+'}\n题设图~\\ref{full:c22:q:'+f'{typ}:{n:02}'+'}中，'+note+'\n'))
 for pos,v in sorted(edits,reverse=True):t=t[:pos]+v+t[pos:]
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
