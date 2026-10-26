"""One-use chapter thirteen question/solution figure binding patch; print only."""
from pathlib import Path
import json,re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='13')
qnames=['ExOne','Gaussian','Dice','Oxygen','Effusion','Gravity','Degenerate','Frequency','ThreeStates','Photon']
qfig={f'ex:{i:02}':r'\FullThirteen'+n+'Q'for i,n in enumerate(qnames,1)}
qp={1:'PrOne',2:'Sphere',3:'Uniform',4:'Correlated',5:'Count',6:'Joint',7:'Refine',8:'Five',9:'Fluctuation',10:'Tail',11:'Plane',12:'Mixture',13:'TwoWay',14:'Oscillator',16:'FiniteColumn',17:'Cubic',18:'TwoLevel',20:'Gap'}
qfig.update({f'pr:{i:02}':r'\FullThirteen'+n+'Q'for i,n in qp.items()})
sp={1:'PrOne',2:'Sphere',3:'Uniform',4:'Correlated',5:'Count',6:'Joint',7:'Refine',8:'Five',9:'Fluctuation',11:'Plane',12:'Mixture',14:'Oscillator',15:'Walk',16:'FiniteColumn',17:'Cubic',18:'TwoLevel',19:'Zipper'}
sfig={f'pr:{i:02}':r'\FullThirteen'+n+'S'for i,n in sp.items()}
notes={
'ex:01':r'题图按取出顺序区分两次事件，解答树中第二层的分母已变为五；到达同一末颜色的互斥分支先相乘再相加，条件概率则只保留已知的第一层分支。',
'ex:02':r'题图的高斯速度包含正负两侧，解答图的能量却只在正半轴；同一能量由两支贡献，雅可比产生的反平方根奇点须用面积判断归一性。',
'ex:03':r'题图的六根柱高是完整结果的概率，解答图将奇偶两组分别细分；组内的条件权重要除以组概率，而组内熵再乘回进入该组的概率。',
'ex:04':r'题图的蓝色条带只标区间，解答图才用速率密度的阴影面积赋予它概率；温度与摩尔质量先决定速度尺度，不能把端点密度直接当成计数。',
'ex:05':r'题图的小孔外侧为真空，解答图比较容器随机样本与穿孔样本；后者多一个速率权重，因此其二阶矩给出的携出平动能较高。',
'ex:06':r'题图以底部为高度零点，解答图中的指数由向上的势能增长决定；求随机粒子的高度时，还要把数密度曲线按整根等截面气柱归一化。',
'ex:07':r'两图把三个简并激发态画在同一能量高度；它们分别参与态数求和，故整个激发能级的概率含三倍因子，而非仅有一个激发态。',
'ex:08':r'题图只固定两个频率端点，解答图在温度和频率平面区分两条路径；绝热斜线保留温频比，等温水平线则必须向热库排热。',
'ex:09':r'题图中的三个非简并状态对应三个独立概率，解答柱图给出满足两项约束的最大熵权重；相邻能级的同一指数比由平均能量条件确定。',
'ex:10':r'题图的小孔与壁面面对同一各向同性光场，解答图的入射和反射方向保持相等夹角；到达频率带一个法向投影，反射法向动量再带另一个。',
'pr:01':r'题图固定不放回的取样条件，解答图把四条颜色路径放入联合表；行和与列和给边缘概率，而已知第二次为红时只在对应一列内重新归一化。',
'pr:02':r'题图按球面面积取样，解答图把锥体边界变为方向余弦区间；投影的雅可比抵消球面面元中的正弦因子，阴影矩形面积才是锥体概率。',
'pr:03':r'题图是有限速度区间上的均匀密度，解答图显示平方变换后的反平方根密度；两端速度对应同一能量上界，两条分支共同保证总概率为一。',
'pr:04':r'题图中的各次测量彼此正相关，解答图将协方差分成对角和非对角两类；平均的方差按所有有序项求和，不能只保留一百个对角项。',
'pr:05':r'题图的分组只记录粒子是否入区间，解答图将其转成零一变量；单粒子方差为进入与不进入概率的乘积，近独立才允许总方差直接相加。',
'pr:06':r'题图给定每格联合权重，解答图另标行和、列和及独立比较分布；互信息比较的是每格实际概率与两个边缘概率的乘积。',
'pr:07':r'两图只把A组分成两个新结果，B保持原样；新增条件熵来自A组内部，必须乘进入A组的二分之一权重。',
'pr:08':r'题图保留五个允许状态，解答图的等高柱对应熵上限；删去一个真实零概率状态会减少可用状态数，有限样本未出现却没有改变允许空间。',
'pr:09':r'题图保持粒子数和容积而允许热交换，解答图的下降直线表示相对能量涨落；总能量方差与粒子数同增，除以平均能量后才出现平方根反比。',
'pr:10':r'题图指定从阈值一直延伸到无穷远的区间，解答图的阴影表示尾部面积；分部积分产生的阈值边界项与高斯尾积分缺一不可。',
'pr:11':r'题图的两个分量构成平面速度空间，解答图用薄圆环汇集同一速率的全部方向；圆周长度乘径向厚度提供一个速率因子。',
'pr:12':r'题图的两组分粒子数相同，解答图在同一速度坐标比较两条密度；轻组分较宽，两条曲线按各二分之一合成，不能先平均质量再代入。',
'pr:13':r'题图两侧均有气体，解答图的两个相反箭头是同时存在的单向通量；选向右为正后，先相减再乘孔面积和单分子质量。',
'pr:14':r'题图在一个周期内均匀选时刻，解答图的两端密度较大，因为转折点附近停留更久；中央区间概率由两条相角分支共同贡献。',
'pr:15':r'题图给定每步向左右的概率和步长，解答图分别标平均漂移与围绕均值的波动范围；标准差不能与包含漂移的原点方均根混淆。',
'pr:16':r'题图的顶部将高度限制为有限区间，解答图中的指数曲线在顶部终止并重新归一化；有限上限的边界项保留在平均高度中。',
'pr:17':r'题图的三次势能只定义在正半轴，解答图将坐标按热能尺度缩放；归一化密度的三阶矩给平均势能，不能按二次项直接均分。',
'pr:18':r'题图的两能级给能量设置上界，解答熵曲线在激发过半后下降；熵对内能的斜率变负定义负温度，热流方向仍由总熵增加决定。',
'pr:19':r'题图只允许从一端连续打开，解答图因此只有六根概率柱；按独立开关计数会额外加入不允许的中间开口状态。',
'pr:20':r'题图只规定等温增加能隙，解答图另给两端平衡激发概率；移动能级的功和重新分配占据的热量分别进入内能全微分。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):
 kind,number=it['label'].split('r2ch13:')[1].split(':')
 return kind+':'+f'{int(number):02d}'
for q in row['questions']:
 p=B/q['file'];t=texts[p];start=t.index('{',q['start']+len(r'\begin{'+q['kind']+'}'));depth=1;j=start+1
 while depth:
  if t[j]in'{}'and t[j-1]!='\\':depth+=1 if t[j]=='{'else -1
  j+=1
 k=key(q);edits[p].append((j,j,'\n\\FullThirteenBindNextFigure{full:c13:q:'+k+'}\n'))
 if k=='pr:14':
  i=t.index(r'\chThirteenOscillator',j,q['end']);edits[p].append((i,i+len(r'\chThirteenOscillator'),qfig[k]))
 elif not q['has_figure']:
  assert k in qfig;stop=t.rfind(r'\end{'+q['kind']+'}',j,q['end']);edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert s['has_figure']or k in sfig
 prefix='\n\\FullThirteenBindNextFigure{full:c13:s:'+k+'}\n'
 if not s['has_figure']:prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c13:q:'+k+'}与解答图~\\ref{full:c13:s:'+k+'}，'+notes[k]+'\n\n'
 if s['bare']:
  edits[p].append((s['start'],s['start'],'\n\\begin{solution}'+prefix));edits[p].append((s['end'],s['end'],'\n\\end{solution}\n\n'))
 else:
  pos=s['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
p=B/'chapters/ch13.tex';texts[p]=p.read_text();edits[p]=[]
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if p.name=='ch13.tex':
  t=t.replace(r'\input{chapters/ch13-diagrams.tex}',r'\input{chapters/ch13-diagrams.tex}'+'\n'+r'\input{chapters/ch13-review-figures.tex}')
  t+='\n\\let\\bookcaption\\FullThirteenOriginalCaption\n'
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for line in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if line.startswith('@@')else line)
print('*** End Patch')
