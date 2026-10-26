"""One-use placement using current inventory; emit an apply_patch patch."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='19')
F='\\FullNineteen'
qfig={f'ex:{i:02}':F+n for i,n in{1:'CapQ',2:'UniformQ',3:'PureQ',5:'SkinNumericQ',7:'DipoleQ',8:'ThomsonQ'}.items()}
qfig.update({'pr:'+k:F+n for k,n in{'gauge':'GaugeQ','polarization':'PolarQ','skin':'SkinPowerQ','pulse':'PulseQ','damping':'DampingQ','oblique':'ObliqueQ','lorentz':'LorentzQ'}.items()})
sfig={'ex:03':F+'PureS',**{'pr:'+k:F+n for k,n in{'capacitor':'CapS','shell':'ShellS','reflection':'ReflectionS','cross':'CrossS','chirp':'ChirpS','dipoles':'DipolesS','laser':'LaserS','gauge':'GaugeS','polarization':'PolarS','pulse':'PulseS','damping':'DampingS','oblique':'ObliqueS'}.items()}}
notes={
'ex:01':'题图中的充电电流固定板间电场的时间变化，解答图把测试圆与有场截面的交集区分开。半径小于$a$时只截获部分位移电流，超过$a$后有效面积不再随$r$增加。',
'ex:02':'题图给同一均匀电场和初始静止粒子，解答动量箭头对应相同机械轨道。规范变换改变正则量的表示，初始值代入后必须恢复同一个$mv_x$。',
'ex:03':'题图只画规范函数的实部，解答图把形成电场的两个复振幅贡献分别画出。它们共享同一相位、系数反向相等，非零的势因此没有产生任何真实能流。',
'ex:04':'题图以$\\vect k$表示传播、以横向箭头表示场，解答图取入射正峰值展示反射相位。反射电场向下，磁场仍向纸外，正是边界方程中$E_i-E_r$的来源。',
'ex:05':'题图规定导体占据$z>0$，解答图中的包络随深度衰减。相位前进与振幅衰减来自同一个复波数，不能独立选取两个不相容的支路。',
'ex:06':'题图只给同轴场源与电压，解答图才将径向电场、环向磁场和轴向能流联系起来。功率积分必须覆盖$a<r<b$的整个环形截面。',
'ex:07':'题图的观测极角从偶极轴量起，解答图将两个极锥覆盖的方向着色。极图半径给角功率，阴影覆盖方向的功率仍须按球面立体角加权。',
'ex:08':'题图的电子沿电场偏振轴受迫振动，解答散射图也以这条轴为极轴。先积分全部方向的辐射，再除以入射平均强度，才能得到面积量纲的截面。',
'pr:capacitor':'题图给板间轴对称模型，解答图抽出同一个薄环带。电场与磁场的贝塞尔径向函数不同，但平方积分使用相同的$2\\pi r d\\dd r$测度。',
'pr:shell':'题图的旋转面电荷给环向表面电流，解答图再叠加静电场、感生场与径向能流。壳内磁场随时间增长，能量由表面电流的负电场功输入。',
'pr:reflection':'题图给入射波、反射波和从金属指向真空的法线，解答图在入射正峰值比较表面场。两份横向电场相消、两份磁场相加，面电流及压力由这些总场决定。',
'pr:cross':'题图固定右手坐标与场方向，解答左图用可反号的经典参数给真实轨迹。右图把触零的临界线与严格穿零的区域分开，经典极限应与相对论曲线在低速处衔接。',
'pr:chirp':'题图的轨道绕共同质心，解答图将半径比例与四极幅度联系起来。两质量的贡献必须先相干相加，再按同一个轨道角频率计算辐射和能量损失。',
'pr:dipoles':'题图保留两根独立转杆的角度，解答图只画各模态的横向偶极变化。同相变化叠加，反相变化先抵消，有限间距的传播相位再给出更小的下一项。',
'pr:laser':'题图给泵浦、能级与双向腔，解答图把粒子数过程和超过阈值后的输出放在一起。两束光共同进入饱和分母，不能分别按不受限制的小信号增益放大。',
'pr:gauge':'题图给两个候选函数，解答图在$z=0$截面画出新增梯度的方向。局部无旋、无散保留原场与库仑条件，远处增长却违反衰减边界。',
'pr:polarization':'题图的两个横向分量相差四分之一周期，解答图跟随同一相位的电场端点。磁场由绕传播轴转过直角的方向确定，两者叉乘始终沿正轴。',
'pr:skin':'题图规定表面峰值与导体深度，解答图分别画振幅和热密度的衰减。沿深度积热时要对振幅平方加权，表面能流则使用含共轭的平均功率。',
'pr:pulse':'题图规定全部截获和作用时间，解答图将入射、出射场动量分别保留符号。板获得的是场动量的减少量，反射时不能只计入射部分。',
'pr:damping':'题图的机械振子在每周期仅损失少量能量，解答图把慢变振幅包络与能量包络区分开。能量正比振幅平方，所以从辐射功率求振幅率时必须除以两倍机械能。',
'pr:oblique':'题图中的入射角由实际板法线量起，解答图分别比较两束光的法向动量。截获功率与动量投影各带一个余弦，切向分量则在反射前后相同。',
'pr:lorentz':'题图的同一恢复和阻尼方程决定复极化，解答相位图以低于共振的一侧为例。正的材料虚部与正的机械耗散对应，计算时须始终使用题给的时间因子。'}
texts={};edits={};keys={}
for kind in ['questions','solutions']:
 ex=0
 for x in row[kind]:
  p=B/x['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
  if x['file'].endswith('ch19-examples.tex'):ex+=1;k=f'ex:{ex:02}'
  else:k=x['label'].split('r2ch19:')[1]
  keys[(kind,x['file'],x['start'])]=k
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
for q in row['questions']:
 p=B/q['file'];t=texts[p];k=keys[('questions',q['file'],q['start'])];pos=ge(t,q['start']+len(r'\begin{'+q['kind']+'}'))
 prefix='\n\\FullNineteenBindNextFigure{full:c19:q:'+k+'}\n'
 if k.startswith('ex:'):prefix+='\\label{r2ch19:'+k+'}\n'
 edits[p].append((pos,pos,prefix))
 if k=='ex:06':
  i=t.index(r'\ChNineteenCoaxFlow',pos,q['end']);edits[p].append((i,i+len(r'\ChNineteenCoaxFlow'),F+'CoaxQ'))
 elif not q['has_figure']:
  stop=t.find(r'\begin{solution}',pos,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',pos,q['end'])
  assert k in qfig,k;edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for sol in row['solutions']:
 p=B/sol['file'];k=keys[('solutions',sol['file'],sol['start'])];prefix='\n\\FullNineteenBindNextFigure{full:c19:s:'+k+'}\n'
 if not sol['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c19:q:'+k+'}与解答图~\\ref{full:c19:s:'+k+'}，'+notes[k]+'\n\n'
 pos=sol['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,v in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+v+t[b:]
 for label,old,new in [('interface-power-solution','ChNineteenInterface','FullNineteenInterfaceS'),('dipole-cone-solution','ChNineteenRadiationPattern','FullNineteenConeS'),('thomson-solution','ChNineteenRadiationPattern','FullNineteenThomsonS')]:
  t=t.replace('\\ChNineteenSolutionDraw{r2ch19:fig:'+label+'}{\\'+old+'}','\\ChNineteenSolutionDraw{r2ch19:fig:'+label+'}{\\'+new+'}')
 t=re.sub(r'(\\bookcaption\{[^\n]+)(\}\s*\n\\label\{([^}]+)\})',lambda m:m[1]+r'\label{'+m[3]+'}}',t)
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
