"""One-use chapter twelve figure placement and actual caption binding patch."""
from pathlib import Path
import json,re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='12')
qfig={f'ex:{i:02}':r'\FullTwelve'+n+'Q'for i,n in enumerate(['Ice','Piston','Dew','IcePressure','Cooker','Maxwell','Nucleation','Triple'],1)}
qp={1:'Vaporization',4:'Compression',5:'HumidCompression',6:'ConstantPressure',8:'DeepBubble',9:'AirCooker',11:'NormalMelt',12:'SaturationFit',13:'Helium',14:'Latent',15:'Critical',16:'WrongLevel',17:'Droplets',18:'PressureShift'}
qfig.update({f'pr:{i:02}':r'\FullTwelve'+n+'Q'for i,n in qp.items()})
sfig={f'ex:{i:02}':r'\FullTwelve'+n+'S'for i,n in [(3,'Dew'),(4,'IcePressure'),(6,'Maxwell'),(7,'Nucleation')]}
sp={1:'Vaporization',2:'IceMix',3:'Rigid',4:'Compression',5:'HumidCompression',6:'ConstantPressure',7:'WetDry',8:'DeepBubble',9:'AirCooker',10:'HeatEngine',11:'NormalMelt',12:'SaturationFit',13:'Helium',14:'Latent',18:'PressureShift'}
sfig.update({f'pr:{i:02}':r'\FullTwelve'+n+'S'for i,n in sp.items()})
notes={
'ex:01':r'题图把冰与温水的质量、初温分开，解答图以同一个能量尺度标出冰升温和熔化的边界；超过全部熔化所需的热量后，余热才给合并后的全部水升温。',
'ex:02':r'题图的外载和热源固定共同压强、温度，解答图中的活塞高度按总体积加倍而液量减少；两端的平均摩尔体积先进入杠杆关系，差值再给汽化量。',
'ex:03':r'题图为固定容积的密闭空气，解答图中只有标为定容的路径属于实际凝结前过程；达到交点后，剩余水汽沿饱和条件变化，差额成为液水。',
'ex:04':r'题图用同一外压维持固液平衡，解答图的负斜率来自液水摩尔体积小于冰；熔化方向的体积差和潜热方向同时带入克拉珀龙关系。',
'ex:05':r'题图给的是高山外压与阀的固定压差，解答图仍以锅内外两个边界定义表压；二者相加才得到用于纯蒸气沸腾条件的绝对压强。',
'ex:06':r'题图的回折曲线只给数学状态方程，解答图的水平线还必须使完整的正负面积相消；最外两根是共存端点，中根是机械不稳定的均匀态。',
'ex:07':r'题图的小液滴同时引入界面与凝聚体积，解答图中表面项先占优势、体积项随后占优势；曲线顶点对应临界半径，越过后增大才降低自由能。',
'ex:08':r'题图让固相、液相分别与同一蒸气交换物质，解答图中的两条直线使用相同压强基准；交点给三相状态，各自斜率再给同一端态下的潜热。',
'pr:01':r'题图的活塞外移使汽化过程有正的体积功，解答能流图把输入潜热分给内能增量和外功；初液体体积虽小，仍按题目数值保留。',
'pr:02':r'题图分别给低温冰和温水的初态，解答图先扣除冰升到熔点的显热；余下25.0 kJ只能熔化部分冰，因此末温由两相共存固定。',
'pr:03':r'题图的液层标为可能存在，解答图将两种总水量分开；达到饱和所需的蒸气质量相同，只有足够多的总水量才能留下液水并锁定分压。',
'pr:04':r'题图只给可动边界和初末容积，解答图沿箭头由纯蒸气双曲线走向饱和平台；平台开始后气相粒子数减少，不能再沿原双曲线压缩。',
'pr:05':r'题图同时包含不凝结的干空气与可能凝结的水汽，解答图的平台只表示水汽分压；干空气仍按体积反比升压，最终总压须将两项相加。',
'pr:06':r'题图允许空气包在恒外压下收缩，解答图分别终止两条凝结前路径于各自露点；定容路径的水汽分压更低，故需要冷却到更低温度才凝结。',
'pr:07':r'题图的湿球通过蒸发与通风降低温度，解答图从湿球饱和值减去标定修正；求相对湿度时分母却是干球温度下的饱和压强。',
'pr:08':r'题图以液面和泡心之间的竖直距离定义深度，解答图先用液柱压强确定外液压力；单个液气界面的曲率压差再加到外液压强上。',
'pr:09':r'题图的干空气被固定在不变的气体空间，解答图将干空气分压直线与饱和蒸气压曲线相加；总压达到200 kPa时，水汽只占其中一部分。',
'pr:10':r'题图的热水温度连续下降而冰水停在熔点，解答图给全过程累计能量流；从热水取走的总热减去可逆功后，才是用于熔冰的热量。',
'pr:11':r'题图的固液共存承受新增压强，解答图显示熔点随压强升高；正的熔化体积差使体积较小的固相在高压下更有利。',
'pr:12':r'题图先标已测的两个饱和状态，解答图用关于温度倒数的积分关系插值；真实的压强对温度曲线弯曲，不能直接在两端压强之间作算术平均。',
'pr:13':r'题图给两个独立的氦沸腾状态，解答图把相同压强单位下的比值转为对数差；温度倒数的横向间隔决定有效潜热，而不是温度本身的差。',
'pr:14':r'题图中的两相沿同一共存线变温，解答图将这一步拆成定压温变和定温压变；两方向的焓贡献相减后，才得到潜热沿共存线的全导数。',
'pr:15':r'题图的总体积随活塞变化，解答曲线的横轴则是摩尔体积与参数 $b$ 的比；水平切线与曲率变号在同一状态成立，确定临界温度与摩尔体积。',
'pr:16':r'题图先固定水平线0.600，解答图上的两外根虽均为负斜率，正负面积却没有抵消；因此局部机械稳定与两相化学平衡不能等同。',
'pr:17':r'两图均按实际半径比画两滴，解答图中的蒸气迁移由环境分压夹在两个平衡值之间决定；小滴看到未饱和环境，大滴却看到过饱和环境。',
'pr:18':r'题图的外加气体通过总压强作用于液体，解答图把这一压强增量转换为液相化学势增量；蒸气分压则通过对数变化与它匹配。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):return it['label'].split('r2ch12:')[1]
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));depth=1;j=start+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else -1
  j+=1
 k=key(q);edits[p].append((j,j,'\n\\FullTwelveBindNextFigure{full:c12:q:'+k+'}\n'))
 if k=='pr:04':
  i=t.index(r'\rTwoTwelveCompression',j,q['end']);edits[p].append((i,i+len(r'\rTwoTwelveCompression'),qfig[k]))
 elif not q['has_figure']:
  assert k in qfig;stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end']);edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 prefix='\n\\FullTwelveBindNextFigure{full:c12:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c12:q:'+k+'}与解答图~\\ref{full:c12:s:'+k+'}，'+notes[k]+'\n\n'
 if s['bare']:
  edits[p].append((s['start'],s['start'],'\n\\begin{solution}'+prefix));edits[p].append((s['end'],s['end'],'\n\\end{solution}\n\n'))
 else:
  pos=s['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
p=B/'chapters/ch12.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if p.name=='ch12.tex':
  t=t.replace(r'\input{chapters/ch12-diagrams.tex}',r'\input{chapters/ch12-diagrams.tex}'+'\n'+r'\input{chapters/ch12-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullTwelveOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
