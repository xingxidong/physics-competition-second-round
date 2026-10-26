from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
primary=W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
theory=[
 [115,'平直间隔、相对性与协变、四标量四矢量、洛伦兹群、推促矩阵、伪内积','ch27-kinematics.tex,ch27-dynamics.tex','从光同步推导变换；明确SO+(1,3)分支，纠正牛顿力学无协变性的笼统表述'],
 [116,'本征系、尺缩钟慢同时性、固有时四速度、速度及gamma变换、光行差、刚体限制、四动量及四力','ch27-kinematics.tex,ch27-dynamics.tex','明确同地/同时测量的事件条件；保留所有变换内容；加速杆补玻恩刚性条件'],
 [117,'功与冲量、四力正交、固有加速度及力变换、快度、自然坐标动力学、散射分类、动量中心系与等效质量','ch27-dynamics.tex,ch27-collisions.tex','补四加速度的完整微分；纠正四力等于四加速度漏质量因子、非弹性不列能量守恒及只以粒子数定义弹性的错误'],
 [118,'系统整体能量动量、反应能、吸能阈值、守恒荷密度四流、相位四标量与四波矢','ch27-dynamics.tex,ch27-collisions.tex,ch27-continuum.tex','分清Q与阈值；固定靶推导完整；密度先指定同时取样体积，通量指定边界'],
 [119,'四波矢导出多普勒与光行差、功率密度与三力密度的四矢量组合','ch27-kinematics.tex,ch27-continuum.tex','明确类光条件与体积-时间定义，区分单粒子四力和四力密度']]
motion=[
 [1,[193],'练27.21','任意闭曲线p(s)、钟一圈走时、局域同步接缝及4πA/c²不等式和等号','补给定时刻校准条件，避免变速流永久局域同步的不相容要求'],
 [2,[193,194],'练27.8','斜物质杆/光脉冲的方向与长度、在恒星系的镜筒瞄准、换系后核对，共四小问','区分光来向与传播方向，光脉冲明确为等相位面间纵向厚度'],
 [3,[195],'练27.9','运动点光源发光角分布、光学天空角密度与同时位置方向密度','发射/接收时间两类功率均给出，消除强度定义歧义'],
 [4,[195,196],'练27.10','加速杆长度变化的三个常数、固有加速度与力、尾头频移','短杆小参数改为a0L/c²；补玻恩刚性加速史及精确频比'],
 [5,[196,197],'练27.11','E,L,D,I,e,m全部保留；三段存留电荷、X/Y/Z速度、换系区域电荷与不预设场变换求内场','纠正原图电子右行但电场向右的符号；用-E0x；按开放世界管截面计算电荷'],
 [6,[198],'练27.12','经典氢寿命、3.5GeV/.300A/432m/20弯道/1.27T功率、单电子接收时宽','补相对论横向辐射功率与圆弧总长条件；不把发射扫角时间当作接收时间'],
 [7,[199],'练27.13','两次正交推促后实物轴方向；分别用测量结论、坐标变换两方法','明确同一S时刻取标记列；区别抽象四维轴和标准推促分解的维格纳角']]
matter=[
 [1,[200],'练27.14','两核M、能级波数σ/σ′、接近速度v、发射吸收及反冲','保留给定v反求σ′，同时给精确核反冲与求v；区分自由核和晶格无反冲模型'],
 [2,[200,201],'练27.15','四阶光子散射内线、等频120度入射、出射波矢范围和频率极值','内线离壳不意味着顶点不守恒；三维旋转椭球及平面截线均求出'],
 [3,[201,202],'练27.16','等速狗鼠追逐、初始正交距离、任意θ距离与力、短脉冲接收频率','补向未来接收位置的光线，原全程轨迹和局域信号图分别保留'],
 [4,[202],'练27.17','中性I长导线、y=a处电荷q速度v、任意独立换系速度w下受力、横向场变换推导','保留任意换系，另外给电荷静止特例；正负载流组分分别变换'],
 [5,[203],'练27.18','20个核子、平均吸收结合能Q、十九次逐个释放、末核子最大速度','显式Mn=n(m+Q/c²)、M1=m；最后一步2Q；快度和给精确有限表达式'],
 [6,[204],'练27.19','椭圆半轴a,b、重叠±σ0、正电荷恒弧速u、负电荷静止、换系变圆、面密度电流和不预设场变换求场','区分总面电流与相对柱面传导电流；推导法向雅可比及移动边界位移电流'],
 [7,[205,206],'练27.20','GRAND射电探测物理背景、ντ+n→τ+p、1777/938.2/939.6MeV、阈值、e及双中微子衰变、.5110MeV/30度/四位有效数字','不复用过时建设预期；保留全部可计算数据；用剩余系统不变质量求三体端点']]
