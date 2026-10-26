"""One-use figure placement; run only after regenerating inventory.json."""
from pathlib import Path
import json,re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
row=next(x for x in json.loads((R/'inventory.json').read_text())['chapters']if x['chapter']=='15')
F='\\FullFifteen'
qex={1:'ExOneQ',2:'ExTwoQ',3:'ExThreeQ',4:'CornerQ',5:'QuadQ',6:'ExSixQ',7:'ExSevenQ',8:'ExEightQ',10:'BridgeQ',11:'ExElevenQ',12:'OrientQ'}
qpr={1:'PrOneQ',2:'PrTwoQ',3:'PrThreeQ',4:'PrFourQ',5:'PrFiveQ',6:'NonlinearQ',7:'LangevinQ',8:'PrEightQ',9:'PlaneGiven',10:'PrTenQ',11:'PrElevenQ',12:'PrTwelveQ',13:'AntiParallelQ',14:'SpringQ',15:'PrFifteenQ',16:'RadialQ',17:'PrSeventeenQ',18:'BipolarQ',19:'BubbleQ',22:'InsulatingShellQ',24:'ReciprocityQ',25:'ElectronQ',26:'DensityQ',28:'LiquidQ',29:'SwitchQ'}
qfig={**{f'ex:{i:02}':F+n for i,n in qex.items()},**{f'pr:{i:02}':F+n for i,n in qpr.items()}}
sex={1:'\\ChFifteenCavityProcess',2:'\\ChFifteenThreePlates',3:F+'ExThreeS',4:'\\ChFifteenCorner',5:F+'QuadS',7:F+'ExSevenS',8:F+'ExEightS',9:F+'InsertS',10:F+'BridgeS',11:F+'ExElevenS',12:F+'OrientS'}
spr={1:'PrOneS',2:'PrTwoS',3:'PrThreeS',4:'PrFourS',5:'PrFiveS',6:'NonlinearS',7:'LangevinS',8:'PrEightS',9:'PlaneForceS',10:'PrTenS',11:'PrElevenS',12:'PrTwelveS',13:'AntiParallelS',14:'SpringS',15:'PrFifteenS',17:'PrSeventeenS',18:'BipolarS',19:'BubbleS',20:'DipoleSphereS',21:'GateS',22:'InsulatingShellS',23:'HemisphereS',24:'ReciprocityS',25:'ElectronS',26:'DensityS',27:'CavityS',28:'LiquidS',29:'SwitchS',30:'SlabS'}
sfig={**{f'ex:{i:02}':n for i,n in sex.items()},**{f'pr:{i:02}':F+n for i,n in spr.items()}}
replace={'ex:01':r'\ChFifteenCavityProcess','ex:02':r'\ChFifteenThreePlates','ex:04':r'\ChFifteenCorner','ex:06':r'\ChFifteenDielectricImage','ex:10':r'\ChFifteenBridge','pr:18':r'\ChFifteenBipolar','pr:29':r'\ChFifteenSwitches'}
notes={
'ex:01':r'题设图分清三次操作，解答图再填写各表面电荷。接地时外表面电荷可交换，断线后球壳净电荷固定；计算搬运功须比较这个固定约束下的初末能量。',
'ex:02':r'题设图给两个间隙和中板净电荷，解答图按左右外法线分别计算表面压力。两面电荷之和固定为$Q_0$，而两个间隙电容的端口电荷一般不相等。',
'ex:03':r'解答图的反演像与球心像各有不同作用。先用源与反演像的实际间距计算吸引，再按接地或中性条件决定是否增加球心像，远场抵消发生在相加之后。',
'ex:04':r'题设图只含第一象限的真实源；解答图的三个辅助像在域外，分别用于成对消去两平面上的势。求力时将三个源到真实电荷的矢径分别投影。',
'ex:05':r'题设外场的四极角结构要求感应势也含$P_2$。解答图所示两极与赤道的异号区域由同一法向导数得到，总量相消不代表局部感应消失。',
'ex:06':r'题设图区分上下两种介质；解答图中的反射像仅用于源所在半空间。两侧场必须使用同一个$z$方向求导，再由真空高斯定律辨认真实束缚电荷。',
'ex:07':r'题设图固定远场与两种介电常数，解答图把球面的内外法向场系数对应起来。球内场的增强或减弱取决于球与背景的介电常数之比。',
'ex:08':r'两图都把沿厚度串联的介质区与真空旁路分开。层间连续的是位移通量，各支路的端口电压相同；由同一$D_s$再求局部场与板面自由电荷。',
'ex:09':r'题图以$x$标出介质占据的长度，面积变化决定$C^{\prime}(x)$；解答图把恒压源功分流为储能增量和机械功。固定电荷时则没有这条源功支路。',
'ex:10':r'题图中的每个符号都是独立电容，解答图把五条支路对$X,Y$的贡献合成两个节点方程。桥电荷按$X$一侧取号，因此由$V_X-V_Y$确定。',
'ex:11':r'两图比较同一几何的两组单位电势边界。交叉场积分在交换甲、乙时不变，因而在不同导体上读取的交叉电荷响应相等。',
'ex:12':r'题图的偶极矩在外场中改变取向权重，解答图显示升温使电容降低而孤立电压绝对值升高。熵的温度偏导必须保持题设的电荷与几何约束。',
'pr:01':r'题图区分腔内、金属和壳外，解答图把内外电荷分别标出。金属内零通量确定内面总量，接地条件再确定外面总量，两步使用的约束不同。',
'pr:02':r'题图给整块板的净面密度，解答图拆成六个实际表面。先从无背景场的外侧零场进入第一间隙，再穿过中性中板，能得到第二间隙同向同强的场。',
'pr:03':r'两图使用同一组半径$a,c,b$。高斯面给连续的径向$D$，两种材料在$c$处的外法线相反，故界面的束缚面密度是两侧极化的差。',
'pr:04':r'题图的金属厚度不承担电势降，解答图在两空隙画相同方向的场，在金属两面画相反压力。位置移动改变两个间隙各自宽度，却不改变总电势降长度。',
'pr:05':r'上下区域名称与题设保持一致，解答图分别标两种材料的外法线。统一坐标下的$D$跃变给自由密度，两个外法线下的$P$贡献相加给束缚密度。',
'pr:06':r'题图是给定本构，解答图改用$D$为横坐标，曲线下面积对应$\int E\dd D$。平板体积$Sd$乘此面积才是完整可逆储能。',
'pr:07':r'题图的每根偶极大小相同，平均量来自取向投影；解答图在同一个$x=3$处比较精确曲线和原点切线。小场展开的截断项不能直接当作强场饱和值。',
'pr:08':r'题图的初始电荷集中在第一球，解答图按半径比分配末态电荷。导线建立等势，组合总电荷守恒，因而可用初末自能之差确定放热。',
'pr:09':r'题图中的匀强外场向上，解答图中的反射像位于平面下方；两力在$h_0$平衡后，吸引随高度降低，线性净力便与位移同向。',
'pr:10':r'题图规定恒定球势而允许球上电量变化，解答图的球心像固定为$aV/k_{\rm e}$。反演像随$d$变化，因此球的总电荷和源交换必须随位置更新。',
'pr:11':r'题图中的两个腔分别被同一块金属包围，解答图先由各腔高斯面确定内表面总量。外表面承担剩余电荷，再作为带给定净电荷的孤立球处理外源$q_3$。',
'pr:12':r'题图固定内球电荷并移动接地外边界，解答图标出内壁向心压力。局部压力的径向虚功与场能对外半径的导数对应，不能把全矢量合力与半径广义力混淆。',
'pr:13':r'题图用连线指定最后合并的两个节点，解答图显示节点$A$保留的是$C_1U_1-C_2U_2$。末态能量用共同电压平方，因此末电压反号不改变放热的非负性。',
'pr:14':r'题图中的弹簧拉力向外、电压力向内；解答图画出平衡所需电压随位移的变化。两根在峰值处合并，二阶机械势判定其中哪一支稳定。',
'pr:15':r'题图的中节点孤立，解答图把两份中间面电荷相加。只有节点总和为$Q_0$，两个支路的电量不必相等，储能中因此保留预置电荷项。',
'pr:16':r'题图的介电常数连续随半径改变，解答图明确材料内外两面的法线。体束缚电荷来自极化散度，表面束缚电荷来自同一极化的边界值。',
'pr:17':r'题图给永久极化向上，解答图比较短接的零电场条件和开路的零位移条件。永久项与线性响应合成总极化后，才满足电场与位移的定义。',
'pr:18':r'题图先给线源和两种真实圆柱几何，解答图再选等势圆作为导体边界。辅助参数$\eta$的差确定电压，圆心距与两半径将这个参数差转换成真实几何量。',
'pr:19':r'题图的虚线球面对应$r=R+\xi$，解答图将三个压强项都写成同一瞬时半径的函数。膜质量守恒，因此线性恢复系数须除以平衡总质量而非随半径变化的假定质量。',
'pr:20':r'题图把偶极拆成局部径向和横向分量，解答图另标位置受力与自身转动方向。感应核先对独立的源点和场点求导，之后才可令二者重合。',
'pr:21':r'题图给栅极相对于下板的位置和电势，解答图将两个场区化为支路。栅极净电荷约束使第二种操作恢复同一末电势，电源过程功仍应按实际转移电荷分别计算。',
'pr:22':r'题图的绝缘材料内部带固定体电荷，解答图中空腔场为零、材料场逐渐增加、外场平方反比下降。三段场使用同一累计电量，场能积分还包含外侧真空。',
'pr:23':r'题图给半球与接地平板的共同边界，解答图把环形面元的法向压力再投影到竖直方向。球面场的一个余弦因子会被压力平方，再乘投影的第三个余弦因子。',
'pr:24':r'题图中的真实点电荷偏心，解答图却选择没有点源的两种球对称辅助状态。互易关系只读取$r_0$处辅助势，避免将实际非均匀感应密度误当成均匀分布。',
'pr:25':r'题图的同心薄层用于累计电子电量，解答图把质子相对刚性云心的位移与两力平衡联系。外层球壳虽不产生内场，仍贡献势，求势时必须保留。',
'pr:26':r'题图以相同观察体积比较两态，解答图将局部场修正后的响应比例乘数密度比。保持不变的是单分子位移极化率，宏观极化率需要重新反解。',
'pr:27':r'题图含两个同心材料边界，解答图按三个区域选择径向项并标出材料外法线。四个匹配条件先求系数，再由材料内部的场计算两面束缚电荷。',
'pr:28':r'题图的源位于液体内，解答图所用反射像在液面上方，仅用于下域。液面束缚量由面积分确定，源点处的集中束缚体电荷不属于这张液面。',
'pr:29':r'题图画清三只电容和四个开关的连接，解答图沿时间列出各支路有向电压与储能。断开$S_2$使$M$成为独立守恒节点，最后短接外端也不能移走它的净电荷。',
'pr:30':r'题图标出介质片和两真空间隙，解答图用同向位移贯穿三层。上下材料法线反向，使束缚面电荷反号，而电势降由各层场乘实际厚度相加。'}
texts={};edits={}
for it in row['questions']+row['solutions']:
 p=B/it['file'];texts.setdefault(p,p.read_text());edits.setdefault(p,[])
