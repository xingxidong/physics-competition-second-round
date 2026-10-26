"""One-use placement; emit patch only, never write source files directly."""
from pathlib import Path
import json,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='20')
notes_ex=[
'串联电感在直流、基波和三次谐波下分别呈现不同阻抗；图中同一个$i(t)$是这三种响应的时域和。',
'输出节点同时向$C$与$R_L$分流，因此时间常数中的电阻是从电容端看进去的$R\\parallel R_L$。',
'电感后的节点才是电阻与电容的共同电压，输入电压还包含串联电感压降。',
'源端$Z_s$与负载$Z_L$串联共用电流，负载的实部单独决定其有功功率。',
'同一串联电流经过三个元件，电流最大只要求总电抗相消，电容电压还要乘自己的容抗。',
'电阻$r$与线圈$L$处在同一支路，其实导纳也随频率变化，不能只凭虚部消失寻找幅值峰。',
'原边实内阻位于变压器之前，副边电压应由扣除该内阻压降后的$U_1$再按匝比换算。',
'方波在每半周期保持恒压，跨越电压跳变时应连续的是电感电流。',
'开关使初始电流固定为零，接通相位只改变稳态电流在这一时刻的取值。',
'副边闭合支路的损耗经互感反映到原边，原边电容只能补偿总电抗，不能单独完成有功匹配。']
notes_pr=[
'负载的上端电压与流入该端的电流采用关联方向，两相量的夹角才是功率因数角。',
'并联漏电导与电容的端电压相同，等效串联模型应保持整个端口阻抗相等。',
'两支路跨接同一电压，故应先相加复功率，再用该共同电压还原干路电流。',
'三条支路上的电压相同，电感与电容的正交电流可在干路相消。',
'串联电流决定磁能，电容电压决定电能；谐振时二者交替变化而总储能不变。',
'输出跨在$R$两端，分压式的分子应是$R$，而非电容阻抗。',
'两行都采用向右的串联电流，第二线圈点位的翻转只改变互感交叉项。',
'电感之后的输出节点与电容相接，添加$R_L$后必须保留新增的输出分流。',
'第一节点向第二级供给的电流$I_{12}$不为零，两级之间没有理想缓冲。',
'输出只取电容电压，电流峰的频率条件不能代替电容分压函数的极值条件。',
'待测二端口的直流通路与交流奇点分别提供拓扑信息，参数只能在拓扑确定后求出。',
'负载被限制在实电阻轴上，电流中仍保留源电抗$X_s$。',
'输入节点经左电阻及串联$C,R$两支路分流，输出取右电阻两端且没有外接负载。',
'频谱中的三次电流分量没有同频电压与它交换平均有功，却仍增加电流的均方值。',
'可调匝比改变源端所见的$n^2R_L$，两个绕组之间传递的平均功率相等。',
'电容电荷和电感电流均从零开始，完整解必须同时满足两个独立初值。',
'外部电阻与$R\\parallel L$串联，电感输出就是并联部分两端的电压。',
'并联电容与负载共享恒定端电压，串联电容则与原负载共同分配源电压，两种约束须分别求解。',
'磁路长度决定电感，每匝导线长度与导线截面积决定铜阻，三者不能混作同一长度尺度。',
'两个T网络共用输入、输出节点，内部电压$V_a,V_b$虽不相接，仍通过共同端口相互加载。',
'输入端位于首只电感之前，必须选取能量向右传播或电压向右衰减的根。',
'各二极管和电容起初互不相连，连接图须明确共同地与浮置副边的不同参考电势。',
'两电流都流入点端，互感项为$+M$，这决定同相模式的有效电感为$L+M$。',
'展开后电刷在$x_b=\\ell\\xi$抽取全部漏电流，窄缝两端的电流由缝电容充电方向确定。']
texts={};edits={}
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
for kind in['questions','solutions']:
 counts={}
 for x in row[kind]:
  p=B/x['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
  typ='ex'if p.name=='ch20-examples.tex'else'pr'
  counts[typ]=counts.get(typ,0)+1;n=counts[typ];key=f'{typ}:{n:02}'
  if kind=='questions':pos=ge(texts[p],x['start']+len('\\begin{'+x['kind']+'}'));v='\n\\FullTwentyBindNextFigure{full:c20:q:'+key+'}\n'
  else:
   pos=x['start']+len(r'\begin{solution}');v='\n\\FullTwentyBindNextFigure{full:c20:s:'+key+'}\n'
   marker='\\AC'+('Ex'if typ=='ex'else'Pr')+'S{'+str(n)+'}'
   at=texts[p].index(marker,pos,x['end'])+len(marker)
   note=(notes_ex if typ=='ex'else notes_pr)[n-1]
   edits[p].append((at,at,'\n从题设图~\\ref{full:c20:q:'+key+'}可见，'+note+'下面结合解答图~\\ref{full:c20:s:'+key+'}列式计算。\n'))
  edits[p].append((pos,pos,v))
print('*** Begin Patch')
for p,old in texts.items():
 t=old
 for a,b,v in sorted(edits[p],reverse=True):t=t[:a]+v+t[b:]
 t=t.replace(r'\ACPhases{90}{89.42704}{\ii\omega M}{Z_t}{两箭头均按相同模归一\\相位差$\vartheta=.01\,\mathrm{rad}$\\几乎重合的方向仍须保留相位误差\\匹配范围仅为开路转移阻抗}',r'\FullTwentyMutualPhase')
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
