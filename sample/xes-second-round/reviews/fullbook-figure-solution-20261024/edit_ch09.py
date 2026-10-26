"""Print the one-use chapter nine binding patch from a fresh inventory."""
from pathlib import Path
import json,difflib,re
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='09')
qfig={'ex:001':r'\figHeatSpring','ex:002':r'\figHeatPartition','ex:003':r'\FullNineLoadQ','ex:004':r'\figHeatMixture','ex:005':r'\FullNinePolyQ','ex:006':r'\figHeatFillTank','ex:007':r'\FullNineNozzleQ','ex:008':r'\figHeatShield','pr:009':r'\figHeatThermalNetwork'}
qfig.update({f'pr:{i:03}':r'\FullNine'+name+'Q' for i,name in [(2,'Random'),(3,'Cv'),(5,'Mix'),(7,'Work'),(10,'Sphere'),(11,'Atmos'),(12,'Area'),(13,'Pitot'),(14,'Fill')]})
sfig={f'ex:{i:03}':r'\FullNine'+name+'S' for i,name in [(3,'Load'),(7,'Nozzle')]}
sfig.update({f'pr:{i:03}':r'\FullNine'+name+'S' for i,name in [(1,'Paths'),(2,'Random'),(3,'Cv'),(5,'Mix'),(6,'Steps'),(7,'Work'),(8,'Spring'),(10,'Sphere'),(11,'Atmos'),(12,'Area'),(13,'Pitot'),(14,'Fill'),(15,'Piston'),(16,'Shell')]})
notes={
 'ex:001':r'题图的弹簧力随活塞位移增加，解答图将同一约束变为 $p$--$V$ 直线；曲线下的功已包含外压功与弹簧储能，不能再重复相加。',
 'ex:002':r'题图只向 $A$ 室输入热，解答图中的 $B$ 室体积按绝热压缩结果缩小；隔板两侧等压，但不传热，所以两室末温不必相等。',
 'ex:003':r'题图的恒力与大气压力共同作用于活塞，解答阴影计算它们输入的总功；横向外载线不代表过程中气体处处具有同一个平衡压强。',
 'ex:004':r'题图中两气体原来分别占据一室，解答图表示撤板后的共同体积；末态各分压都用总体积，终温由两组分的总定容热容加权求出。',
 'ex:005':r'题图只给实际多方路径，解答图另加可逆绝热线作比较；实线膨胀的面积较大，内能减少仍不足以供给全部外功，差额由吸热补足。',
 'ex:006':r'题图中物质经阀流入刚性罐，解答图仍以同一个固定罐为控制体；输入能量按气源焓计算，罐内最后的储能按内能计算。',
 'ex:007':r'题图以近静止气源定义停滞状态，解答直线把同一总焓分为静焓与动能；出口马赫数给两份能量的比例，再由等熵条件求静压。',
 'ex:008':r'题图有三个真空间隙，解答图的四次方温度逐段下降同一个量；每层屏的两个净功率相等，使各间隙通过相同热流。',
 'pr:001':r'题图的两条有向折线在解答图中围成矩形；高压路径比低压路径多做的功就是阴影面积，而两条路径的端点内能差完全相同。',
 'pr:002':r'题图的小箭头表示质心系随机速度，解答图将整体动能与随机平动内能分列；全部停止且无能量流失时，前者的减少恰等于后者增加。',
 'pr:003':r'题图给热容随温度的直线，解答图的绝热曲线则由热容除以温度后的积分生成；内能差与体积比使用不同被积函数，不能互相替代。',
 'pr:004':r'题图的小孔让粒子从容器单向逸出，解答图沿着剩余粒子数减少的方向降温；带走的能量按穿孔通量加权，超过容器内随机抽样的平均能量。',
 'pr:005':r'题图中的两组分已共享体积和温度，解答图只画这一公共温度的微小变化；公共温升与两分压的固定比例必须同时满足。',
 'pr:006':r'题图纵轴是分级外载，解答图比较相同初态和最终外压下的总功；每一阶段都用初末能量方程，不能把有限外载台阶当作可逆绝热线。',
 'pr:007':r'题图把轴与导线两种输入穿过的边界画清，解答箭头都指向包括内部部件的整体；只取气体时，电热丝传热与搅拌机械功还需按小边界分别记录。',
 'pr:008':r'题图中活塞上升会进一步压缩上方弹簧，解答图先用一对竖直力求 $pS=kh$；同一高度再通过体积连接气体内能与弹簧势能。',
 'pr:009':r'题图的热导连接两个有限热容物体，解答曲线在能量加权约束下从两侧趋于同一温度；两条温度曲线的变化幅度与各自热容成反比。',
 'pr:010':r'题图中外向箭头表示净辐射输出，解答两曲线用同一参考时间比较半径；储能随半径三次方增长而辐射面积只随平方增长，故大球降温较慢。',
 'pr:011':r'题图给环境温度剖面，解答图的振动来自气团与环境的温差；上移气团更冷、更密，才有指向原高度的浮力回复项。',
 'pr:012':r'题图的两个收缩段分别处于亚声速和超声速分支，解答图逐项保留相对变化的符号；速度的变化再通过欧拉式和能量式决定静压与静温。',
 'pr:013':r'题图中的迎流口将气体停住，解答曲线用压强增量放大显示两种公式的差；题目误差仍除以完整的准确停滞压强，不能改除较小的增量。',
 'pr:014':r'题图保留罐内原有气体，解答图只给新增粒子乘入口焓；原有内能应从末态储能中减去，不能把这道题当成初始真空。',
 'pr:015':r'题图中气体在活塞下方，解答图只画相对平衡态新增的力；活塞上移使气体膨胀降压，新增向下合力就是气体弹性的回复力。',
 'pr:016':r'题图中的内球与外壳面积不同，解答能流图在壳处连接同一个净功率；球到壳按内球面积计算，壳到环境按外壳面积计算。'}
texts={};edits={}
for item in row['questions']+row['solutions']:
 p=B/item['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(item):
 if item['label']:return item['label'].split('r2ch09:')[1]
 n=re.findall(r'\\subsection\*\{练9\.(\d+)',texts[B/item['file']][:item['start']])[-1]
 return f'pr:{int(n):03}'
for q in row['questions']:
 p=B/q['file'];t=texts[p];i=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));d=1;j=i+1
 while d:
  if t[j]in'{}'and t[j-1]!='\\':d+=1 if t[j]=='{'else-1
  j+=1
 k=key(q);assert q['has_figure']or k in qfig
 edits[p].append((j,'\n\\FullNineBindNextFigure{full:c09:q:'+k+'}\n'))
 if not q['has_figure']:
  stop=t.find(r'\begin{solution}',j,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end'])
  edits[p].append((stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 pos=s['start']+len(r'\begin{solution}');prefix='\n\\FullNineBindNextFigure{full:c09:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c09:q:'+k+'}与解答图~\\ref{full:c09:s:'+k+'}，'+notes[k]+'\n\n';edits[p].append((pos,prefix))
p=B/'chapters/ch09.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for i,addition in sorted(edits[p],key=lambda x:x[0],reverse=True):t=t[:i]+addition+t[i:]
 if p.name=='ch09.tex':
  t=t.replace(r'\input{chapters/ch09-diagrams.tex}',r'\input{chapters/ch09-diagrams.tex}'+'\n'+r'\input{chapters/ch09-review-figures.tex}');t+='\n\\let\\bookcaption\\FullNineOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
