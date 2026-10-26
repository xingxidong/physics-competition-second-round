# 第12章完整通读后的续检记录

最新优先：edit_ch12.py已成功应用，**不能重跑**。全部26题Q/S已插图绑定、逐题图文说明已加、18裸答案已包solution，练4旧Compression从题图改为解答图。原/新Dew的两条凝结前路径已分别截到自身露点，避免凝结后错误延伸同一组成直线。新SaturationFit的指数改为等价4574.771392/300*(T−300)/T，避开TikZ定点小数的倒数相减误差和大数中间量。12首次构建会话见最后工具输出（正在运行）。尚无check_ch12.py，尚未做12图页检查或任何目视，不能标完成。下一步编写独立检查、构建后check_scope12和全部图/页目视。

**全部源码已经完整读完，不必重读。已开始修改第12章，尚未新增图、绑定或编译。** root21/guide7，equilibrium46、vapor59、energy36、clapeyron60、real94，examples182（8例和完整答案）、practice66（18练）、solutions239（18裸subsection答案）、diagrams166全部读完。

已应用：root训练框breakable、solution与首图连排、root/guide/practiceintro改连续解释；rTwoTwelveFigure旧label移caption实参并首次绑定、包装改原生不分页惩罚；Maxwell和Stability纵轴下限改0（准确谷值.049629609），Maxwell填色后重画曲线；活塞高度1.6/3.2、液层.55/.435895（统一放大且体积比2），能量阶段横轴准确.42/7.1/8.36，LogPressure小三角严格落线；Droplets半径改.16/1.6，标10/100nm；Compression图改只画实际A(10,1.8)→C(6,3)→B(3,3)有向路径，**尚未移离题图、仍需binder把它移入练4S并Q另画装置**；练15内联legacylabel移caption实参。以上下文条目已相应做过，勿重复覆盖。

精确预核：旋节点x=.671679767,p=.049629609及x1.720933598,p.620553885；phi.6恒压露点291.5569625、定容291.0725025；phi.5恒压288.6574461、定容288.0170537。R=8.31446。尚无12构建或检查脚本；下一步新增21Q/19S覆盖（其中若复用理论图可省新定义）、逐题真实图标签与解释、18裸答案包装、展开数值迭代，再双版构建、独立计算和全部图页目视。1—11本轮已完成，详见WORKING，不需重做。

又已应用：例3露点实际Newton两步291→291.072484→291.072502及残差、单调性；例6改明确压强括区.4/.6（面积+.332751/-.199474），从P0.5更新P1.50445086/P2.504491646与每步外根/面积残差；例7成核一阶、二阶导数完整展开；练9混合气体369→368.848207→368.847857K及压强残差；练6定容露点288.017并引用例3同一迭代步骤。这些不再待补。仍未创建ch12-review-figures、edit_ch12或check_ch12，未编译12。最后一次inventory是11全覆盖之后，12改文后位置已陈旧，做binder前必须重新运行inventory。

最新优先：**ch12-review-figures.tex 已创建完成全部新增Q/S宏定义，但尚未输入root、尚未写/应用edit_ch12、未绑定或编译。** 完整配图映射见下一段。旧IceMixQ已补练2的实际质量/初温、WetDryQ已标298/293K。刚重新运行inventory（26题仍21Q/19S缺口，因为未插调用）。下一步直接写binder（沿用11，18bare答案包solution），其中练4旧Compression调用从Q移除并插到S，原题文字保留检查要在旧/新题干比较时去掉这个图宏再判；它原本在题干末尾，移动会使朴素body-in-body检查误报。其他原题宏不移，解答复用相应理论宏由ExpectedNumber绑定真实新图号。

Q映射ex01IceQ/ex02PistonQ/ex03DewQ/ex04IcePressureQ/ex05CookerQ/ex06MaxwellQ/ex07NucleationQ/ex08TripleQ，均前缀FullTwelve。S缺图ex03DewS/ex04IcePressureS/ex06MaxwellS/ex07NucleationS；ex1/2/5/8保留原S图。prQ缺图1VaporizationQ、4CompressionQ(替换旧图)、5HumidCompressionQ、6ConstantPressureQ、8DeepBubbleQ、9AirCookerQ、11NormalMeltQ、12SaturationFitQ、13HeliumQ、14LatentQ、15CriticalQ、16WrongLevelQ、17DropletsQ、18PressureShiftQ；原Q 2IceMix/3Rigid/7WetDry/10Carnot留原。prS缺图1VaporizationS、2IceMixS、3RigidS、4CompressionS、5HumidCompressionS、6ConstantPressureS、7WetDryS、8DeepBubbleS、9AirCookerS、10HeatEngineS、11NormalMeltS、12SaturationFitS、13HeliumS、14LatentS、18PressureShiftS；原15内联、16Stability、17Droplets留原。所有公用FullTwelve前缀宏已存在。src末尾是PressureShiftS。所有新图还没编译目视，必须深检，不能标ready。

