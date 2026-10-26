# 当前恢复点：五章任务已完成

2026-10-13：第15—19章均为sample_reviewed，10份PDF共194页，45例92练137解117图，222项独立核验。check_delivery.py通过，指纹见delivery_checks.json及上一级chapter-15至19-sample.json。原RC题18.8及激光题186页后续均完成。全书仍not_ready，第20—28章未完成。以下内容为本次续编的历史推导与中间恢复点，其中待办状态已被本段取代；不要重复编写或重新导入故障对话。

# 续编恢复点

当前任务：接管报错对话，继续其明确授权的第15—19章。当前对话01a13325-ce91-79f2-9fff-3ce487f74f6e。不得再导入全部旧对话，read_thread很容易返回数十万token；恢复以落盘为准。

第15章已交付48/7页，12例30练42解28图39核验；第16章已交付37/8页，9例20练29解37图58核验。两章皆sample_reviewed，输出已打开；不得修改。第17章正在续编，已人工看理论75—90、训练169—174全部页，尚未写源。第18—19章未写，不能停止并把五章任务宣称完成。

已读技能：/Users/dongxingxi/.codex/skills/pdf/SKILL.md、humanizer-zh/SKILL.md。沿用现有多文件XeLaTeX工程，内置编译器不支持额外项目文件，无需安装任何东西。用户要求保留原知识、段落推导和题目、所有原图可编辑矢量重绘；四模块中文量至少原OCR量作辅助检查，原页必须人工看。原题需详细解答、必要解图，学生正文不出现来源文件名和改编说明，内部台账保留溯源。参考大题典与程书。

第16章源理论物理57—74页；四模块原中文数5655、1865、3746、299，对应3.1微观、3.2电路元件与KCL/KVL、3.3图论和三种方法、3.4叠加/等效源/特勒根。源截图及OCR已在source/。已人工看59—64和158—161、163—167。尚须看57—58及65—74。原理论18图(3.1—3.18)，其中3.4为历史112元素分布图；需原信息向量重画。

第16章原练：稳恒电流7题（物理158—161）：铝线Drude、停转线圈测荷质比、球对称大气传导、磁流体发电、双载流子Hall、二维Drude交流Hall张量、双介质球体电荷弛豫。电路分析7题（163—167）：数值电桥三方法、自相似正方形网、N维立方体任意Hamming距离、环形双圈梯形网、十二菱面体+中心8支路/StarMesh、3阶魔方表面网、含可变桥臂的一般电桥。详解与图必须保留。RC源题物理156页电介质7题转第18章，待补，已在15章台账记pending。

第16章硬题推导保存于ch16_network_derivations.json。自相似方框大边电阻R，四角放1/3大小复制体，外边中间段长度1/3；四端D4等效K4的邻接导纳G/R、对角H/R。删开路内角后角块3端三角导纳p=2G(G+H)/(2G+H)，q=(G+H)^2/(2G+H)，缩放乘3。环傅里叶匹配λ(k)=6p(p+2q)(1-cos k)/(p^2+2p(q+1)+2q(1-cos k))；匹配k=π/2 eigen2(G+H)与π eigen4G，得G=7/6 H=7/30。相邻端R=4R/7，对角5R/7。需数值有限层迭代另验证。

环形梯形网：N>=3，双圈各N节点，每段及N条径向r，A外0 B内1(原图偏移一格，C外1)。R_AB=(sqrt3/2)r*coth(N arcosh2/2)-r/(2N)。对称/反对称Fourier eigen 2-2cos与4-2cos，R=r/N sum[(1-cos)/(2-2cos)+(1+cos)/(4-2cos)]，零模第一项省略。

一般桥臂R5函数只给R0与R∞不够，还需尺度R*= (R1+R3)||(R2+R4)，杀掉固定输入电流源即开路，再从桥臂端看电阻。R_eq=(R∞ R5+R0 R*)/(R5+R*)。务必独立验证，不要用把AB短接的Rth混淆。原题需补清这一信息。

数值电桥R1=10、R2=100、R3=20、R4=300、Rg=100、E=1.5左正右负。节点X=41/30 V，Y=7/5 V，Ig向上=1/3000 A；R1电流1/75、R2为41/3000、R3为1/200、R4为7/1500，总11/600 A。戴维南桥口Voc=E[300/320-100/110]，Rg外所见rth=10||100+20||300。三网孔J1=1/75,J2=41/3000,J3=11/600： (R1+Rg+R3)J1-RgJ2-R3J3=0；-RgJ1+(R2+Rg+R4)J2-R4J3=0；-R3J1-R4J2+(R3+R4)J3=E。

