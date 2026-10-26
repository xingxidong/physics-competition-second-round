from pathlib import Path
import re,json,hashlib
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
han=lambda t:len(re.findall('[\u4e00-\u9fff]',t))
D=BOOK/'build/source-pages/winter_second_stage';src={n:(D/f'page-{n:03}.txt').read_text() for n in range(24,51)}
i=src[29].index('\n2.2 FeRAM');j=src[31].index('\n2.3 ”');k=src[34].index('\n2.4 灶的计算\n');l=src[37].index('\n2.5 ”');m=src[45].index('2.6”')
modules=[]
for name,title,original in [
 ('cycles','循环、热机与热泵',src[24]+''.join(src[n] for n in range(25,29))+src[29][:i]),
 ('entropy','理想气体熵与示热图',src[29][i:]+src[30]+src[31][:j]),
 ('second-law','第二定律、温标与熵收支',src[31][j:]+src[32]+src[33]+src[34][:k]),
 ('entropy-calculation','熵计算、热接触与混合',src[34][k:]+src[35]+src[36]),
 ('potentials','热力学势、物性及化学势',src[37][l:]+''.join(src[n] for n in range(38,45))+src[45][:m]),
 ('transport','近平衡输运与热电效应',src[45][m:]+''.join(src[n] for n in range(46,51)))]:
 current=(BOOK/'chapters'/f'ch10-{name}.tex').read_text();assert han(current)>=han(original),(name,han(current),han(original))
 modules.append(dict(module=title,source_ocr_han=han(original),current_han=han(current),target=f'chapters/ch10-{name}.tex',method='按原扫描实际节界拆分OCR辅助汉字统计；新增例题、训练及图源码不计入。逐页内容覆盖与目视图形核对另外进行，字数不单独证明还原。'))