结构26题，缺21题图、19解答图。主rootpracticebox不可分页须加breakable；guide/root/practiceintro有程序清单应改连续讲解。知识正文基本连续且完整，无成组尾部核对清单；潜热焓差、分压、两种露点、Clapeyron含压修正、Maxwell化学势/公切线等公式初读正确，不要为改而删推导。

全部旧图调用经rTwoTwelveFigure包装，label在caption后，应像10/11移入caption实参段落；新绑定以预期figure号防测量重复。练15有内联critical-derivatives图，label也在caption外，必须处理。18裸答案宜包solution，给26题真实q/s图标签和逐题实质解释。例图本来都在solution内（例1Calorimetry、例2Piston、例5Cooker、例8TripleLog），另4例解答无内图，只引用理论图，需要补。训练原题图5个：2IceMix、3Rigid、4Compression、7WetDry、10Carnot。训练解答原有3图：15内联临界导数、16Stability、17Droplets；其余15需补，合计19S。

## 已发现应修改的旧图

- **Maxwell和Stability纵轴裁切亚临界最低谷**：tau=.85时旋节局部最小压约.05，Maxwell ymin=.1、Stability ymin=.15，导致用于等面积的下方一部分被裁掉，视觉上不再等面积。计算准确旋节点/最低值，改ymin为0或略负，完整显示积分范围；填色顺序可能盖实线，需再画曲线/水平线于填色之上。Isotherms ymin-.2已经足够，曲线全是准确状态方程。
- **Piston图V2/V1不符2且液层同高**：例2体积20→40L，但活塞高1.8→3，液体总量因汽化应减少。可取活塞h1=1.6、h2=3.2，同截面下体积比2；初液层统一放大至.55，末液层按(1-x2)/(1-x1)倍变薄约.436。caption明确“液层厚度统一放大，活塞按总体积比绘制”，避免把画出的厚液层当真。最好再给S定量杠杆/相量过程图，Q装置只标已知参数与边界。
- **Calorimetry横轴刻度近似且终点紧贴轴名**：改一绘图单位10kJ，4.2/71/83.6对应x .42/7.10/8.36，轴延到9.3，标升温/熔化/水升温与箭头，避免4.2小区文字拥挤。此图是S例1，Q应新画冰水装置已知质量/温度。
- **Compression原题图提前给凝结体积6和平台结论**：可把旧准确pv图移入S练4，题图改成给定初态/可动活塞及末V3L。旧曲线应加明确向左压缩箭头，标初态(10,1.8)、凝结点(6,3)、末态(3,3)，不需画到x1以免冒充实际路径。
- **Droplets半径比错误示意**：练17给10/100nm，旧画.45/1.2。可改小半径.16、大1.6，中心0/5.2，标签实际半径和各平衡分压，箭头小→大气相迁移；caption保持这是给定环境分压之间的S结论。Q新画环境pv待判与两半径，可不先给迁移方向。
- Dew图两种露点坐标291.557/291.0725、p1.8/1.746435已有相应模型，初看正确；独立复核。例3需单独Q装置和S过程图。Q仅初值T300/phi.6、末280，S显示交点/凝结质量，不能只引用理论图代替S。
- LogPressure斜率小三角端点近似2.57/.93与直线实际2.5714/.9286仅舍入，可用公式计算保证落线。Nucleation曲线3x²-2x³正确归一化；Tangent双阱公切线准确且明确示意，不必重画。Phase水型三相/临界结构、Lever相段、潜热能流、Boiling单界面2sigma/r、Cooker表压等初看一致。
- WetDry湿球纱布方框遮住球部是合理示意，但应看清蒸发/通风与湿球读数。IceMix、Rigid的液体图是示意，不能据图推出所有给定质量情形必有液相。

## 解答的展开重点

