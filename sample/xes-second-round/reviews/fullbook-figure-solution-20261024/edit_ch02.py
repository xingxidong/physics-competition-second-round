"""Print the exact chapter patch for apply_patch."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=json.loads((R/'inventory.json').read_text())['chapters'][1]
qfig={
'ex:001':'FullTwoCarQ','ex:002':'FullTwoBoardQ','ex:003':'FullTwoPullQ',
'ex:004':'FullTwoLoopQ','ex:005':'FullTwoQuarticQ','ex:006':'FullTwoRodQ',
'pr:001':'FullTwoWalk{0}','pr:002':'FullTwoFreePath{0}','pr:003':'FullTwoCycloidQ',
'pr:004':'FullTwoCoriolis{0}','pr:006':'FullTwoMagnetic{0}','pr:007':'FullTwoWindingQ',
'pr:008':'FullTwoChain{0}','pr:010':'FullTwoSpringQ','pr:011':'FullTwoThreshold{0}',
'pr:012':'FullTwoKepler{0}','pr:013':'FullTwoGas{0}','pr:014':'FullTwoDipole{0}',
'pr:015':'FullTwoCollisionChain{0}','pr:019':'FullTwoDecay{0}'}
sfig={
'pr:001':'FullTwoWalk{1}','pr:002':'FullTwoFreePath{1}','pr:004':'FullTwoCoriolis{1}',
'pr:006':'FullTwoMagnetic{1}','pr:008':'FullTwoChain{1}','pr:009':'FullTwoTideS',
'pr:011':'FullTwoThreshold{1}','pr:012':'FullTwoKepler{1}','pr:013':'FullTwoGas{1}',
'pr:014':'FullTwoDipole{1}','pr:015':'FullTwoCollisionChain{1}','pr:017':'FullTwoHexagonS',
'pr:019':'FullTwoDecay{1}','pr:021':'FullTwoFrequentS'}
notes={
'ex:001':r'左图的小球对地向右加速；右图采用车厢系，补上的惯性力向左，因此两种列式对应同一后倾角。',
'ex:002':r'两条速度线相交时块板共速；两线间面积给出相对滑动距离，再乘摩擦力才得到系统耗能。',
'ex:003':r'力始终指向孔 $O$，但质点有向内位移；零力矩保证角动量守恒，并不阻止拉力做正功。',
'ex:004':r'$\theta$ 从向下半径量起，径向正方向指向圆心；$N$ 只能为非负，必须在能量式之外检查。',
'ex:005':r'$-A,A$ 是给定能量线与势阱的两个交点；转折处停留较久，故不能把位置等间隔取样当成时间平均。',
'ex:006':r'入射冲量的力臂是 $OA=l$；固定轴在 $O$ 处的外冲量虽不对该点产生角冲量，却会改变总线动量。',
'pr:001':r'每步只有 $+1,-1$ 两个值；右侧分布示例把“平均位置”和“分布宽度”分开，后者须从方差计算。',
'pr:002':r'端到端箭头 $\vect r$ 是各段的矢量和；平方展开中的异步交叉项由独立性和零均值共同消去。',
'pr:003':r'速度沿参数切向的反向，支持力指向曲率中心；加入摩擦后支持力也随 $v^2$ 改变，不能沿用光滑数值。',
'pr:004':r'向下的零阶速度与 $\vect\Omega$ 作叉积产生一阶东偏；再用该东向速度计算二阶竖直和南北修正。',
'pr:005':r'$A$ 的下行速度由斜绳投影确定；$B$ 的支持力向上、张力斜向左上，离桌条件是该支持力首次降为零。',
'pr:006':r'右图在 $qB>0$ 下取顺时针圆模；磁力向心、电场力向外，两者合成向心力，稳定性仍由全部特征根判断。',
'pr:007':r'$OP=a$ 与 $BP$ 垂直，所以张力对圆柱轴的力臂恒为 $a$；收短的自由材料与自由段伸长量必须分开追踪。',
'pr:008':r'下一小球并入前没有竖直动量；只在绳拉直的短过程中使用竖直动量关系，两次并入之间则是重力加速。',
'pr:009':r'转轴通过质心 $O$，位置变量 $r,\phi$ 却从地心 $E$ 量起；保留 $EO=l$ 才能看见两个一次势项抵消。',
'pr:010':r'能量水平线与有效势的左右交点分别是原长和最大间距；转折时只有径向速度为零，角向运动仍存在。',
'pr:011':r'右侧阈值末态的两产物共用质心速度 $V_C$；这部分平动动能不能拿来补足反应的吸收能。',
'pr:012':r'引力指向焦点 $S$，而 $\vect r,\vect v$ 在完整周期后同时复原，所以位力量的周期平均导数为零。',
'pr:013':r'一对力等大反向却有非零位力；右侧半径 $r$ 的球壳决定配对平均中的 $4\pi r^2\dd r$ 权重。',
'pr:014':r'杆矢量由负球指向正球；示例中两球速度反向而磁力同向，说明总电量为零并不保证机械动量守恒。',
'pr:015':r'最优质量在对数坐标中成直线，即相邻质量比相同；这一条件来自传递系数乘积的全局优化。',
'pr:016':r'石子与斜面的接触冲量相反；墙还提供法向及向上摩擦冲量，故即使接触恢复系数为一，也不能另加总动能守恒。',
'pr:017':r'右侧中层铰点的两分量由两根斜杆的定长条件共同限制；先用这些分量写六杆动能，才可求广义冲量。',
'pr:018':r'球底初始向左滑，摩擦冲量向右；同一冲量一面增加质心平动，一面减小顺时针自转，两项共同改变接触点速度。',
'pr:019':r'先在母粒子静止系求相反的 $p^*$，再作纵向洛伦兹变换；解答图的横轴已除以 $\gamma$，射线斜率因此是 $\gamma\tan\theta$。',
'pr:020':r'人从 $A$ 到 $B$ 沿抛物线飞行，两端高度相同；木板在这段时间匀速转动，随后短促接触改变角动量的分配。',
'pr:021':r'加权速度点始终在能量圆上；一次块碰再加一次撞墙才完成图示转角，故两种碰撞计数相差近一倍。',
}
edits={}
def add(file,pos,text):edits.setdefault(file,[]).append((pos,text))
def title_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';depth=1;i+=1
 while depth:
  if t[i]in'{}'and t[i-1]!='\\':depth+=1 if t[i]=='{'else-1
  i+=1
 return i
for item in row['questions']:
 k=item['label'].removeprefix('r2ch02:');assert k in notes
 file=item['file'];t=(B/file).read_text();block=t[item['start']:item['end']]
 start=title_end(t,item['start']+len('\\begin{'+item['kind']+'}'))
 add(file,start,'\n'+r'\FullTwoBindNextFigure{full:c02:q:'+k+'}\n')
 if not item['has_figure']:
  end=item['start']+(block.index(r'\begin{solution}')if r'\begin{solution}'in block else block.rindex('\\end{'+item['kind']+'}'))
  add(file,end,'\n\\'+qfig[k]+'\n')
for item in row['solutions']:
 k=item['label'].removeprefix('r2ch02:');text='\n'+r'\FullTwoBindNextFigure{full:c02:s:'+k+'}\n'
 if not item['has_figure']:text+='\\'+sfig[k]+'\n'
 text+=r'结合题设图~\ref{full:c02:q:'+k+r'}，解答图~\ref{full:c02:s:'+k+'}中，'+notes[k]+'\n\n'
 add(item['file'],item['start']+len(r'\begin{solution}'),text)
updates={}
for file,items in edits.items():
 old=(B/file).read_text();assert 'full:c02:'not in old;new=old
 for pos,text in sorted(items,reverse=True):new=new[:pos]+text+new[pos:]
 updates[file]=(old,new)
file='chapters/ch02.tex';old=(B/file).read_text();anchor=r'\input{chapters/ch02-examples.tex}'
assert old.count(anchor)==1
updates[file]=(old,old.replace(anchor,anchor+'\n'+r'\input{chapters/ch02-review-figures.tex}')+'\n'+r'\let\bookcaption\FullTwoOriginalCaption'+'\n')
patch='*** Begin Patch\n'
for file,(old,new)in updates.items():
 diff=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),n=3))
 patch+='*** Update File: '+str(B/file)+'\n'+re.sub(r'^@@.*@@$','@@',''.join(diff[2:]),flags=re.M)
print(patch+'*** End Patch\n',end='')