rows=[
(24,'两类永动机、化学核结构与过程方向','第二类永动机'),
(24,'工作物质、机械装置、动力和热泵循环','工作物质'),
(25,'外燃/内燃、蒸汽部件、涡轮产功','h_{\\rm in}-h_{\\rm out}'),
(25,'活塞四冲程、燃气涡轮连续工作及辅助耗功','四冲程'),
(26,'涡喷、涡扇、涡桨、涡轴分类','涡轴'),
(26,'热机效率、制冷与制热系数的分母','r2ch10:eq:cop'),
(26,'压缩制冷四部件、相变与节流','蒸气压缩'),
(27,'斯特林回热与蒸气压缩循环的区分','完全回热'),
(27,'勒努瓦三段、状态温度与效率','r2ch10:eq:lenoir'),
(27,'奥托四段、压缩比与效率','r2ch10:eq:otto'),
(28,'柴油等压吸热、截止比与效率','r2ch10:eq:diesel'),
(28,'布莱顿两等压两绝热、压强比','r2ch10:eq:brayton'),
(29,'卡诺两温限、等温体积比及热功','figEntropyCarnot'),
(29,'热量除以温度成为全微分','r2ch10:eq:entropy-differential'),
(29,'三种状态坐标下的熵及参考常数','r2ch10:eq:entropy-tv'),
(30,'热微元方向、等熵线切线、熵极值','r2ch10:eq:entropy-tv'),
(30,'相邻等熵线与高低温热量','相邻两根等熵线'),
(30,'示功图与示热图，开路径差内能','figEntropyIndicators'),
(31,'气体温标、其他系统与统计基础','平均平动能'),
(31,'系统及外界都恢复的可逆性','全部外界都恢复'),
(31,'宏观时间方向、涨落和耗散','时间反演'),
(31,'克劳修斯与开尔文表述','开尔文—普朗克'),
(32,'两表述互推，辅助机器完整循环','普通制冷机'),
(32,'可逆热机比较的卡诺定理','卡诺定理'),
(32,'绝热状态的可达性图','figEntropyAdiabats'),
(33,'热力学温标、三热源乘法构造','乘法规则'),
(33,'参考热源辅助构造与循环积分','r2ch10:eq:clausius-cycle'),
(33,'熵路径独立及不可逆比较','r2ch10:eq:entropy-definition'),
(34,'熵传递、产生、绝热和孤立熵约束','r2ch10:eq:entropy-balance'),
(34,'积分因子仅允许温标比例变换','h\'(T)=0'),
(34,'摩尔体积、广延性、无量纲对数','V/\\nu'),
(35,'固体可变热容积分、固定热容与内能参考','r2ch10:eq:solid-entropy'),
(35,'恒温热库的变化量及近似界限','S_R=U_R/T_R'),
(35,'有限温差热接触的熵产生','r2ch10:eq:transfer-production'),
(35,'混合理想气体体积、分压与摩尔分数','V_i=x_iV'),
(36,'吉布斯混合规则、混合熵及参考背景','r2ch10:eq:mixing-entropy'),
(36,'同种/异种区别与吉布斯佯谬','吉布斯佯谬'),
(36,'正仲氢、高温近似与四态最大熵','S_{\\rm int}'),
(37,'四个势的定义、自然变量、共轭关系','r2ch10:eq:potentials'),
(37,'平衡状态基本微分及非平衡适用边界','r2ch10:eq:fundamental'),
(38,'面积保持雅可比及有向坐标次序','r2ch10:eq:jacobian'),
(38,'四个麦克斯韦关系、混合偏导证明','r2ch10:eq:maxwell'),
(39,'能态关系的内能二阶导推导','第一种推导'),
(39,'能态关系的自由能推导','第二种推导'),
(39,'等温等容小循环面积推导及原条件修正','第三种推导'),
(40,'理想气体内能、有效自由度、热容可变','热容会随温度变化'),
(40,'液膜表面自由能与内能、双面面积','r2ch10:eq:surface'),
(41,'表面张力曲线、过剩熵热容和临界趋势','figEntropySurface'),
(41,'膨胀、压强、等温/等熵压缩响应','\\kappa_T'),
(42,'任意路径与固定变量的响应换元','\\alpha_X=-p'),
(42,'热容差、压缩系数比与雅可比结构','r2ch10:eq:heatcapacity-difference'),
(42,'吉布斯亥姆霍兹和另外三种商偏导','r2ch10:eq:gibbs-helmholtz'),
(43,'最大熵、最小能与稳定二阶条件','S_\\xi=0'),
(43,'恒温固定体积最小F及液膜面积','最小曲面'),
(43,'最大总功与环境火用','r2ch10:eq:exergy'),
(44,'恒温恒压最小G、非体积功定义','最大非体积功'),
(44,'广延性与化学势，四势粒子数项','G=N\\mu'),
(44,'组分/相交换和计量反应条件','r2ch10:eq:chemical'),
(45,'局域平衡、线性输运及傅里叶菲克欧姆','局域平衡'),
(46,'化学势梯度扩散及状态响应','D_0=M'),
(46,'索雷与杜福尔交叉效应','figEntropyCrossTransport'),
(46,'电子接触电势与电化学势平衡','\\widetilde\\mu'),
(47,'塞贝克温差电动势、材料及连接条件','r2ch10:eq:seebeck'),
(47,'珀尔帖接点吸放热、电流反向与焦耳热','珀尔帖效应'),
(47,'汤姆孙温度梯度效应','汤姆孙热'),
(48,'局部能量守恒推出熵流和产生','r2ch10:eq:local-entropy'),
(48,'多守恒变量、通量力成对的熵收支','\\dd s=\\sum_a'),
(48,'线性响应矩阵和正定约束','L_{11}L_{22}-L_{12}^2'),
(49,'互易性的微观条件与磁场反向','卡西米尔'),
(49,'电化学势、能量热电流、两个力','\\vect{J}_1=\\vect{J}_q+'),
(49,'对称矩阵恢复欧姆塞贝克与热电流','L_{12}=L_{21}'),
(50,'珀尔帖开尔文关系和熵产生消交叉项','r2ch10:eq:heat-electric'),
(50,'连续温区热平衡、汤姆孙开尔文关系','T\\frac{\\dd\\alpha}'),
(50,'系数不连续接点的独立热收支','界面热收支'),
]
files={p.name:p.read_text() for p in (BOOK/'chapters').glob('ch10*.tex')};combined='\n'.join(files.values());objects=[]
for page,description,anchor in rows:
 hits=[dict(file='chapters/'+name,line=t[:t.index(anchor)].count('\n')+1) for name,t in files.items() if anchor in t]
 assert hits,(description,anchor)
 objects.append(dict(physical_page=page,printed_page=page-1,description=description,locations=hits,review='原扫描逐页目视核对；自动脚本只检查当前文本落点'))