def key(it):
 if it['file'].endswith('ch15-solutions.tex'):
  matches=list(re.finditer(r'\\subsection\*\{练15\.(\d+)\}',texts[B/it['file']][:it['start']]))
  assert matches;return f'pr:{int(matches[-1][1]):02}'
 kind,n=it['label'].split('r2ch15:')[1].split(':');return kind+':'+f'{int(n):02}'
def endgroup(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
for q in row['questions']:
 p=B/q['file'];t=texts[p];k=key(q);pos=endgroup(t,q['start']+len(r'\begin{'+q['kind']+'}'))
 edits[p].append((pos,pos,'\n\\FullFifteenBindNextFigure{full:c15:q:'+k+'}\n'))
 if k in replace:
  i=t.index(replace[k],pos,q['end']);edits[p].append((i,i+len(replace[k]),qfig[k]))
 elif not q['has_figure']:
  assert k in qfig,k
  stop=t.find(r'\begin{solution}',pos,q['end'])
  if stop<0:stop=t.rfind(r'\end{'+q['kind']+'}',pos,q['end'])
  edits[p].append((stop,stop,'\n'+qfig[k]+'\n'))
for s in row['solutions']:
 p=B/s['file'];k=key(s);assert k in notes
 prefix='\n\\FullFifteenBindNextFigure{full:c15:s:'+k+'}\n'
 if not s['has_figure']:assert k in sfig,k;prefix+=sfig[k]+'\n'
 prefix+='结合题设图~\\ref{full:c15:q:'+k+'}与解答图~\\ref{full:c15:s:'+k+'}，'+notes[k]+'\n\n'
 pos=s['start']+len(r'\begin{solution}');edits[p].append((pos,pos,prefix))
print('*** Begin Patch')
for p,t in texts.items():
 for a,b,new in sorted(edits[p],key=lambda x:(x[0],x[1]),reverse=True):t=t[:a]+new+t[b:]
 if t==texts[p]:continue
 print('*** Update File: '+str(p))
 for l in list(difflib.unified_diff(texts[p].splitlines(),t.splitlines(),n=2))[2:]:print('@@'if l.startswith('@@')else l)
print('*** End Patch')
