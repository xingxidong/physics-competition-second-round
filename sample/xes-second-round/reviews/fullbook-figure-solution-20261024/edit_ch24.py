"""One-use binding of all 42 actual question/solution figure pairs."""
from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
ex=[
r'相量长度对应场振幅，给定强度须先开方再作矢量和。',
r'只有上路插板，按下路减上路约定，它对总光程差的贡献为负。',
r'两虚源决定周期，而顶棱对应的两条边缘光线决定公共照明区。',
r'两界面反射具有相同相位符号，膜内往返相位还须与振幅条件一起计算。',
r'中心已有有限气隙，环的绝对级次不能从接触暗点开始数。',
r'镜面移动改变往返光程，向外的亮环级次随倾角增加而降低。',
r'快慢轴旋转到实验室基底后，两分量相位差一般不再是直角。',
r'线检偏只测得相干矩阵的实投影，虚部需要借助相位片转成可测分量。',
r'两路原本正交，共同检偏片投影后才具有同方向场分量。',
r'谱宽采用功率谱的半高全宽，需按该谱型求延迟相关函数。',
r'相邻透射项只相差一次完整往返，两次反射振幅相乘给出因子$R$。',
r'正交相位的斜率把平均强度噪声换成读数误差，物理抖动另由可见度决定。']
pr=[
r'下路具有额外正初相，零相位差位置应以几何相位抵消它。',
r'条纹法向沿两个波矢之差，周期要由横向相位梯度求出。',
r'完全相干已知，可见度降低才可仅用两路强度不等来反演。',
r'两次反射分别发生在低到高和高到低折射率界面。',
r'厚度从接触线线性增加，端点是否计入已经由题目固定。',
r'自然光先经第一片才成为确定的线偏振，后两次再作场投影。',
r'快轴沿$x$，慢轴的相位增加量按本章时间约定为正。',
r'测量长度跨十个完整周期，固定的周期数与连续读数误差应分开。',
r'发光区位于球心，各出射径向线都沿球面法线入射。',
r'整数环数与视场边缘相位不同，额外的边缘标定决定级次是否唯一。',
r'镜像间距由两镜方向决定，实际共同照明区还受镜面口径限制。',
r'移动源会同时改变虚源间距和虚源到屏的传播距离。',
r'两半镜的主轴分离，中间像的位置由每片的局部轴共同决定。',
r'级次已独立标定，平方半径差消去中心气隙后仍须代回求它。',
r'改变波长使膜内往返相位偏离设计值，多次反射仍然存在。',
r'两个外凸柱面的局部间隙相加，两个曲率分别控制横、竖半轴。',
r'气室在一臂中被往返经过，相位变化包含两段相同的折射率增量。',
r'腔内传播使用$n t$，反射率$R$则定义为单面强度比。',
r'两条谱线彼此不相干，各自分到两臂后的干涉强度仍要相加。',
r'源元平均和像素平均作用在不同变量上，需分别计算其调制因子。',
r'波片与检偏片按实际传播次序作用，投影后被消去的场不会自行恢复。',
r'两路振幅先分别投影，最大对比要求它们在探测方向上等大。',
r'原矩阵非对角元为纯虚数，旋转线检偏片不能直接读出这一分量。',
r'波片前后的最大透光方向共同约束原矩阵的复非对角元。',
r'每条谱线都有有限宽度，恢复峰还受到衰减包络斜率的影响。',
r'合成相位规定无歧义范围，单波长相位则用于选定整数级次后的精读。',
r'反射点法线同时决定落点、额外光程和反射场的偏振方向。',
r'首层之前和末层之后的相位在中心均为公共项，层间只有$N-1$段。',
r'双棱镜横向周期拼接，一级位置由周期决定，主峰宽度还取决于阵列总宽。',
r'正负级次的横向波数和频移同时反号，两路差频决定拍信号周期。']
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
print('*** Begin Patch')
for name in ['ch24-examples.tex','ch24-practice.tex','ch24-solutions.tex']:
 p=B/'chapters'/name;old=p.read_text();t=old;edits=[];typ='ex'if'examples'in name else'pr'
 for n,m in enumerate(re.finditer(r'\\begin\{(?:examplebox|practicebox)\}',t),1):
  edits.append((ge(t,m.end()),'\n\\FullTwentyFourBindNextFigure{full:c24:q:'+f'{typ}:{n:02}'+'}\n'))
 for n,m in enumerate(re.finditer(r'\\begin\{solution\}',t),1):
  edits.append((m.end(),'\n\\FullTwentyFourBindNextFigure{full:c24:s:'+f'{typ}:{n:02}'+'}\n题设图~\\ref{full:c24:q:'+f'{typ}:{n:02}'+'}中，'+(ex if typ=='ex'else pr)[n-1]+'\n'))
 for pos,v in sorted(edits,reverse=True):t=t[:pos]+v+t[pos:]
 t=t.replace('\\subsection*{练24.','\\FullTwentyFourSolutionHeading{练24.')
 if name=='ch24-solutions.tex':t=t.replace('\\section{训练提示与详细解答}',r'\par\ifdim\dimexpr\pagegoal-\pagetotal\relax<10\baselineskip\newpage\fi'+'\n'+r'\section{训练提示与详细解答}')
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if z.startswith('@@')else z)
print('*** End Patch')