figures=[dict(original_figure=f'2.{n}',physical_page=p,target=f'r2ch10:fig:{n:03}',mode='TikZ矢量重绘；2.2照片改为机制示意，2.3完整八面板，2.19按扫描曲线27点近似读取并保留数值刻度，非新实验数据') for n,p in enumerate([24,25,26,26,26,27,27,28,28,29,30,30,32,32,35,36,38,39,41,46,47],1)]
labels=re.findall(r'\\label\{(r2ch10:[^}]+)\}',combined);assert len(labels)==len(set(labels))
for f in figures:assert re.search(r'\}\{'+f['target'][-3:]+r'\}\}',files['ch10-diagrams.tex'])
assert '\\includegraphics' not in combined
assert not re.search('原题出处|改编说明|秋季|春季|寒假|学而思',combined)
counts={k:combined.count('\\begin{'+e+'}') for k,e in [('examples','examplebox'),('practices','practicebox'),('solutions','solution')]};assert counts==dict(examples=10,practices=20,solutions=30)
refs=[dict(book='物理学大题典 5 热学 热力学统计物理 第二版',problem=q,physical_pages=pp,printed_pages=[p-40 for p in pp],target=t,use=u) for q,pp,t,u in [
('2.3',[76],'r2ch10:ex:001','同几何约束不同气体卡诺功比，补两条循环完整状态闭合'),
('2.4',[76,77],'r2ch10:ex:004 / r2ch10:pr:009','有限热体最大功，推广为不同热容并比较直接接触'),
('2.7',[78],'r2ch10:ex:003','布莱顿主题，补固定温限净功最优与效率极限区别'),
('2.14',[82],'r2ch10:ex:005','有限热体与恒温环境最大功及损失可用功'),
('2.17',[83,84],'r2ch10:pr:010','内能含T的3/2次方、变热容有限物体，改用C=k√T并补严格平均不等式'),
('2.41',[101,102],'r2ch10:pr:011','线性温度杆熵变，补连续温区可逆提功极限'),
('2.43',[103],'r2ch10:ex:006 / r2ch10:pr:012','自由与半透膜混合，补同种气体及环境熵'),
('2.49',[106],'r2ch10:ex:007','范德瓦耳斯自由膨胀，补数值和稳定区域条件'),
('2.8',[78,79],'r2ch10:pr:017','热泵维持室温，补固定功率参数与动态稳定性')]]
result=dict(status='passed',modules=modules,source_teaching_physical_pages=list(range(24,51)),source_printed_pages=list(range(23,50)),excluded_pages=[dict(physical_page=51,reason='printed50章末空白，无教学内容')],original_examples=0,original_practices=0,source_objects=objects,source_figures=figures,secondary_references=refs,counts=counts,corrections=['第二类永动机限定循环及唯一效果','涡轮膨胀产功与等焓节流区分','压缩制冷与斯特林循环区分','熵热量积分限定可逆路径或一致的边界温度','热库只有ΔS=Q/T，不强行定义S=U/T','广延熵含摩尔体积与参考项','正仲氢3:1限高温近似，四态熵为概率加权对数和','能态小循环不用不符合条件的卡诺效率','σA是表面自由能，过剩负热容不等于全体负热容','非平衡状态不能无条件用全局平衡恒等式','非体积功按边界定义，不把活塞功改称非体积功','接触电势化学势差须除电子电荷','互易性须微观条件，不由熵增单独推出','三种热电效应符号、量纲、能量和熵账本一致'],external_verification=[dict(claim='当前开尔文定义固定玻尔兹曼常数数值，与旧三相点单位约定区分',source='BIPM SI base unit: kelvin',url='https://www.bipm.org/en/si-base-units/kelvin',verified_on='2026-10-08',target='chapters/ch10-second-law.tex')],style='沿用humanizer及humanizer-zh技术讲义写法，保留全部条件和推导；未做检测器测试或声明AI百分比',source_tex_sha256={n:hashlib.sha256(t.encode()).hexdigest() for n,t in files.items()})
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(modules);print(counts,'objects',len(objects),'original figures',len(figures),'references',len(refs))