N维立方体R_N(k)=R/2^(N-1) sum_{s=1}^N sum_{j odd} binom(k,j)binom(N-k,s-j)/s。需展开Walsh特征向量和拉普拉斯eigen2s/R过程。N3体对角5R/6，面角3R/4，邻角7R/12。

微观Hall两载流子RH=(pµp²-nµn²)/[e(pµp+nµn)²]为弱B，需注明。Drude交流用e^-iωt时γ=1/τ-iω，σ=ne²/[m(γ²+ωc²)] [[γ,-ωc],[ωc,γ]]；ρ=m/(ne²)[[γ,ωc],[-ωc,γ]]；二维n是面密度、j面电流，ρyx=-B/(ne)、无单载流子经典纵向磁电阻。

双介质球体：内ε2σ2，外ε1σ1，内均匀Q初始。Qv=Q exp(-σ2t/ε2)，Qtotal=Q exp(-σ1t/ε1)，自由表面Qs=Qtotal-Qv。内ρ=3Qv/(4πa³)，Ein=Qv r/(4πε2a³)，Eout=Qtotal/(4πε1r²)，j=σE；外ρ0。

大气σ=σ0+a(r-R)²，R6.4e6m，σ0=3e-14 S/m,a=.5e-20 S/m³，Eground100V/m内向。j=-σ0E0 R²/r² er，E=j/σ，ρ=eps0σ0E0R²σ'/(r²σ²)，Qearth=-4πeps0R²E0，准稳态无补充τ=eps0/σ0，99%t=τln100~22.65min。强大气场不等于人体两端仍保持未扰动场，身体近等势会改变场；空气电导极低。

铝S=.1mm² I=.5mA T300K 每原子3自由电子 M.027kg/mol ρmass2700kg/m³ ρres2.8e-8Ωm。经典热速均值sqrt(8kT/πme)仅是Drude估计，实际需Fermi。停转线圈L500m,r.25m,ω300,Rtotal28Ω,Q10nC =>|q|/m=Lrω/(RQ)=1.339e11C/kg；解释此为该数据推得的测量值，不能硬改成精确e/me。

MHD原题欠通道几何与阻力规律，保留模型并补条件。沿x长l，板距d、宽w，面积S=l*w，Bz、v x，内阻ρd/S、ε=Bdv。假设压降黏阻ζv且p=ζv0，再p=ζv+jBl，I=Bdv/(RL+Ri)，v=v0/[1+B²dl/(ζS(RL+Ri))]。磁阻力总量IBd，功率IBdv=Iε。绝缘非磁介质开路D=0，P=eps0(κ-1)(E+v×B)，得到E=-(1-1/κ)v×B，电压大小(1-1/κ)Bdv。

注意functions.exec JS String.raw里不能出现未经处理的Markdown反引号，会SyntaxError整个调用不执行。apply_patch生成源可用String.raw且避开反引号。工具输出需窄读、过滤，避免长JSON。不要spawn子代理（没有明确授权）。每60秒内给简短中文进度。

第17章已写完四理论模块（2573/2538、1882/1762、1963/1943、1359/1190中文量当前/原），8例14练22解21图；39独立复算通过，核验必须用/opt/homebrew/bin/python3（系统python缺SciPy，bundled缺SymPy）。最终版重编session52422，需检查PDF、再人工看最终全部页和影响图、写visual并finalize。现在章节局部chseventeenpractice环境替代可分页practicebox以防题干/题图分开，注意审计工具若硬认practicebox，需采用局部重定义practicebox并保留其名称。第18章理论91—96、训练175—180、RC156已看全页和高清图；尚未写源。第19章尚未开始。

