"""One-use placement with fresh inventory; print a patch, never write sources."""
from pathlib import Path
import re,json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='18')
F='\\FullEighteen'
qfig={f'ex:{i:02}':F+s for i,s in{2:'ChangingQ',3:'SolenoidQ',5:'RLQ',6:'MutualQ',7:'CapQ',8:'CylinderQ'}.items()}
qfig.update({'pr:'+k:F+s for k,s in{'dipole':'DipoleQ','variable':'VariableQ','series':'SeriesQ','pulse':'PulseQ'}.items()})
sfig={f'ex:{i:02}':F+n for i,n in{1:'RodS',4:'DiskS',5:'RLS',6:'MutualS',8:'CylinderS'}.items()}
sfig.update({'pr:'+k:F+n for k,n in{'rolling':'RollingS','accelerator':'AcceleratorS','shunt':'ShuntS','parallel':'ParallelS','transfer':'TransferS','rc':'RCS','rod':'RodTransientS','disk':'DiskS','dipole':'DipoleS','variable':'VariableS','series':'SeriesS'}.items()})
repl={'ex:01':(r'\ChEighteenRod',F+'RodNoLQ'),'ex:04':(r'\ChEighteenDisk',F+'DiskQ'),'pr:rod':(r'\ChEighteenRod',F+'RodWithLQ')}
notes={
'ex:01':'题图把磁场法向定为向纸外，解答图另画实际顺时针电流。沿逆时针回路计算得到的负号，与杆上向下电流及向左磁力是同一个方向关系。',
'ex:02':'两图采用相同逆时针正向，虚线与实线分别表示较早、较晚的边界。解答图把面积扩大和磁场减弱分开，二者进入磁通总导数时的符号相反。',
'ex:03':'题图的测试圆环包围整个螺线管截面，解答图则给出场增强时的顺时针电场。圆环半径进入环量长度，螺线管半径进入非零磁通面积，二者不能混同。',
'ex:04':'题图保持轴心与圆缘开路，解答图中的局部运动速度、径向磁驱动和静电场逐项对应。开路平衡消去总驱动力，却留下可测的端点电势差。',
'ex:05':'题图中的同一串联电流同时决定电阻热和电感磁能，解答图按同一能量尺度绘出三条曲线。输入功要对电流积分，焦耳热要对电流平方积分。',
'ex:06':'题图给同向磁矩和增大的轴线间距，解答图把线圈2截获的小面积磁通单独标出。互感的几何导数给动生项，若源电流改变才另加互感的时间驱动项。',
'ex:07':'题图与解答图采用相同的电容上极板正向。流入正极板的电流为$C\\dot U_C$，其正负由旧电压与新源电压的差决定。',
'ex:08':'题图限定只求壳内区域，解答图以环带表示积分测度。轴向场均匀，环向电场却正比于半径，因此两种能量使用不同的径向权重。',
'pr:rolling':'题图的接触点由相切几何确定，解答图从该点画出摩擦和法向力。水平、竖直动量的惯性系数不同，必须分别投影后才能求纯滚动加速度及法向反力。',
'pr:cube':'题图的十二条实线杆保持原来的连接，解答三构形图按同一线性映射变形。最长时多个杆共线，压缩时$A,G$重合；这些几何重合均不增加电路接点。',
'pr:frozen':'题图区分冷却高度$a$与悬浮高度$b$，解答图把实际偶极子和两个镜像放在同一竖直轴上。随动反向镜像抵消当前法向场，固定同向镜像恢复初始冻结分布。',
'pr:accelerator':'题图中内外筒限定径向场区，解答剖面采用指定的外筒轴向场边界。给定电流变化决定剖面之差，外边界还可整体平移它，进而改变小球的总冲量。',
'pr:shunt':'题图的$R$支路在两次切换中都保持闭合，解答曲线各从自身的旧稳态出发。连续的是电感电流，新的等效电阻立即改变了端口电压。',
'pr:parallel':'题图的两线圈端电压相同，解答图将从零磁链建立的电流比例标在各支路上。主回路断开后的总电流约束与支路差磁链约束是两条不同关系。',
'pr:transfer':'题图给两个互感LC回路，解答曲线选用允许严格转移的一组参数。目标时刻不仅$q_1=0$，两个电荷曲线的斜率也都必须为零，才能使两电流同时消失。',
'pr:rc':'题图的节点$A$是四条有向支路的共同节点，解答曲线以相等电阻说明电容在初始瞬间向新增支路供电。曲线随时满足同一个KCL，而电容电压由初值连续过渡。',
'pr:rod':'题图中的自感使电流成为独立储能变量，解答曲线同时展示速度与电流的衰减振荡。磁力项与电动势项使用同一$Bl$，相乘后机械功与电路功才能相互抵消。',
'pr:disk':'题图中的电刷固定，圆盘材料仍在转动；解答局部图给出径向驱动力。接负载后，同一径向电流既进入欧姆关系，又对盘轴产生制动转矩。',
'pr:dipole':'题图的正法向与磁矩均沿$+z$，解答曲线用零自感匀速示例区分偶函数磁通与换向电流。有限自感的一般积分电量仍由两个端态磁链之差确定。',
'pr:variable':'题图将同一自感变化放在两种约束下，解答图把恒流源的输入分成磁能和机械输出。改用恒磁链时，电流随自感变化，必须重新计算两个端态的场能。',
'pr:series':'题图的同名端建立互感参考约定，解答图比较两种串联电流的相对符号。自能始终为正，互能项随相对绕向改变符号。',
'pr:pulse':'题图给有限持续时间的源，解答图在撤源时刻保持电流连续。前段建立磁能，后段将剩余磁能全部耗散，所以全程热等于有限的源输入功。'}
texts={};edits={};keys={}
for kind in ['questions','solutions']:
 ex=0
 for x in row[kind]:
  p=B/x['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
  if x['file'].endswith('ch18-examples.tex'):ex+=1;k=f'ex:{ex:02}'
  else:k=x['label'].split('r2ch18:')[1]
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
 prefix='\n\\FullEighteenBindNextFigure{full:c18:q:'+k+'}\n'
 if k.startswith('ex:'):prefix+='\\label{r2ch18:'+k+'}\n'
 edits[p].append((pos,pos,prefix))
 if k in repl:
  old,new=repl[k];i=t.index(old,pos,q['end']);edits[p].append((i,i+len(old),new))
 elif not q['has_figure']:
  stop=t.find(r'\begin{solution}',pos,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',pos,q['end'])
  assert k in qfig,k;edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for sol in row['solutions']:
 p=B/sol['file'];k=keys[('solutions',sol['file'],sol['start'])];prefix='\n\\FullEighteenBindNextFigure{full:c18:s:'+k+'}\n'
 if not sol['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c18:q:'+k+'}与解答图~\\ref{full:c18:s:'+k+'}，'+notes[k]+'\n\n'
 pos=sol['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,txt in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+txt+t[b:]
 t=re.sub(r'(\\bookcaption\{[^\n]+)(\}\s*\n\\label\{([^}]+)\})',lambda m:m[1]+r'\label{'+m[3]+'}}',t)
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
