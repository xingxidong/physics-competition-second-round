# 第19章续检

当前优先：edit_ch19.py已创建并应用，不得重跑。全部22题/22解答已绑定，8例补标签，13缺Q/13缺S补入，例6旧CoaxFlow题图换给定源Q，例4/7/8解答的旧辅助图分别换专用InterfaceS/ConeS/ThomsonS，原helper标签保留。全部旧inline标签已移进caption正文。首次build19已启动，实际会话号看最新工具返回（尚未完成，严禁同时运行检查或修改19源）。尚未创建check_ch19，尚未目视任何19新图页；必须完整独立检查和所有图页目视后才能标完成。18最终33L8T48图257项检查已完成，全书其余仍须继续。

最新：ch19-review-figures.tex已创建并root输入，定义全部计划补图宏及重画ChNineteenInterface（传播箭头k与横向E/H分开）、专用反射S/极锥S/ThomsonS；CoupledDipoles现按25/18度变量真正生成两杆端点与角弧。root本地breakable/nobreak、lines before break4、章末caption恢复已设置。尚未写edit_ch19.py、尚未绑定/编译；刚重跑inventory.py后位置有效（若随后先改文字又失效）。当前没有运行中的构建/检查会话。18最终33L8T48fig已完成257全部检查及变动尾页目视，正式接续19。

下一步：按出现顺序给8例补ex:01—08；13缺Q映射ex1 CapQ/ex2 UniformQ/ex3 PureQ/ex5 SkinNumericQ/ex7 DipoleQ/ex8 ThomsonQ，pr gauge GaugeQ/polarization PolarQ/skin SkinPowerQ/pulse PulseQ/damping DampingQ/oblique ObliqueQ/lorentz LorentzQ；另把ex6题图旧ChNineteenCoaxFlow换FullNineteenCoaxQ（S旧CoaxFlow保留）。缺S映射ex3 PureS，pr capacitor CapS/shell ShellS/reflection ReflectionS/cross CrossS/chirp ChirpS/dipoles DipolesS/laser LaserS/gauge GaugeS/polarization PolarS/pulse PulseS/damping DampingS/oblique ObliqueS。原ex4/7/8的SolutionDraw第二实参分别换FullNineteenInterfaceS/FullNineteenConeS/FullNineteenThomsonS，保留其旧标签和题目分问。旧inline标签移入caption文字。全部22题/22S加真实绑定及有实质图文解释，再首次构建19。

已开始修改19：guide/practiceintro改连续讲解，potentials用两个调和函数逐项算梯度/散度/边界替换罗列；旧SolutionDraw标签移入caption实参。solutions已补Bessel两分子的级数与相消系数、双偶极反相远场相位差到球面二/四阶矩与16pi/15、两模态能量到Gamma的因子2、双向激光乘积不变与u方程/输出sinh消元，并加Iout<hnu D L能量上界。尚未修改19图、未创建review文件、未绑定、未构建；inventory位置因这些文字改动已过期，编辑插图前必须重跑inventory.py。

全部19源已通读（solutions剩余146—结束、diagrams也已读），仍未修改。确定待修：旧ChNineteenInterface把标E_i/E_r/E_t的箭头画在传播方向上，易误成纵波，改传播k箭头与横向E/H分开；题图不提前给r负号，S另给实际反射相位。例6旧CoaxFlow题图已给S轴向结果，应换给定源图，把旧图保留S。CoupledDipoles定义了25/18度变量却两杆实际都画相同角，改实际参数生成端点与角弧。ChNineteenSolutionDraw label在caption后需移入实参。

解答待展开：双偶极反相远场相位差-2i sin(kR n_x/2)到小参数kR n_x，再由球面二阶/四阶矩算16pi/15及Gamma_-；同相/反相模态总能量与平均功率到振幅衰减率的因子2；电容Bessel能量比的首项相消与Ceff x4/192、Leff x2/12；激光双束乘积不变的导数和输出(1-R)e^u=2sinh u，并用Iout<=hnu D L解释能量上界。交叉场经典/相对论已逐式读，触零与反号边界正确，后续独立检查需包括u<c/u=c/u>c及K正负。全部知识多为连续，但guide/practiceintro列表与potentials一串调和函数需要重写。

最新：第18章已完成最终48图34L8T页目视、257独立检查及自动0问题，无空白页；开始正式接续19。19的solutions1—145行已完整读过（电容、加速壳、反射、交叉场、双星啁啾质量），未发现待改错误，需独立复核；还剩solutions146行以后和全部diagrams未读。其余正文/8例/14训练已全部读，未修改任何19源。

已完整读root、guide、equations、potentials、dynamics、waves、energy、radiation、8例题与14训练题。尚未读solutions与diagrams，尚未修改第19章任何源，不要从局部阅读推断全章通过。初始缺13题图/13解答内图，8例多数无标签，需按出现顺序补ex:01—08。第18章仍在最终图页检查，优先完成18再进入19修改。

阅读提示：知识大部分已有连贯推导，但guide与practiceintro仍为方法/训练列表，potentials中调和函数例子一串罗列可选两例逐项算梯度与拉普拉斯后解释余留边界，不必删有用函数。后续需核对能流与被动支路、三种规范、交叉场经典/相对论边界（速度触零与真反号分开）、电容Bessel修正、耦合偶极辐射、激光饱和与双向腔解等完整解答，不能只修文风。

目前18独立257项已首轮通过但新两幅同轴图/投影/串联图需最终构建后重检。全书1—17完成，整体release_status仍not_ready，余18—28/H1—H6、分卷/总册、源码包和最终发布均未完。
# 第19章最终复核完成（本段优先）

最终构建46676成功；讲义38页50图、训练7页14图。check_scope26118为0问题，check_ch19 78058为194/194通过。全部50图及38+7页已经目视；斜入射题图与解答图最后移动标签后再次放大检查，尾页没有少量文字单独溢出。原题22道及分问完整保留，44个讲义、14个训练图锚点真实唯一。历史事实主源核验记录见ch19-history-sources.md。

edit_ch19.py已应用，不得重跑。后续只在全书合编时验证兼容，不得用本章完成代替全书完成。下一章20：正文、例题、训练及全部解答已读，图源尚需补读，尚未修改。

