# 第7章接续（全书范围不变）

## 当前状态（优先于下方设计过程）

25幅补图已全部写入ch07-review-figures.tex并接入章节，edit_ch07.py已经应用，禁止重跑。全部18题的题图和解答图已绑定full:c07:q/s:ex/pr:NNN，并加入逐题说明。首次完整双遍编译已经成功。check_scope.py 07及新check_ch07.py已启动，结果、51幅图和所有页目视仍待完成。下方14幅解答图列表已实现，不是待写。

中间33页/26图版本只用于确认旧图修复可编译，不能作为本轮最终证据。最终版源文件新增及修改远多于中间版。

待留意：新图的标签、样条方向、长公式是否重叠；旧声管题图右管半高1.2/左.45并非圆管面积比4，可改为右.9并在caption说明直径比2；所有旧图仍需最终目视。不要改动第1—6章已通过的版本，也尚未发布PDF/ZIP。

第1—6章本轮已经完成深审和全部图页目视，仅在build中，尚未发布。第7章当前中间版本尚未完成，不可交付。

第7章已读：description/models/waves/boundaries四个detail全篇、examples六例、practice与extra-practice十二题、solutions与extra-solutions全篇、两份diagrams所有宏。已给六例题加r2ch07:ex:001—006，位置旧inventory失效，绑定前重新生成。

已改文字：根目录导学改连续因果；题框改breakable；description去第一第二第三排列并澄清上下图独立标准形变；末尾五项核对清单改成同材料不同纵向约束的计算例；旋转绳与膜解答去提纲式加粗句；高斯能量完整积分；不可伸长悬绳两次平方步骤；末题外包minipage已移除。

已改旧图（尚未目视）：
- 斜放受拉微元改非直角菱形；弦微元两张力等长且精确切向。
- 膜D边界采用同一抛物面和3D投影，P=(1.5,0,.225)，dr沿+y，n=(-.3,0,1)，dF沿(1,0,.3)，叉乘一致。长力标签可能过宽，编译后看。
- P波质点按X+.15sin(90X)移动，压缩区不再等距。
- 点质量题图只画平衡弦及三个传播方向，真实瞬时力图将在解答补。
- 径向膜图真实包络sqrt(8/u),u=kr在8—32，不再r+.25；横轴kr，零位移另用水平虚线和0标注。
- 门轴承轴线保持竖直，表面材料线为扭转螺线，底面摩擦改周向；扭角17°为示意放大。
- 理论两弦界面画相同相位π/4的总位移，Z2/Z1=1.5：左.34[cos(45−90x)−.2cos(45+90x)]，右.34*.8cos(45−135x)，接点移到实际y值。
- 演员受力图取不可伸长末态，P相对锚点(-7,2.4),(1,2.4)。两T箭长1.5，分量(-1.418919,.486486),(.576923,1.384615)，G=-1.871101，Fext=+.841996。图注已明确这一状态。

新增ch07-review-figures.tex尚未input，现有11题图：
ex1 FullSevenTaperQ，ex2 PulseQ，ex3 InterfaceQ，ex4 RodQ，ex5 PipeQ，ex6 EchoQ；pr3 RadialQ、pr7 MaterialQ、pr9 ModesQ、pr11 ChainQ、pr12 FrequencyQ。其余7题已有题图。基础FullSevenFig封装及caption绑定已定义。

待补14解答图（原有ex1/ex4、pr3/pr5的解答图不能重复插入；所有题仍需绑定实际caption与逐题图文说明）：

