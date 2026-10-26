from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=json.loads((R/'inventory.json').read_text())['chapters'][2]
qfig={'ex:001':'FullThreePulleyQ','ex:002':'FullThreeLoadQ','ex:003':'FullThreeLadderQ','ex:004':'FullThreeRodsQ','ex:005':'FullThreeHoopQ','pr:005':'FullThreeConeQ','pr:010':'FullThreeDecayQ','pr:018':'FullThreeDispersionQ'}
sfig={'pr:001':'FullThreeCylindersS','pr:002':'FullThreeTrussS','pr:006':'FullThreeCartImpactS','pr:007':'FullThreeHelixS','pr:008':'FullThreeUnwindingS','pr:009':'FullThreeHoseS','pr:011':'FullThreeCylinderS','pr:012':'FullThreeLinkS','pr:013':'FullThreeTripodS','pr:016':'FullThreeActionS','pr:017':'FullThreeAtomsS','pr:018':'FullThreeFieldsS'}
notes={
'ex:001':r'左轮随 $M$ 运动，绕它的两段绳长同时改变；受力图中该整体受到两份张力，这两个系数有不同的来源。',
'ex:002':r'载荷箭头从 $A$ 端的零长度逐渐增大；合力由面积计算，作用线还必须保留对 $A$ 的一阶矩。',
'ex:003':r'墙力水平向左，地面摩擦向右；先由力和力矩平衡求实际所需摩擦，再与静摩擦上限比较。',
'ex:004':r'当 $\theta$ 增大，顶点 $C$ 升高而 $B$ 左移；因此顶点恒力与水平弹簧的虚功必须同时用这一个角度表达。',
'ex:005':r'珠子到竖轴的距离是 $R\sin\theta$，高度为 $-R\cos\theta$；随环转动与沿环滑动的速度正交。',
'pr:001':r'墙对 $B$ 的摩擦向上，柱间切向力斜向右上；后者对 $A$ 取反向，使地面摩擦必须向左，不能漏掉转动平衡。',
'pr:002':r'节点4的两条向下斜杆和竖杆决定 $N_{34}=\sqrt2c$；节点3还受到外载 $P/2$，解得负杆力时要反向解释。',
'pr:003':r'法向分量 $N$ 由接触几何固定；可调的是沿杆分量，而最短的允许合力对应最小切向摩擦比。',
'pr:004':r'光滑地面分支中两球随箱的有效重力重新定位；合支持力移到右下角 $C$ 时才发生倾覆。',
'pr:005':r'倾斜后锥顶 $A$ 既横移又升降，孔缘接触点也改变；质心高度必须沿这些允许位形求出，不能绕一个孔缘点当作定轴转动。',
'pr:006':r'轮轴在碰撞阶段锁死，两处法向冲量均向上；图中的左向摩擦冲量属于碰后仍向右滑动的分支，随后须另检验粘着分支。',
'pr:007':r'柱面展开后，重力向下，法向力垂直螺旋切线，滑动摩擦沿切线向上；轴向和转动方程使用的是同一组分量。',
'pr:008':r'左侧自由绳段沿 $\uvec e_t$，打开的长度为 $xR$；右侧离筒后绳长固定为 $XR$，角度 $\theta$ 才成为新的相对坐标。',
'pr:009':r'以 $u=r^2/R^2$ 表示剩余比例，运动从右端 $u=1$ 向左进行；固定端只能拉，所以张力曲线不得落到零以下。',
'pr:010':r'圆盘与倒三角形分别来自 $p_i\propto\sqrt{T_i}$ 和 $p_i\propto E_i$；同样的动量三角形条件因此给出不同的能量边界。',
'pr:011':r'接触法向沿 $OC$ 向外，摩擦沿坡向上；先在纯滚阶段求所需摩擦，再在滑动阶段改用 $f=\mu N$。',
'pr:012':r'左图的 $G$ 是质心，$AC$ 由夹角 $\phi$ 决定；右图交点处 $\dot\phi=0$，但整体方向角 $\psi$ 仍可转动。',
'pr:013':r'重力作用于杆中点，端点反力分担它的力矩；因此顶铰力一般不沿杆，不能直接套用二力杆结论。',
'pr:014':r'图取最低点，质心速度、自转贡献和大环接触点速度都投到同一水平切线；有向速度相等给出纯滚约束。',
'pr:015':r'封闭相轨道由两条定动量直线和陡壁处的连接组成；其面积随宽度和动量相乘，缓变时才作为绝热不变量。',
'pr:016':r'两条冻结参数的椭圆面积相同，末态角振幅缩小而动量半轴增大；保持的是作用量，不能把机械能另设为不变。',
'pr:017':r'同向和反向位移分别对应软、硬两个简正模式；比较两频率之和与两个孤立振子的频率和，才得到相互作用能。',
'pr:018':r'磁场只改变动量方向；电场图中的水平推进保持 $p_y$ 不变，速度与动量平行后，几何斜率就是 $p_y/p_x$。',
}
edits={}
def add(file,pos,text):edits.setdefault(file,[]).append((pos,text))
def title_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
for item in row['questions']:
 k=item['label'].removeprefix('r2ch03:');assert k in notes
 file=item['file'];t=(B/file).read_text();block=t[item['start']:item['end']]
 start=title_end(t,item['start']+len('\\begin{'+item['kind']+'}'))
 add(file,start,'\n'+r'\FullThreeBindNextFigure{full:c03:q:'+k+'}\n')
 if not item['has_figure']:
  end=item['start']+(block.index(r'\begin{solution}')if r'\begin{solution}'in block else block.rindex('\\end{'+item['kind']+'}'))
  add(file,end,'\n\\'+qfig[k]+'\n')
for item in row['solutions']:
 k=item['label'].removeprefix('r2ch03:');text='\n'+r'\FullThreeBindNextFigure{full:c03:s:'+k+'}\n'
 if not item['has_figure']:text+='\\'+sfig[k]+'\n'
 text+=r'结合题设图~\ref{full:c03:q:'+k+r'}，解答图~\ref{full:c03:s:'+k+'}中，'+notes[k]+'\n\n'
 add(item['file'],item['start']+len(r'\begin{solution}'),text)
updates={}
for file,items in edits.items():
 old=(B/file).read_text();assert 'full:c03:'not in old;new=old
 for pos,text in sorted(items,reverse=True):new=new[:pos]+text+new[pos:]
 if file.endswith('ch03-solutions.tex'):
  anchor='解锁后车架不再转动。';assert new.count(anchor)==1
  new=new.replace(anchor,r'\FullThreeBindNextFigure{full:c03:s:pr:006:stages}'+'\n'+r'\FullThreeCartStagesS'+'\n'+r'图~\ref{full:c03:s:pr:006:stages}把解锁后的两段运动分开：先由滑动摩擦建立车轮自转，再转入轮纯滚而把手仍滑动的状态。'+'\n\n'+anchor)
 updates[file]=(old,new)
file='chapters/ch03.tex';old=(B/file).read_text();anchor=r'\input{chapters/ch03-examples.tex}';assert old.count(anchor)==1
updates[file]=(old,old.replace(anchor,anchor+'\n'+r'\input{chapters/ch03-review-figures.tex}')+'\n'+r'\let\bookcaption\FullThreeOriginalCaption'+'\n')
patch='*** Begin Patch\n'
for file,(old,new)in updates.items():
 diff=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),n=3));patch+='*** Update File: '+str(B/file)+'\n'+re.sub(r'^@@.*@@$','@@',''.join(diff[2:]),flags=re.M)
print(patch+'*** End Patch\n',end='')
