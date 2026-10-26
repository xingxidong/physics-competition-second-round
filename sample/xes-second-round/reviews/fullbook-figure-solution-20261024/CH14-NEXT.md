# 第14章续检

最终完成：build35442已退出0后运行两种检查。check_ch14.py为188/188；check_scope.py为讲义62页91图、训练10页25图，0问题，无空白或稀疏候选。全部最终62讲义页和10训练页已目视，最终变图f9/12/17/33/37/91逐图放大复核通过；其他图此前92图版本均已逐图看过。尾页重复图及末式删除后没有少步骤。全书尚未完成，第15章接续。

再续最新：首次92图、63讲义页和10训练页已全部逐图看完，讲义全部63页也已目视（训练尚未）。已修f12点电荷标签压箭头、f17圆环局部多余R标签挤线、f33两矢量重合标签、f92诱导过程的球/偶极/力/距离多处挤压，明确polarballs/polarfield横极轴旋转示意；f9净电量标签改Q>0移到放射线外，f37题图删除提前给方向的dF箭头。最近又为消除尾页大留白，删除练25S开头与Q重复的旧轨道图（保守段仍明确引用Q），保留推导中间的辐射能量流与中性球诱导图，S图锚点现在绑定第一幅RadiationS；同时删去与前一行完全相同的重复角积分末式，三项展开与三角边界值仍完整。此最后修改正在构建，最新session见工具输出。完成后必须先确认build彻底完成，再运行check_ch14与check_scope；不能边构建边查aux/PDF。曾误在45682运行时检查，187/188以及构建证据不一致均为读取了正在写入的aux/PDF，后续须用稳定构建重跑覆盖，不能当作物理错误或最终证据。此前稳定构建188项全通过。尚无最终14图页复核，不能标完成。

最新优先：ch14-review-figures.tex全部Q/S宏已创建，edit_ch14.py已应用（禁止重跑），root已input并章末恢复caption。所有35Q与35S已绑定，25裸S已包solution；例题Q图放在begin solution前。首次双版构建87963已成功，check_ch14.py已创建，初跑和check_scope14结果见下一工具；尚未目视任何14图或页，不能标完成。旧dipolepair已按真实同θ、不同φ重画为xz投影和横向投影；trihedral旧后端改调FullFourteenTrihedronBody{0}，大圆弧用同一3D投影下slerp准确绘制，S加边界有向箭头和E沿−z。图形示例α45，不改变题目一般条件。练25的S有零阶轨道、辐射能量流与中性球诱导过程三幅，后二者放在对应推导内部。例8S有内部/外部场及1/3、2/3能量分配条图。多数新增图尚未经目视，标签、投影与线框需重点查。

本章全部原始源已完整读完：root23/guide7、charge55、fieldmath122、gausspotential90、energy200、dipoles91、polarization126、symmetric99、examples242（10例且S在examplebox内部）、practice94（25练）、solutions415（25裸subsection）、diagrams192。不必重读原始全文。所有题干和分问必须保留，解答没有实际跳步；全书范围不得缩小。

已应用修改：root练习框breakable，solution标题与首图原生不分页惩罚；guide和practiceintro连续解释。旧图包装加原生nobreak。spherecurves/slab的未命名续段加forget plot，避免“体球”“电势”图例误用前一段样式。expansion源矢径与场点矢径从近共线改为非共线，真实首尾相接；scattering出射方向按tanTheta=1.875准确校正并加方向标签；movingring的环心/粒子标签错开；arc去掉提前给结果的E箭头；hemisphere去掉提前给结果的E箭头，r标签改题设R。其余旧图尚需逐图检查修改，尤其dipolepair两个相同极角/方位角的几何、trihedral一致3D投影。

已展开：例3盘面四极修正的环平均与径向二阶矩；练25由Binet方程到双曲线/偏心率能量、辐射积分三项展开、诱导散射横向力及cos^4积分。练9内联图label已移入caption实参。尚未创建ch14-review-figures、edit_ch14或check_ch14，未编译14。

结构缺口：35Q，其中22缺图；35S，其中25缺图。旧Q：ex1rod/ex3disk/ex4cavity/ex7dipolepair/ex9ringline，pr5arc/pr11quadrupole/pr19sectors/pr20twolines/pr21trihedral/pr22movingring/pr24hemisphere/pr25scattering。旧S：ex2graded/ex5pressure/ex10separatrix；pr3screened/pr6decreasing/pr8slab/pr9inlinecylinder/pr10crossplanes/pr22recoil/pr23saddle。25裸答案的inventory合成label是pr:001…025，而Q实际pr:01…25，binder key必须归一为int+02d，沿用13的修复。例题S在examplebox内：Q新图必须插到begin{solution}之前，不能放到end{examplebox}前（会落在答案后）。题干保留检查须先从examplebox body剔除整个solution，再比较真实题干。

拟定：旧ex4cavity图提前给完整E，移S，新增仅标R/a/O/C/d和条件的Q。旧arc/hemisphere的Q已删除E箭头，S需新增带分解/合成方向的图。所有Q/S绑定真实图caption，70讲义锚点/25训练锚点唯一。chapter14旧rTwoFourteenFigure没有legacylabel，直接FullFourteenExpectedNumber+caption实参绑定即可；章末恢复bookcaption。