1. ex2：FullSevenPulseS。半幅两包在ct=2b时的快照，另画单向原振幅所需初速度w/(ac/b)=2u exp(-u²)以突出初态不同；能量说明已在正文展开。
2. ex3：FullSevenInterfaceS。实际参数Z1=2,Z2=3，同相位π/4总位移，左cos(π/4−k1x)−.2cos(π/4+k1x)、右.8cos(π/4−1.5k1x)；接点值和斜率相同。波长比2/3、R.04/T.96。
3. ex5：FullSevenPipeS。位移sin(πx/2L)与归一化声压−cos(πx/2L)分行，闭口位移0压强极大，开口相反，给基频100.88Hz。
4. ex6：FullSevenEchoS。两次向左发射相隔1/f1；第二次发射时旧波前在−c/f1，反射面在+V/f1，返回波长(c+V)/f1。画两事件及c/V方向，区分950Hz与904.76Hz。
5. pr1：FullSevenRopeS。取a=1，X/L0从0到1，画r/L0=sin(u)/cos1与T/(kL0)=cos(u)/cos1−1，端点T=0而r'=1。
6. pr2：FullSevenPointS。取α=1,ωt=0，A1,B=(-1−i)/2,C=(1−i)/2。快照左.5cos x+.5sin x，右.5cos x−.5sin x；质量在y=.5，两侧张力切向均向下，斜率跃变提供mytt。可统一乘图示纵向缩尺。
7. pr4：FullSevenSonometerS。两列3行振型；左sin(nπx/l)固定固定，右cos((2n−1)πx/(2l))自由固定；波腹数n=1..3。正文已给两组配重。
8. pr6：FullSevenDoorS。归一扭角φ/φc随t/Δt锯齿，阈值与瞬时重置；可另加底面环带及dF=μp2πrdr、力臂r用于摩擦积分。
9. pr7：FullSevenMaterialS。同应变σx/εx的两条线性关系E=77.1429GPa和λ+2G=100GPa，横向自由vs受限；速度5554.9和6324.6m/s。
10. pr8：FullSevenReflectionS。无耗散端点的反射相位曲线。取m=κ=Z=1，u=ω/ω0，则arg(r)/π=2atan((1−u²)/u)/π，连续从+1过u1的0到−1；全程|r|²1，不是端点位移无穷大。
11. pr9：FullSevenModesS。广义坐标q1/a=cosτ与q2/(b/ω2)=sin2τ,τ=ω1t，两位移纵坐标分别归一；q2在τ=jπ/2为0仍有速度。图示b≠0。
12. pr10：FullSevenTubeS。声压有向幅比1,−.6,.4；波传播方向→←→，有向流率比1,+.6,1.6。可画首尾相接流率矢量与能流条R.36/T.64，避免把反射传播方向等同瞬时速度方向。
13. pr11：FullSevenChainS。ω/√(κ/m)=2sin(ka/2)，ka=π/2处，原点割线斜率vp=2√2/π，切线vg=1/√2。标明λ=4a。
14. pr12：FullSevenFrequencyS。倒数频率关于1/fs对称，轴上三点1/600、1/533.333、1/480，等间距β/fs。配合正文谐均值推导。

之后生成inventory，再参考edit_ch06.py写一次性edit_ch07.py：q/s标签均已有；根目录在两份diagrams后input新review图文件，章末恢复FullSevenOriginalCaption（begingroup结束后）。原ex1/ex4及pr3/pr5解答本有图，绑定到其第一个实际caption；pr5第二受力图保留。notes逐题解释q/s变量与方向。

完成独立验证check_ch07.py：保留原题/分问（原六例没有label，用标题匹配并去新增标签）；PDFcaption锚点唯一lecture36/training12；高斯能量、两弦界面、末端棒质量根、闭口谱、双多普勒、旋转绳能量积分与张力、点质量复系数、Hankel远场误差、音叉两谱配重、悬绳两模型势能与末态根、轴承摩擦积分、材料模量、端点相位、两模正交能量、声管流率、离散链色散。检查旧图切线/力平衡/压缩/膜叉乘几何。

最后双遍编译、check_scope.py 07、逐图逐页目视，修复图标及分页；旧中间渲染不能冒充最终目视。第8—25章及当前后9章/合编/源码包/发布仍待完成，release_status仍not_ready。
