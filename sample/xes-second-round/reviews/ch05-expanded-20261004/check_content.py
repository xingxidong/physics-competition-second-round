from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];ROOT=B.parents[1]
src=(H/'source/student.txt').read_text();now=(B/'chapters/ch05-theory.tex').read_text()
han=lambda t:len(re.findall('[\u4e00-\u9fff]',re.sub(r'%[^\n]*','',t)))
bounds=[0,src.index('1. 有效势能法'),src.index('2. 比耐方程法'),src.index('5.2\n万有引力下天体运动\n万有引力即'),len(src)]
nb=[0,now.index(r'\subsection{有效势能'),now.index(r'\subsection{比耐'),now.index(r'\section{平方反比'),len(now)]
volume=[]
for i,name in enumerate(['有心力、守恒量与两种问题','有效势、稳定性与积分','比耐变换','开普勒轨道']):
 a,b=han(src[bounds[i]:bounds[i+1]]),han(now[nb[i]:nb[i+1]])
 assert b>=a,(name,a,b);volume.append(dict(module=name,source_han=a,current_han=b))
# The descriptions below were manually reconciled with the extracted original pages and figures.
rows=[
(99,'paragraph','保守有心力、V(R)、固定/近似固定中心、二体与弹簧例子','有心力的定义首先'),
(99,'formula','由两体方程转到相对坐标，外力固定与孤立约化的区别','以孤立二体为例'),
(99,'formula','平面内极坐标牛顿方程；修正原横向负号','r2ch05:eq:002'),
(99,'paragraph','运动平面与角动量；补h=0退化条件','若 $L=0$'),
(100,'formula','比角动量与面积速度','r2ch05:eq:003'),
(100,'formula','哈密顿量即能量及能量的一阶积分','能量也可写成哈密顿量'),
(100,'paragraph','轨迹r(theta)与运动r(t),theta(t)的区别','“求出轨迹”和“求出运动”'),
(100,'paragraph','切向初态、吸引与束缚、稳定性','当 $v_{r0}=0$'),
(100,'paragraph','散射初态、瞄准距离、时间反演及出射对称性','散射的入射参数'),
(100,'paragraph','长程/短程限制及量子、光线偏折的对应问题','由束缚能级或散射截面'),
(100,'figure','图5.1两面板，r0,v0；b,入/出速度与chi','r2ch05:fig:001'),
(100,'formula','用L消去角速度，定义有效势','r2ch05:eq:004'),
(101,'proof','离心势一、二阶导数和势阱稳定条件','将离心项逐次求导'),
(101,'formula','幂律势与n=-1对数势脚注','r2ch05:eq:006'),
(101,'proof','圆轨道半径与n+3稳定性判据','r2ch05:eq:007'),
(101,'paragraph','n=-3等角动量临界、缺乏回复、向内/向外支；补足初态条件','临界幂律 $n=-3$'),
(101,'figure','图5.2三面板，P、远处Q、r1/r2及能量线','r2ch05:fig:002'),
(101,'paragraph','局部稳定与有限能量束缚范围分别判断','还须区分局部稳定'),
(102,'formula','径向周期与近远心间转角积分','r2ch05:eq:008'),
(102,'paragraph','端点瑕积分；补不稳定重根导致对数发散的例外','普通转折点处'),
(102,'formula','散射初态h=bv,E=mv²/2以及角积分','r2ch05:eq:009'),
(102,'paragraph','n<-1才有有限无穷远势；原n>=-1相反文字修正','在幂律力中'),
(102,'proof','不先反演时的r(theta)导数与非线性轨迹方程','先不作倒数变换'),
(103,'proof','反演的一、二阶导数与平方项消去','作反演 $r=1/u$'),
(103,'formula','比耐方程及从角度恢复时间','r2ch05:eq:010'),
(103,'paragraph','引力与库仑力、有符号参数','平方反比排斥力'),
(103,'formula','比耐法开普勒解及p=h²/G','r2ch05:eq:012'),
(103,'proof','另一条有效势能积分、配方、分离变量的完整路线','用有效势积分独立求出轨道'),
(104,'formula','p,e与E,h；椭圆/抛物线/双曲线能量符号和半长轴','r2ch05:eq:013'),
(104,'proof','面积速度与开普勒第三定律','r2ch05:eq:014'),
(104,'paragraph','从初态求守恒量再求轨道参量、初始位置与过程量','从给定初态到轨道参数与经过时间'),
]
texts={p.name:p.read_text() for p in (B/'chapters').glob('ch05*.tex')};locations=[]
for page,typ,description,anchor in rows:
 found=[]
 for name,text in texts.items():
  if anchor in text:found.append(dict(file='chapters/'+name,line=text[:text.index(anchor)].count('\n')+1))
 assert found,(page,anchor);locations.append(dict(source='student',physical_page=page,type=typ,description=description,locations=found,review='manual_content_comparison_plus_location_check'))
for i,page in enumerate([40,40,41,41,42,43],1):
 label=f'r2ch05:pr:{i:03}';assert label in texts['ch05-practice.tex']
 assert f'\\ref{{{label}}}' in texts['ch05-solutions.tex']
 locations.append(dict(source='practice',physical_page=page,question=i,target=label,review='original wording, subquestions and mathematical data compared; solution expanded'))
alltex='\n'.join(texts.values());assert alltex.count(r'\begin{solution}')==11;assert alltex.count(r'\begin{examplebox}')==5;assert alltex.count(r'\begin{practicebox}')==6
assert r'\includegraphics' not in alltex
for name,text in texts.items():assert not any(ord(c)<32 and c not in '\t\n\r' for c in text),name
result=dict(status='passed',volume=volume,source_objects=locations,source_figures={'student':['5.1: two panels','5.2: three panels'],'practice':['40: Halley perihelion view']},examples=5,practices=6,solutions=11,limits='字数下限及锚点定位只是辅助；内容判断见逐项说明，新增例题和图数未抵扣理论字数。')
(H/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(volume)