总体答案已较详实，保留全部题目、分问与现有推导。例3Newton迭代只给初值和最终值，可补一次实际迭代值/残差、正导数与唯一根区间。例6Maxwell已有原函数、三次方程、A'(P)与数值外根，应将给定试压强迭代/残差展开为可复算步骤，并补解答内图（只引用理论图不算）；原文“取不同的两端试值xl≈.55,xg≈3.1、P≈.50”表达含糊，可给二分压强区间和面积异号。例7求导→r*与二阶G''可写中间式，其他物理完整。三相点例8斜率与潜热数字正确初核，S保留TripleLog并Q新给两条已知线或双相容器。

练6恒压露点288.657、定容露点更低，最好解出比较数值并用S图解释；练9混合气体加热Newton需给一步展开；练16三次根与面积残差需独立算并显示正负斜率/非零面积；练14完整潜热导数已很好，不删液相修正；练15临界导数推导完整，有S内图。例/练冰水阶段能量、湿度分压、余液量应在图中写清边界和变化方向。

## 便于复算的原答案数据

例1 Qw83.6kJ、升冰4.2kJ+融冰66.8kJ=71kJ、剩12.6kJ、tf4.31C。例2 nu2,T350,p50kPa,vl18cm3,vg.0582012m3/mol,V20→40L,x.17156→.34343,dn.34374,Q13.750,W1,du12.750kJ。例3定容20L、T300phi.6,psat3003kPa,l44000；Td291.0725,p280850.97Pa，蒸气m.25979→.13159g，凝结.12820g。例4融冰Δv-1.65e-6m3/mol,l6010,T273.15,dp2MPa→dT-.150K。例5高山pe53kPa+阀142→195kPa,l40650,Tref373.15,pref101.325kPa→392.78K，无阀355.6K。例6tau.85,xl.55336046,xm1.14530521,xg3.12763929,P.50449165，xbar1气相比.17350。例7S1.01,σ.072,vl18e-6,T300→Δg1.379e6,r*104.4nm,G*3.289e-15J=7.94e5kBT。例8两线23.03−3754/T、19.49−3063/T→Tt195.20,p44.62mmHg,lg25467,ls31212,lf5745J/mol。

练1 Q20,W1.24617,du18.7538kJ,S66.6667J/K。练2 T0C,冰.325150kg水.274850。练3 msat.247417g，总.5g有剩水.252583,p40kPa；总.1g全蒸发p16.167kPa。练4 Vc6L，凝结.0649471g。练5 Vc8L，末pd494,pv3,pt497kPa,凝结.0865961g。练6恒压Td288.657K，定容更低。练7 pv2010Pa,phi63.41%，错用2340→73.82%，+10.41百分点。练8 pb149.120kPa,深度49kPa曲率.120kPa,T384.49K。练9 T368.848K,pd119.261,pv80.739kPa，纯蒸气200kPa→393.742K。练10 Tc273.15,Th373.15,C4180,W61.815,Qc356.185kJ,熔冰1.06642kg。练11 dp/dT20MPa/K，+4MPa→+.2K。练12 l38036.8J/mol,p3154.134kPa。练13 He两点4.2K/760mm与1.2K/1mm→有效潜热92.656J/mol。练14 dpsat/dT176.40Pa/K,修正系数1.665e-5,dl/dT−40.0029J/mol/K。练15 a.364,b4.27e-5→vc128.1cm3/mol,Tc303.784K,pc7.39404MPa,Z3/8，2mol总Vc256.2cm3。练16P.6，roots .5456325/1.4311708/2.1343079，斜率−+−，面积−.199474≠0，mu_g−mu_l=−pcvc I>0。练17Kelvin长度1.03915e-9m，10nm比1.10951，100nm比1.01045，环境在中间时小蒸发大凝结。练18dp_l9.9MPa，蒸气压比例1.07406。

## 全书当前状态

第1—11本轮已完成（第11最终43讲义页、7训练页、68图、169独立检查、自动0问题，全部图页已目视）。12刚通读未改。13—25与当前26—28/H1—H6仍须做；六卷/总册/源码ZIP/元数据O尚未发布。本轮不能以已做11章代替全书完成。不得启动子代理。
最终状态优先：本章已完成，40页讲义/8页训练/67图，全部图页目视，128项独立检查和自动图页检查0问题。过程中的旧数值预核误差已在check_ch12.py纠正，讲义原舍入数值正确。21Q和19S位置已补，全部26题图文结合且题干分问保留。edit_ch12.py不能重跑。第13章继续中，详见WORKING.md。本页其余为历史发现，不是待办。