第18章硬题准备：
2立方体原标A000 B100 C110 D010 E001 F101 G111 H011。均取center=(1/2,1/2,1/2)，n=(1,1,1)/sqrt3，ri=kp*(ri0-(ri0·n)n)+kz*(ri0·n)n。初始kp=kz=1，沿AG拉到最长kp=0 kz=sqrt3；压到重合kp=sqrt(3/2) kz=0。12边保持l：边点三角径向rho与capheight h满足rho²+h²=l²，AG=3h；两三角高度±h/2，A/G高度±3h/2。常Bz,积分支路动生emf可去掉顶点梯度，剩eij=−B·Δ(ri×rj)/2，求节点KCL得均integrated V0，详见ch18_cube_derivation.json。Q_AE=0两种；Q_EF拉伸Bl²/(4R)压缩0；Q_FG两种Bl²/(4R)。须详述梯度吸收到积分节点势、开始/结束无电流，形变没有额外整体转动。
3多孔超导格冷却冻结初始normalflux，reactionimages currentimage−m at−z plus frozen+m at−a。F(z)=3mu0m²/(2π)[1/(16z^4)−1/(z+a)^4]。b<a时悬浮，Mg=F(b), T=2πsqrt{[1/(16b4)−1/(a+b)4]/[g(1/(4b5)−4/(a+b)5)]}。原题无质量，可用平衡消去，不能直接当Meissner Bnormal0。
4同轴炮：A_z内=mu0I/(2π)ln(b/a)对外导体A_z0；p_z+qA_z守恒，Δp_z=−qmu0E/(2πR_c)ln(b/a)。朝+z需qI<0；原图1电源内正、2内负，q>0接2。速度非相对论|Δp|/m或给v=c p/sqrt(m²c²+p²)。局部长直区域内整个开关阶段近似有效。
5支路r开关与R并联，在E和L主环中，beforecloseopensteadyI0=E/R；Req=rR/(r+R)。closeUab=E+[Req E/R−E]exp(−Req t/L)，openfromclosedsteadyUab=E+(E R/r)exp(−R t/L)。
6并联互感线：D=L1L2−M²>0,S=L1+L2−2M>0，Leq=D/S，I1=(L2−M)/S*I,I2=(L1−M)/S*I,I=E/R(1−exp(−Rt/Leq))，守恒C=(L1−M)I1−(L2−M)I2=0。突然断开非零总电流理想无寄生模型没有有限电压解，真实用弧/寄生C；形成单闭环后circulation=C/S=0本题；不要假装各自电流必然连续且总电流瞬间0能同时成立。原同向薄壁coax用remote returnradius c,b,a，W=1/2 Lcom(I1+I2)²+1/2 Lgap I1²，L1=Lcom+Lgap,L2=M=Lcom→I1=0,I2=I，来自initialzero的flux-memory，非任意直流电阻分流。
7两个同LC互感0<M<L，omega±=1/sqrt(C(L±M)),q1=Q/2(cosω+t+cosω−t),q2=Q/2(cosω+t−cosω−t)。完全转移q2=±Q同时i0需ω+t=nπ,ω−t=mπ，coprime m>n positiveoppositeparity，M/L=(m²−n²)/(m²+n²), Tmin=πn sqrt(C(L+M))。如需q2=+Q，n even,m odd；若q2=−Q，n odd,m even。不是一般M拍频总可完全转移。
8RC原156页：R1串联source，R2/C并联A-B；K闭合增加R3 A-B。U0=E R2/(R1+R2), Uinf=E(R2||R3)/(R1+(R2||R3)),tau=C(R1||R2||R3)，U=Uinf+(U0−Uinf)e^-t/tau，I1=(E−U)/R1,I2=U/R2,I3=U/R3,Ic=C dU/dt,Ic0=−U0/R3。
1滚动介质盘：原175图B在discplane水平x，运动t=(cosα,−sinα)verticalplane，axisnormaly，isolatedunchargedmetalplates、thinuniformdisc、nonmagneticκ=εr、ρdensity补清。由restframeinduced P=eps0(κ−1)(E+u×B)。两metalcapsequipotential使Enormal uniform,zeroeachfreeQ→Dmean0→E=−(κ−1)/κ wcm;旋转wrot=−ΩBx，mean0,meanx²=R²/4。用induced polarization Lagrangianextra=1/2 eps0V[(κ−1)/κ wcm²+(κ−1)meanwrot²]，或dotP×B力验证。mt=eps0VB²(κ−1)/κ(onlyvertical),Iextra=eps0VB²(κ−1)R²/4。a=g sinα/[1.5+β((κ−1)/κ sin²α+(κ−1)/4)],β=eps0B²/ρ。f=M(1/2+β(κ−1)/4)a,N=M[g cosα−β(κ−1)/κ a sinαcosα]。μmin=tanα[2+β(κ−1)]/[6+β(κ−1)]。需细核验这个移动介质模型，不能只用场能epsE²漏掉微观极化/运动项。已网查Rontgen primary PMC11667583和arxiv1612.01743，需读关键公式支持。不要反复加载全部旧chat。

第17章最终验收完成，27/6页8例14练22解21图39核验，sample_reviewed、已交付，恢复不得再次重编17。上段旧pending已失效。第18—19待完成。