figures=[
 [193,'闭曲线、O、p切向箭头及s','p21q,p21s'],
 [194,'光脉冲/方向的坐标示意','p08q,p08s'],
 [194,'运动观测平台与望远镜、入光方向、水平速度','p08sky,p08s'],
 [197,'两极板、E、B出纸面、L,D、下入上出、X/Y/Z','p11q,p11s'],
 [200,'两个晶体及核、向右光、发射核反冲与吸收核接近','p14q,p14s'],
 [201,'四条电子内线、两入两出光子的箱图','p15q'],
 [201,'等频120度双光子入射及两出射光子','p15q,p15s'],
 [202,'R直线和D弯曲追逐轨迹、初始垂直距离、连线θ及v','p16path,p16q,p16s'],
 [204,'S0椭圆与S圆的双面板、正电流绕向、a,b、变换速度与θ','p19q,p19s']]
secondary=[
 dict(path='参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',physical_pages=[326,327,332,333],use='光速原理、测长的同时条件及速度变换；只作推导交叉核对，不复制重复题'),
 dict(path='参考资料/物理学大题典/物理学大题典 6 相对论物理学 第二版_14511778.pdf',physical_pages=[94,95,96],use='相对论动力学开头的动量、受力问题；核对力与加速度方向和质量壳')]
for d in secondary:d['sha256']=sha(W/d['path'])
first=W/'sample/xes-original/restructured-complete/generated/chapters/ch31.tex'
original=sum(len(re.findall('[\u4e00-\u9fff]',(R/'source'/f'spring-{n:03d}.txt').read_text()))for n in range(115,120))
new=sum(len(re.findall('[\u4e00-\u9fff]',(B/'chapters'/f'ch27-{n}.tex').read_text()))for n in ['kinematics','dynamics','collisions','continuum'])
assert new>=original
record=dict(status='reviewed',primary=dict(path=str(primary.relative_to(W)),sha256=sha(primary),theory_physical_pages=list(range(115,120)),theory_printed_pages=list(range(111,116)),practice_physical_pages=list(range(193,207)),practice_printed_pages=list(range(49,63))),original_theory=theory,original_problem_groups=2,original_questions=14,kinematics_problem_mapping=motion,matter_problem_mapping=matter,
    original_figure_objects=9,original_figure_mapping=figures,secondary=secondary,
    first_round_deduplication=dict(path=str(first.relative_to(W)),sha256=sha(first),decision='一轮基础变换作衔接；二轮保留原理论并加入一般四力、系统阈值、连续源与14道原综合题；不因一轮出现而删除原内容'),
    external_primary_sources=[dict(title='Cambridge: Dynamics and Relativity',url='https://davidtong.org/pdfs/teaching/dynamics-and-relativity/dynrel7.pdf',checked='洛伦兹协变、光行差及系统四动量'),dict(title='Cambridge: Electromagnetism and Relativity',url='https://www.damtp.cam.ac.uk/user/tong/em/el4.pdf',checked='守恒四流、场源和力密度定义'),dict(title='UT Austin: Transformation of Acceleration',url='https://farside.ph.utexas.edu/teaching/355/Surveyhtml/node143.html',checked='恒固有加速度与纵向gamma³关系'),dict(title='GRAND: Radio-detection of neutrinos',url='https://grand.cnrs.fr/science/radio-detection-of-neutrinos/',checked='出地球τ轻子衰变引发大气簇射及射电探测机制；不采用旧建设日期')],
    source_theory_cjk_ocr=original,new_theory_cjk=new,retention_scope='知识、推导、条件和题目小问逐项映射；字数仅作辅助。原来的物理错误和歧义按记录修正，不恢复错误；出处与编辑说明不进入学生正文。',
    source_tex_sha256={p.name:sha(p)for p in sorted((B/'chapters').glob('ch27*.tex'))},unresolved_findings=[])
(R/'source_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Source mapping: 5 theory pages, 14 original problems, 9 figure objects; prose',new,'CJK vs',original,'OCR CJK.')