新增Q计划：ex2GradedQ（rho随r）；ex4CavityQ替旧；ex5ExpansionQ固定Q R→2R；ex6DipoleResponseQ外势与两类小物体；ex8PolarizedQ；ex10OpposedQ负p向下/E0向上。练1TriangleQ、2CubeQ、3ScreenedQ给r>0场但未知中心电量、4SaddleQ给势、6DecreasingQ密度曲线、7ThickShellQ、8SlabQ、9CylinderQ、10PlanesQ、12OriginQ、13RingOscQ、14BallEnergyQ、15ContractionQ、16RadialPolarQ、17CavityFieldQ数值、18CoaxialQ两种取向、23PerpendicularQ。其余保留旧Q（可修改后端改善几何）。

新增S计划：ex1RodS（对称源元与分量）、3DiskS（轴两侧Ez与phi）、4旧cavity（从Q移）、6ResponseS、7TiltedS（EA分量/稳定Bp与小角）、8PolarizedEnergyS（内部场+1/3与2/3能量分配）、9RingLineS（力核收敛/势核不收敛）。练1TriangleS、2CubeS、4SaddleS、5ArcS（补E与dq分量）、7ThickShellS（a/b=.5示例分段E/phi）、11QuadrupoleS（P2角权重）、12OriginS、13RingOscS（轴恢复/横向失稳）、14BallEnergyS、15ContractionS、16RadialPolarS（体负/面正、内场反向）、17CavityFieldS（20k+11.294k=31.294k）、18CoaxialS、19SectorsS（两个径向对数截断项及合成）、20TwoLinesS（势沿垂直线方向的对数比）、21TrihedronS（单位球边界弧与矢量面积）、24HemisphereS（cosθ投影/向下合场）、25ScatteringS（轨道角与辐射能量流；第三问另补诱导偶极图）。旧S已有10保持并绑定。

待重点旧图物理：dipolepair目前A箭头(.9,.9)、B(.6,.9)既未说明3D投影又标同θ，需用明确投影或两个视图。trihedral目前顶点O在上、正z向下，三个棱画长可来自投影但未标一致；宜按u_j=(sinαcosφ,sinαsinφ,cosα)取真实一致投影，曲底三弧用大圆球面线性插值。polarballs的P画横向而正文z向，可坐标旋转示意但caption应明确图极轴；polarfield内向左、外右端→左端符合P向右，不能反箭头。spherecurves/slab图例已修。separatrix上半圆两侧箭头均向北极，符合Etheta<0。crossplanes四象限E=(sgnx,-sgny)与等势斜率xy正确。saddle主轴13.61度、u进v出、幂线指数-(sqrt17+1)/(sqrt17−1)正确。recoil左右坐标有各自归一化，右v=ωr0；须目视标签。

知识正文基本连续，无末尾成组清单。部分重复核对段可并回相关推导，不为删而删。能量Green边界符号、平均场球内偶极项、极化密度和表面跃变、外能区域均初读正确。

独立物理预核（待实际脚本验证）：ex2rho=r/R，Q=πrho0R³、E内~r²、phi内(4−x³)/3、U=4/7keQ²/R、内能1/14（总1/8）；ex3盘phi远场−QR²P2/(4r³)；ex4腔E=rho d/(3eps)，phi=rho[3(R²−a²)+d²−2r·d]/(6eps)；ex8极化球U=P²V/(6eps)，内1/3外2/3；pr6rho=1−x²，Q8πrhoR³/15，Emax2sqrt5rhoR/(27eps) at sqrt5R/3；pr7层phi rho/(3eps)(1.5b²−.5r²−a³/r)；pr9数值11.2941V；pr14数值2.69627e−6J；pr16rho_b−3beta/sigma_b betaR，内E−beta r/eps，phi beta(r²−R²)/(2eps)，U2πbeta²R⁵/(5eps)；pr17Ec31.2941kV/m；pr19E2keσsin(θ/2)ln(a/b)ux；pr21angular3sqrt3 βsin²α/(4sinβ)，βacos((3cos²α−1)/2)，α→π/2角积分→π；pr22omega²keQ²/(mR³)，s ellipse，max(r0,v/ω)≪R；pr23root±r0(sqrt(2/3),1/sqrt3)，r0³sqrt2kep/E0，H scale E0/(sqrt6r0)*[−7,−2sqrt2;−2sqrt2,4] plusz3，lambda±3(−1±sqrt17)/2，trace0；pr25radiationangle integral(2+e²)νinf+3sqrt(e²−1)，neutral inducedU−keq²R³/(2r⁴)，smallangle3πkeq²R³/(4mv0²b⁴)。

全书1—13本轮已完成，14进行中，15—25和当前26—28/H1—H6兼容、分卷/总册/ZIP仍待。O交付和元数据尚未更新，release_status保持not_ready。无活动构建会话，13最后构建35653已完成，check_scope13=0问题，140独立检查通过。