第18章最终验收完成：21/7页8例14练22解16图37核验，sample_reviewed，已交付。恢复不得重复17/18。仅第19章待完成。第19章原理论97—110全部页已看contacts，高精98/99；原练181—186全页高清已看，186是爱因斯坦AB/激光题7后续c—f，旧prepare.py止185漏这一页，必须补source_manifest并纳入19台账；187空白，188以后是第20章不要编入19。第19章原理论四模块中文数5282(6.1含displacement+gauges+canonical dynamics)、1458(waves)、56(energy)、1691(radiation)。原理论只有1组fig6.1充电电容的两种跨面，但需添加分析图。尚未写ch19源。

第19章硬题已推导待写入/核验：
1圆盘电容ωR/c=x<1 axisEz=E0 J0(kr) e^-iwt，Bphi=−iE0/c J1(kr);I=-iω eps0 E0 2πR J1(x)/k,Q=eps0 E0 2πR J1(x)/k。按场能W_E=Q²/(2C_eff), W_B=L_eff I²/2，C0=eps0πR²/d,L0=mu0d/(8π),Ceff/C0=4J1(x)²/[x²(J0²+J1²)]，Leff/L0=2[1−J0J2/J1²]。C首频率修正可能−x4/192，L首+ x²/12，须符号独立核验。不能用无量纲修正弄乱无功功率/储能，原题把E储能称无功功率需改成能量。
2带电圆柱壳恒角加速度β：内Bz=mu0 σ β a t，Ephi=−mu0σβar/2，外Bz0,Ephi=−mu0σβa³/(2r)，外静电Er=σa/(eps0r)。内S_r=Ephi Bz/mu0<0，divS=−dt u_B;外S_z=Er Ephi? H outside axialB0 soS外0在忽略位移电流主导近似下但Ephi储能非零时间常量，无div与ut相合。壳表面−j·E供磁能，带电壳外静电Er与Bφ fromdisplacement current? σfixed noErtime, Ephi fixedβ givesdE/dt0所以outsideB0一致；insideBtime linear Ephi constant, MaxwellcurlB inside0 minusmu0 j+eps dE0=0，goodexceptinitialstartupcausality略。内S_r=−mu0σ²β²a² t r/2, W_B/l=πmu0σ²β²a4 t²/2,inputsurfacepower/l=πmu0σ²β²a4t matchesdt WB。电场energy内常量，近似需t≫a/c。全部外部场Ephi causesenergyflow? H outside0→S0, okaylatentenergyinitialalreadythere fromidealβt source turnon presumedquasi.
3normal plane waveEi=E0 cos(ωt−kz) ex incident+z, metalat0 occupiesz>0, vacuumz<0, perfectconductor limit。Er=−E0 cos(ωt+kz)ex, Btotat0=2E0/c cosωt ey。normalfrommetal tovacuum n=−ez, K=n×Hout=+2E0/(mu0c)cosωt ex。forceavgpressure eps0E0²=2Iavg/c, instantaneous? force sheet usesBaverage Bsurface/2, K×Bmean=K*Btot/2 givesinstantp=2eps0 E0² cos²ωt ->avgeps0E0²。Goodconductor finiteσ requires corrections/sigma orZ unknown; originalonly“good” give leading perfect-conductor and optionalZs boundaryreflectioncomplex。
4originalaxesOy向下,+z应向内；原文本B向外和×图冲突。新版明确right-handedx右,y下,z向内，E=E ey,B=B ez positive，q可正负，u=E/B>0,ω=qB/m。经典vx=u+(v0−u)cosωt,vy=−(v0−u)sinωt; turn strictv0>2u; t*=arccos[−u/(v0−u)]/|ω|; x*=u t*+sqrt(v0(v0−2u))/|ω|;y*=−v0/ω;vy*=−sgnω sqrt(v0(v0−2u));equalv0=2u touches0butno signreverse。Rel A_x=−By,phi=−Ey;px−qBy=p0, W−u px=K=γ0m(c²−u v0). Atpx0,W=K needK>mc² =>u<v0/[1+sqrt(1−v0²/c²)] strict; turningvy=−sgn(qB)c sqrt(1−(mc²/K)²). No-turn Bdom u<c periodicvx alwaysnonneg;Edomu>c W grows, vx=c²/u(1−K/W) tendsc²/u fromabove/belowdependingK, vy tendssgnq c sqrt(1−c²/u²);nullu=c vx→c,vy→0. Eg v0=.8c threshold.5c classicalthreshold.4c, relativityactuallycanallowmoreturn (source“未必”generalphrase corrected). Need sourceq sign curveillustrationchooseqnegative ifbenddown.
5given quadrupoleEM P=32/5 k_e q²Ω6R4/c5; coherentbinarymoment m1r1²+m2r2²=μR² ->P_G=32G μ²R4Ω6/(5c5)=32G4m1²m2²M/(5c5R5). Eorb=−GMμ/(2R);dotR=−64G³μM²/(5c5R³),dotΩ=96/5 (G Mchirp/c³)5/3 Ω11/3. Mchirp=(m1m2)3/5/M1/5,α3/5β1/5γ5/3δ11/3;orbitalf=Ω/(2π) λ=5/[96(2π)8/3] in(GMchirp/c³)^γ=λ dotf/f^δ。GWf=2forb coefficientπinstead2π. OfficialLIGO primaryP1600161 matchesGW convention; Nobel2017 and1993 searchedprimaryofficiallinks namescorrectBarish notBarrish, Hulse+Taylor1993; sourcehistory preservecautiously.
6twoelectricdipoles charges±q,bothmassm,separationl,rodcentersfixed,R≫l. J=ml²/2,p=ql,K=k_e p²/R³, quadraticU=K(θ1²+θ2²+θ1θ2) plusconstant. theta±=(θ1±θ2)/2,ω+²=3K/J=6k_e q²/(mR³),ω−²=K/J=2k_e q²/(mR³). θ1=initialsum/2 cosω+t+initialdiff/2cosω−t, θ2=sum/2cosω+t−diff/2cosω−t. Radiation longwaveR≪c/ω brightPtotal=2pθ+ =>ampldampingΓ+=p²ω+²/(6πeps0Jc³); antisymdipoleleading cancels,dampshigherorder(kR)². OptionalarrayintegralGamma−=p²ω−²/(60πeps0Jc³)*(ω−R/c)² (2/5 angularfactor) ifdoingquant. Original“思考”canqualitative bright vsdark withexplicitlongwaveassumption。
7laserfull185–186六问：A spontanrate,B=C stim/absorption multiplyphotonNUMBERdensity nν (notstandardenergy densityperHz convention). aτ2=1/A;b thermalnν=(A/B)/(exp(hν/kT)−1),donotassertA/B=8πν³/c³ sincecustomnumberdensity strictlymonochrome model. pumpE0→E2 atD,lowerE1 metastableτ1 sinksE0. weakbeam n2=D/A,n1=Dτ1 inversionAτ1<1. Fullsteadystate sumrate givesn1=Dτ1,n2=D(1+Bτ1nν)/(A+Bnν), Δn=D(1−Aτ1)/(A+Bnν). UnidirectionalI=hνc nν, G= (B/c)Δn=G0/(1+I/I_sat),G0=BD(1−Aτ1)/(cA), I_sat=A hνc/B. Cavity mirror1=1 mirror2R<1 lengthl,dualbeams± satisfydI+/dz=G(I++I−)I+,dI−/dz=−G(...)I−; productconstant, boundaryI+(0)=I−(0)=I0,I−(l)=R I+(l). smallsignal threshold2G0l>ln(1/R). Exactsteadyintegral G0l=uL+2I0/I_sat sinh uL, uL=.5ln1/R, outputIout=(1−R)I+(l)=I_sat[G0l−.5ln1/R]. Thusmaxidealsteadyoutputlinear vs l above threshold and0 otherwise. Saturation andcounterbeams mustincludednotfixedG unlimitedexponential. Ignorephase/spontbeamseed/pump saturation assourceidealmodel.
19theorycorrectionsneeded: charge conservationfixesdivaddedAmpere termnotunique wholeMaxwell, Lorenzgauge notsolepossiblecovariantgauge, scalar/vectorpotentials gauge-dependent notseparaterealfieldmomentum, free undampedelectron scattering netinputworkneedsweakradiationreaction lag, sourceThomas shouldThomson, Larmorinstant vsavg notconfuse, twooppositecharges coherentradiation cannotdivideP by2 toinferoneparticle. Phasor统一e^{i(kz−ωt)}, passiveεeff=ε+iσ/ω, kbranchIm≥0, goodconductor k=(1+i)/δ,δ=sqrt(2/(muσω)),Z=(1−i)sqrt(muω/(2σ)); E=iωA,B=ik×A。Electricdipole Efar=n×(n×pddot)/(4πeps0c²r),B=n×E/c;Pinstant=pddot²/(6πeps0c³),harmonicPavg=ω4p0²/(12πeps0c³),pointLarmorq²a²/(6πeps0c³),σThomson8πr_e²/3.
