"""Prepare an apply_patch patch; never write manuscript files directly."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
inventory=json.loads((R/'inventory.json').read_text())['chapters'][0]
qfig={
'pr:n01':'FullOneParametricQ','pr:n02':'FullOneCircleQ','pr:n03':'FullOnePlaneQ',
'pr:n04':'FullOneClosestQ','pr:006':'FullOneDifferenceQ','pr:001':'FullOnePolarProjectile',
'pr:003':'FullOneRocket','pr:005':'FullOneCardioidQ','pr:010':'FullOneInstantCenter',
'pr:007':'FullOnePursuitQ','pr:009':'FullOneScrewQ','ex:new02':'rOneParabola',
'ex:001':'FullOneSquareQ'}
sfig={
'ex:new01':'FullOneRiverS','ex:new03':'FullOneCurvatureS','ex:new04':'FullOneInterceptS',
'ex:new05':'FullOneSpiralS','ex:new06':'FullOneLadderS','ex:new07':'FullOneHoistS',
'ex:new08':'FullOneWheelS','pr:n05':'FullOneLightS','pr:n06':'FullOneExpansionS',
'pr:001':'FullOnePolarProjectile','pr:003':'FullOneRocket','pr:004':'FullOneEllipseS',
'pr:010':'FullOneInstantCenter','pr:012':'FullOneTangentS','pr:013':'FullOneInvoluteS',
'pr:n07':'FullOneWindS','pr:n08':'FullOneCycloidS','pr:n09':'FullOneTwoRotationsS',
'pr:n10':'FullOnePulleysS','pr:002':'FullOneSlopeS','pr:008':'FullOneConeS'}
notes={
'ex:new01':r'$M$ 处轨迹切线竖直，表示横向速度为零；因此应先从 $\dot x=-u\sin\beta+\kappa y$ 找到该点，再求上游偏移。',
'ex:new02':r'$P$ 处的速度沿切线，切线斜率是两个速度分量的比值 $v_y/v_x$，不是单独的 $v_y$。',
'ex:new03':r'$\uvec\tau$ 与 $\uvec n$ 正交，故路程规律决定切向项，曲率决定法向项，两项最后按矢量相加。',
'ex:new04':r'$AC$ 为拦截者路程，$BC=vT$ 为目标位移；右侧速度相减的三角形说明相对速度的竖直分量必须消失。',
'ex:new05':r'向心项指回 $O$，横向项沿 $\uvec e_\theta$；这两个方向随导槽一起转动，求导时必须同时处理。',
'ex:new06':r'$A,B$ 的坐标组成直角三角形；$C$ 只用于判断速度瞬心，墙端加速度仍由 $x^2+y^2=l^2$ 二次求导。',
'ex:new07':r'斜绳方向的投影给出收绳速率，竖直绳因此缩短；按题设向下为正时，物块速度取负号。',
'ex:new08':r'接地材料点 $P$ 与几何接地点 $G$ 此刻重合；上方点 $H$ 的两个加速度分量要与 $P$ 分别计算。',
'ex:new09':r'粗线是发射参数取极值后得到的边界，细线对应一个固定发射角；受限情形还要检查允许参数区间。',
'ex:001':r'$P$ 的速度沿 $PQ$，所以其向心分量与逆时针切向分量大小相等；这正是两个运动方程的几何依据。',
'pr:n01':r'曲线只取 $q\geq0$ 的部分；纵向坐标最低点由 $\dd y/\dd q=0$ 确定，运动方向由参数增加方向确定。',
'pr:n02':r'切向与指向圆心的法向垂直；先算各自大小，再用直角三角形确定合加速度与速度的夹角。',
'pr:n03':r'飞行器与包裹在同一时刻具有相同的竖直落差；对地水平分量为 $U-w$，它的符号决定图中轨迹向左还是向右。',
'pr:n04':r'$H$ 是原点到相对运动直线的垂足；最近时刻满足 $\overrightarrow{OH}\cdot\vect v=0$，并须检查该时刻在出发之后。',
'pr:n05':r'直角三角形 $OHP$ 的邻边恒为 $h$，对边为光斑坐标 $y$；角度变化率先经正切关系转为线速度。',
'pr:n06':r'$OP=ct$、水平线高度为 $h$，故右侧交点横坐标必须取平方根的非负分支；左右两个箭头分别表示速度和加速度。',
'pr:006':r'右侧把 $-\overrightarrow{AB}$ 与 $\overrightarrow{BC}$ 首尾相接，合矢量就是 $\vect a\Delta t^2$，而不是 $\overrightarrow{AC}$。',
'pr:001':r'$\alpha$ 是固定发射角，$\theta$ 是变化的位矢角；判断远离须考察 $OP=r$ 的变化，不能只看水平方向一直向右。',
'pr:003':r'两幅图采用不同的正方向；火箭段在向上运动时阻力向下，着陆段的阻力则始终反向于仍为正的水平速度。',
'pr:004':r'$CP$ 与 $FP$ 长度不同，绕中心和绕焦点的面积速度不可混用；切线方向始终由同一个 $\vect r_u$ 给出。',
'pr:005':r'$O$ 是尖点，离它最远的 $P$ 对应 $\theta=\pi$；曲率公式在普通点推导，再对尖点取极限。',
'pr:010':r"微小位移属于几何瞬心 $C'$；当前材料点 $C$ 的一阶位移为零，它相对新瞬心的位置差因此带负号。",
'pr:011':r'左侧 $AG=AP$ 给出半角关系，右侧将柱心平移与绕心速度合成；无滑动条件比较的是沿杆方向的投影。',
'pr:012':r'$\uvec t$ 沿 $O_1B$，$\uvec n$ 指向圆心一侧；固定半径是这条法向上的有向距离，须对它连续求导两次。',
'pr:013':r'$QP$ 与速度正交，拉力沿 $PQ$，所以拉力功率为零；同时 $QP=l$ 是渐开线在 $P$ 的曲率半径。',
'pr:014':r'基矢导数箭头按 $\Omega>0$ 示意；求得 $\Omega<0$ 后方向反转，而求导公式中的有向标量无需另改。',
'pr:n07':r'去返两幅速度三角形中，横风都由空速的垂直分量抵消；沿线空速的绝对值相同，地速的绝对值不同。',
'pr:n08':r'最高点速度水平、加速度竖直向下；尖点处则须回到直角分量判断，不能把零速率代入含分母的曲率公式。',
'pr:n09':r'该图取 $\Omega t=\pi/2$，$OA$ 向上而 $AP$ 向左；各自转率不同，速度与加速度的系数也不同。',
'pr:n10':r'第二根绳的左端随 $P$ 轴运动，该段长度是 $y_Q-y_P$；逐段相加才得到第二个约束中的负号。',
'pr:002':r'左图圆心 $C_*$ 沿下坡水平投影方向偏移；右图坡面面积投影会缩小为原来的 $\cos\alpha$，因此最后要除以该因子。',
'pr:007':r'导弹处的径向基矢沿视线指向目标，角向基矢按 $\theta$ 增大定义；目标速度的角向投影为负。',
'pr:008':r'在 $yz$ 截面中，$AB$ 竖直、$AC$ 水平；$+\uvec x$ 指向纸外，从而三个基矢满足题设右手关系。',
'pr:009':r'轴上箭头给出 $+\vect\omega$ 方向；轴向速度可以与该箭头反向，不能把“沿同一条轴”误解成同向。',
}
edits={}
def add(file,pos,text):edits.setdefault(file,[]).append((pos,text))
def key(item):return item['label'].removeprefix('r2ch01:')
for item in inventory['questions']:
 k=key(item);assert k in notes
 file=item['file'];t=(B/file).read_text();block=t[item['start']:item['end']]
 pos=item['start']+(block.index(r'\begin{solution}') if r'\begin{solution}' in block else block.rindex(r'\end{'+item['kind']+'}'))
 text='\n'
 if not item['has_figure']:text+='\\'+qfig[k]+'\n'
 text+=r'\label{full:c01:q:'+k+'}\n'.replace('\\n','\n')
 add(file,pos,text)
for item in inventory['solutions']:
 k=key(item);file=item['file'];prefix='\n'
 if not item['has_figure']:prefix+='\\'+sfig[k]+'\n'+r'\label{full:c01:s:'+k+'}\n'.replace('\\n','\n')
 prefix+=r'结合题设图~\ref{full:c01:q:'+k+r'}，解答图~\ref{full:c01:s:'+k+'}中，'+notes[k]+'\n\n'
 add(file,item['start']+len(r'\begin{solution}'),prefix)
 if item['has_figure']:add(file,item['end']-len(r'\end{solution}'),'\n'+r'\label{full:c01:s:'+k+'}\n'.replace('\\n','\n'))
updates={}
for file,items in edits.items():
 old=(B/file).read_text();new=old
 for pos,text in sorted(items,reverse=True):new=new[:pos]+text+new[pos:]
 updates[file]=(old,new)
file='chapters/ch01.tex';old=(B/file).read_text();anchor=r'\input{chapters/ch01-sample-figures.tex}'
assert old.count(anchor)==1
updates[file]=(old,old.replace(anchor,anchor+'\n'+r'\input{chapters/ch01-review-figures.tex}'))
patch='*** Begin Patch\n'
for file,(old,new) in updates.items():
 assert 'full:c01:' not in old
 diff=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),n=3))
 patch+='*** Update File: '+str(B/file)+'\n'+''.join(diff[2:])
patch+='*** End Patch\n'
print(patch,end='')
