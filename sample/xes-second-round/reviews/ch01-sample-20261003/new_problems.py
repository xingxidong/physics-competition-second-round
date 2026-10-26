"""Authored additions. Source identifiers belong to the internal ledger only."""
PROBLEMS = []
def add(key, level, title, stem, hint, solution, source):
    PROBLEMS.append(dict(key=key, level=level, title=title, stem=stem,
                         hint=hint, solution=solution, source=source))

add('n01','A','参数、轨迹与运动方向',r'''
取长度尺度 $\ell$ 和时间尺度 $\tau$，质点在 $t\geq0$ 满足
\[
 x=\ell(2+3q),\qquad y=\ell(3q^2-2q),\qquad q=t/\tau.
\]
求轨迹方程及实际经过的范围、速度和加速度；求 $y$ 最小时的位置、时刻和速率。
''',r'先消去无量纲参数 $q$，再用 $q\geq0$ 限定轨迹。最低位置只要求竖直速度为零。',r'''
由 $q=(x/\ell-2)/3$，有
\[
 \boxed{\frac y\ell=\frac13\left(\frac x\ell-2\right)^2
 -\frac23\left(\frac x\ell-2\right),\quad x\geq2\ell}.
\]
轨迹为抛物线的一部分，不包括 $x<2\ell$ 的延长线。速度与加速度为
\[
 \boxed{\vect v=\frac\ell\tau(3,6q-2)},\qquad
 \boxed{\vect a=\frac\ell{\tau^2}(0,6)}.
\]
令 $v_y=0$ 得 $q=1/3$，且 $\ddot y=6\ell/\tau^2>0$，所以
\[
 \boxed{t_*=\tau/3,\quad (x_*,y_*)=(3\ell,-\ell/3),\quad v_*=3\ell/\tau}.
\]
\rTwoOneFig{\draw[axis](0,0)--(4.5,0)node[right]{$x/\ell$};
\draw[axis](0,-.8)--(0,1.4)node[above]{$y/\ell$};
\draw[curve,domain=2:4.4,samples=55]plot(\x,{(\x-3)*(\x-3)/3-1/3});
\node[point,label=below:$P_{\min}$]at(3,-.333){};
\draw[vector](3,-.333)--(4,-.333);\draw[component](3,-.333)--(3,.8);
\node[below]at(2,0){$2$};\node[right]at(4,-.333){$\vect v$};\node[above]at(3,.8){$\vect a$};
}{最低点的速度水平、加速度竖直；轨迹从 $x=2\ell$ 开始。}
速率始终不小于 $3\ell/\tau$，所以经过最低点时没有静止，也不会沿原路返回。
''','ATLAS:1.1.7; physical14; printed5; dimensioned/generalized and added domain/minimum checks')

add('n02','A','匀加速圆周运动中的方向关系',r'''
质点从静止开始沿半径为 $R$ 的圆周运动，切向加速度大小恒为 $a_0>0$。
令它走过的弧长对应的圆心角为 $\theta\geq0$（不对 $2\pi$ 取模）。求 $v(t)$、$\theta(t)$，
以及 $t>0$ 时总加速度与速度方向的夹角 $\phi$；求两加速度分量大小相等的时刻。
''',r'先分别写 $a_\tau$ 与 $a_n$，二者正交；夹角须相对于切向速度定义。',r'''
由速率的初值 $v(0)=0$ 积分得
\[
 v=a_0t,\qquad s=\tfrac12a_0t^2,\qquad
 \boxed{\theta=\frac{a_0t^2}{2R}}.
\]
加速度的切向分量是 $a_0$，法向分量是 $v^2/R=a_0^2t^2/R$，故
\[
 \boxed{\tan\phi=\frac{a_n}{a_\tau}=\frac{a_0t^2}{R}=2\theta},
 \quad 0<\phi<\pi/2.
\]
\rTwoOneFig{\coordinate(P)at(0,0);\draw[vector](P)--(2.3,0)node[right]{$\vect v,\ a_\tau$};
\draw[component](P)--(0,1.6)node[above]{$a_n$};\draw[vector](P)--(2.3,1.6)node[right]{$\vect a$};
\draw[guide](0,1.6)--(2.3,1.6)--(2.3,0);\draw(.6,0)arc(0:34.8:.6);\node at(.85,.27){$\phi$};
}{沿当前速度取水平切向，法向指向圆心；矢量图不表示圆的位置。}
两分量相等时 $a_0^2t^2/R=a_0$，于是
\[
 \boxed{t=\sqrt{R/a_0},\quad \theta=1/2,\quad\phi=\pi/4}.
\]
初始瞬间速度为零，“与速度的夹角”尚无定义；只能说 $t\to0^+$ 时 $\phi\to0$。
这里“匀加速”指切向加速度恒定，总加速度矢量并不恒定。
''','CHENG:练习2-12; physical44; printed32; added time and zero-speed boundary')

add('n03','A','飞行器抛物的两种观察',r'''
飞行器在离水平地面高 $H$ 处以恒速 $U>0$ 沿 $+x$ 飞行。
它把小包以相对自身的水平速度 $-w\uvec e_x$ 抛出，$w>0$。忽略空气阻力。
求落地时间、小包与飞行器的水平距离，以及小包落地前对地的速度。
分别讨论 $U>w$、$U=w$、$U<w$ 时速度的水平指向。
''',r'飞行器系适合算相对水平距离；落地速度必须回到地面系。',r'''
以抛出位置的地面投影为原点，$+y$ 向上。抛出时包的对地初速度是 $(U-w,0)$，故
\[
 x_P=(U-w)t,\qquad y_P=H-\tfrac12gt^2,
 \qquad x_F=Ut.
\]
由 $y_P(T)=0$ 得
\[
 \boxed{T=\sqrt{2H/g}},\quad
 \boxed{x_F-x_P=wT},\quad
 \boxed{\vect v_P(T)=(U-w,-\sqrt{2gH})}.
\]
\rTwoOneFig{\draw[ground](-1.7,0)--(3.6,0);
\node[point,label=above:$F_0$]at(0,2){};\draw[vector](0,2)--(2.5,2)node[right]{$F(T)$};
\draw[curve,domain=0:1,samples=40]plot(-1.3*\x,{2*(1-\x*\x)});
\node[below]at(-1.3,0){$P(T)$};\draw[guide](2.5,2)--(2.5,0);
\draw[<->](-1.3,-.45)--(2.5,-.45)node[midway,below]{$wT$};
}{图示 $w>U$ 的分支；相对距离用两物体同一时刻的位置比较。}
当 $U>w$，落地速度向右下；当 $U=w$，小包在地面系竖直下落；当 $U<w$，速度向左下。
对非竖直情形，与水平线的锐夹角为
$\arctan[\sqrt{2gH}/|U-w|]$，须再说明左右方向。
不能把相对速度 $-w$ 直接当作对地水平速度。$w\to0$ 时小包始终在飞行器正下方。
''','ATLAS:1.3.1; physical39-40; printed30-31; generalized and added direction branches')

add('n04','A','最近距离不一定意味着相遇',r'''
两质点的相对位矢初始为 $\vect r_0=(L,H)$，相对速度恒为 $\vect v=(-u,-v)$，其中 $L,H,u,v>0$。
求 $t\geq0$ 的最近时刻与最小距离，并写出相遇条件。若去掉各量为正的限制，应如何修正最近时刻？
''',r'使距离平方最小，检验驻点是否在允许的时间区间内。',r'''
相对运动是一条直线，
\[
 d^2(t)=(L-ut)^2+(H-vt)^2.
\]
求导并令零，得到
\[
 \boxed{t_*=\frac{uL+vH}{u^2+v^2}},\qquad
 \boxed{d_{\min}=\frac{|vL-uH|}{\sqrt{u^2+v^2}}}.
\]
由于 $L,H,u,v>0$，$t_*>0$ 且二阶导数 $2(u^2+v^2)>0$，确是最小值。
最近点处 $\vect r(t_*)\cdot\vect v=0$，即最短连线垂直相对速度。
\rTwoOneFig{\coordinate(O)at(0,0);\coordinate(P)at(2,2);
\draw[axis](-.4,0)--(3.7,0);\draw[axis](0,-.2)--(0,2.7);
\draw[vector](O)--(P)node[midway,below right]{$\vect r_0$};
\draw[curve](-1,.5)--(3.3,2.65);\draw[vector](P)--(1,1.5)node[above]{$\vect v$};
\coordinate(H)at(-.4,.8);\draw[guide](O)--(H)node[midway,left]{$d_{\min}$};
}{把一个质点固定在相对系原点后，另一个质点沿直线经过；最小距离是原点到该直线的垂距。}
相遇需 $d_{\min}=0$，故 $vL=uH$，同时 $T=L/u=H/v>0$。
一般情形（相对速度非零）应取
\[
 \boxed{t_{\min}=\max\{0,-\vect r_0\cdot\vect v/|\vect v|^2\}}.
\]
若相对速度为零，距离恒定；仅当初始位置重合时才始终相遇。几何直线相交不代表两物体在同一时刻到达交点。
''','EDITORIAL:relative-motion diagnostic; compared with chapter1 interception and ATLAS relative-motion section')

add('n05','A','光斑在直墙上的运动',r'''
点光源 $O$ 到直墙的垂直距离为 $h$。窄光束在包含墙面法线的平面中以恒角速度 $\Omega>0$ 转动。
从墙的垂足起沿墙量坐标 $y$，光束偏离法线的角为 $\theta=\Omega t$，讨论 $|\theta|<\pi/2$。
忽略传播延迟，求光斑的速度和加速度，说明 $\theta\to\pi/2$ 时结果发散的含义。
\rTwoOneFig{\draw[ground](3,-.5)--(3,2.8);\node[left]at(0,0){$O$};
\draw[guide](0,0)--(3,0)node[midway,below]{$h$};\draw[vector](0,0)--(3,2);
\node[right]at(3,0){$H$};\node[right]at(3,2){$P$};\draw(.6,0)arc(0:33.69:.6);\node at(.9,.27){$\theta$};
\node[right]at(3,1){$y$};}{光斑是光束与墙的几何交点。}
''',r'先写相似三角形给出的 $y(\theta)$，再两次求导。',r'''
由直角三角形得 $y=h\tan\theta$，故
\[
 \boxed{\dot y=h\Omega\sec^2\theta},\qquad
 \boxed{\ddot y=2h\Omega^2\sec^2\theta\tan\theta}.
\]
虽然光束匀速转动，光斑并不沿墙匀速。$\theta=0$ 时速度最小，为 $h\Omega$，此刻加速度为零。
$\theta<0$ 时光斑朝 $+y$ 运动但速率减小；$\theta>0$ 时速率增大。
接近掠射方向时，有限角变化对应极大的交点位移，于是几何模型给出的速度发散。
光斑不是沿墙运动的同一物质点；该发散不能当作物体或信号沿墙无限快传播。
本题忽略传播延迟，靠近掠射方向时要特别注意这一近似，不把几何速度当作光速。
''','EDITORIAL:geometric-point identity; prepares contact and tangent-rod problems')

add('n06','A','扩张圆与直线的交点',r'''
平面上的圆以固定点 $O$ 为圆心，半径按 $r=ct$ 增长，$c>0$。固定直线的方程为 $y=h>0$。
取圆与直线右侧交点 $P$，求其坐标、速度和加速度，并讨论交点刚出现时的行为。
\rTwoOneFig{\draw[axis](-.3,0)--(3.6,0)node[right]{$x$};\draw[axis](0,-.2)--(0,3.2)node[above]{$y$};
\draw[curve](0,0)circle(2.5);\draw[ground](-2.9,1.5)--(3.2,1.5);
\node[point,label=above right:$P$]at(2,1.5){};\draw[guide](0,0)--(2,1.5)node[midway,below right]{$ct$};
\node[left]at(0,1.5){$h$};}{几何交点随圆扩张而移动；图中取右侧分支。}
''',r'只在 $t\geq h/c$ 有交点；对 $x^2+h^2=c^2t^2$ 求导。',r'''
由题图几何关系及 $x\geq0$，
\[
 \boxed{x=\sqrt{c^2t^2-h^2},\quad y=h},\qquad t\geq h/c.
\]
在 $t>h/c$ 的普通点，
\[
 \boxed{\dot x=\frac{c^2t}{x}},\qquad
 \ddot x=\frac{c^2}{x}-\frac{c^4t^2}{x^3}
 =\boxed{-\frac{c^2h^2}{x^3}}.
\]
交点向右运动，速率从无界的右极限逐渐减小到 $c$。令 $t=h/c+\delta t$，
则 $x\simeq\sqrt{2ch\,\delta t}$，平方根起始行为解释了导数为何发散。
交点并非沿圆面运动的一个固定标记，更不是沿直线传输的同一物质点。
在相切的出现时刻 $x=0$，含 $1/x$ 的普通点公式只能讨论极限；不能给出有限瞬时速度。
''','EDITORIAL:implicit constraints and degenerate geometry')

add('n07','B','有风条件下的往返航程',r'''
飞机相对空气的速率恒为 $V$，可用燃料支持的飞行时间为 $T_0$。风速矢量恒为 $\vect w$，
其大小 $w<V$。飞机沿给定地面直线方向 $\uvec e$ 去往目的地，再沿原路返回。
设 $w_\parallel=\vect w\cdot\uvec e$，$w_\perp$ 为风的垂直分量大小。
求最远目的地距离 $D$；固定 $w$ 时，哪个地面航向使 $D$ 最大？
\rOneWind
''',r'去程和返程都必须抵消横风；余下的沿线空速相同，但风的沿线贡献符号相反。',r'''
为使地面航迹沿规定直线，空速垂直分量必须是 $-\vect w_\perp$。
因此沿线空速分量的大小为
\[
 s=\sqrt{V^2-w_\perp^2}.
\]
去程地速为 $s+w_\parallel$，返程沿返航方向的地速为 $s-w_\parallel$。
由于 $s^2-w_\parallel^2=V^2-w^2>0$，两者均为正。
总时间条件给出
\[
 \frac{D}{s+w_\parallel}+\frac{D}{s-w_\parallel}=T_0,
 \qquad
 \boxed{D=\frac{T_0(V^2-w^2)}{2\sqrt{V^2-w_\perp^2}}}.
\]
固定 $w$ 时，分子固定，分母随 $w_\perp$ 增大而减小。
因此最大航程在航迹垂直风向时取得：
\[
 \boxed{D_{\max}=\frac{T_0}{2}\sqrt{V^2-w^2}}.
\]
沿风向往返时，$D=T_0(V^2-w^2)/(2V)$，反而更小；顺风节约的时间不能抵消逆风多花的时间。
无风极限为 $VT_0/2$。若用静风总航程 $R_0=VT_0$ 表示，代入即可。
该模型假设耗油率与时间对应且不受航向影响，转弯耗时忽略。
''','ATLAS:1.3.4; physical41-42; printed32-33; rederived in parallel/perpendicular components and added optimization')

add('n08','B','旋轮线的曲率与尖点',r'''
给定运动方程
\[
 x=R(\theta-\sin\theta),\quad y=R(1-\cos\theta),\quad\theta=\Omega t,
 \qquad R,\Omega>0.
\]
求一拱 $0<\theta<2\pi$ 内的速率、切向加速度、法向加速度和曲率半径；
讨论最高点与两端尖点，说明哪些量在尖点必须用极限理解。
\rOneCycloid
''',r'先求速度和加速度的直角分量。尖点处 $v=0$，应先在开区间化简，再考察单侧极限。',r'''
直接求导得到
\[
 \vect v=R\Omega(1-\cos\theta,\sin\theta),\qquad
 \vect a=R\Omega^2(\sin\theta,\cos\theta).
\]
在 $0<\theta<2\pi$ 内，$\sin(\theta/2)>0$，故
\[
 v=2R\Omega\sin(\theta/2),\qquad
 \boxed{a_\tau=R\Omega^2\cos(\theta/2)}.
\]
总加速度大小恒为 $R\Omega^2$，从正交分解得
\[
 \boxed{a_n=R\Omega^2\sin(\theta/2)},\qquad
 \boxed{\rho=\frac{v^2}{a_n}=4R\sin(\theta/2)}.
\]
最高点 $\theta=\pi$ 时，$v=2R\Omega$、$a_\tau=0$、$a_n=R\Omega^2$、$\rho=4R$。
尖点处，速度为零，但由直角分量计算的加速度仍是 $(0,R\Omega^2)$。
一拱内趋近两端时 $a_n\to0$、$\rho\to0$；这些是极限，不是把 $v=0$ 代入 $v^3/|\vect v\times\vect a|$ 得到的普通值。
若把轨迹继续到下一拱，速率在尖点附近按 $R\Omega^2|t-t_c|$ 变化，
速率导数左右极限相反，所以尖点不能赋予唯一的切向加速度标量。
这并不妨碍直角坐标中的加速度矢量存在。
''','ATLAS:1.2.2; physical32-33; printed23-24; shifted phase and clarified cusp limits')

add('n09','B','转盘上再次转动的杆',r'''
水平盘绕固定点 $O$ 以角速度 $\Omega>0$ 逆时针匀速转动，盘上固定点 $A$ 满足 $OA=a$。
长 $b$ 的杆 $AP$ 又相对盘以同样的角速度 $\Omega$ 逆时针转动。$t=0$ 时 $OA$、$AP$ 都沿地面系的 $+x$ 方向。
求 $P$ 对地的速度与加速度，求它们的大小最大值，并给出 $\Omega t=\pi/2$ 时的矢量结果。
\rOneTwoRotations
''',r'先在地面系写两个转角：$OA$ 转过 $\Omega t$，$AP$ 转过 $2\Omega t$。',r'''
取固定直角坐标系，以 $\theta=\Omega t$ 记盘的转角，位置为
\[
 \vect r_P=a(\cos\theta,\sin\theta)+b(\cos2\theta,\sin2\theta).
\]
对两个位矢分别求导，得到
\[
 \boxed{\vect v_P=\Omega\left[a(-\sin\theta,\cos\theta)
 +2b(-\sin2\theta,\cos2\theta)\right]},
\]
\[
 \boxed{\vect a_P=-\Omega^2\left[a(\cos\theta,\sin\theta)
 +4b(\cos2\theta,\sin2\theta)\right]}.
\]
两转动项的方向夹角为 $\theta$，所以
\[
 v_P^2=\Omega^2(a^2+4b^2+4ab\cos\theta),\qquad
 a_P^2=\Omega^4(a^2+16b^2+8ab\cos\theta).
\]
对于 $a,b>0$，两者在 $\cos\theta=1$ 时达到最大：
\[
 \boxed{v_{\max}=\Omega(a+2b),\qquad a_{\max}=\Omega^2(a+4b)}.
\]
当 $\theta=\pi/2$，
\[
 \boxed{\vect v_P=\Omega(-a,-2b)},\qquad
 \boxed{\vect a_P=\Omega^2(4b,-a)}.
\]
若取 $a=b=R/2$，该时刻大小分别为 $\sqrt5R\Omega/2$ 和 $\sqrt{17}R\Omega^2/2$。
把杆相对盘的角速度误当作杆对地角速度，会漏掉速度中的系数2和加速度中的系数4。
''','CHENG:例题2-4; physical78-79; printed66-67; generalized two lengths and fixed inertial components')

add('n10','B','两根绳与两级动滑轮',r'''
各绳不可伸长且始终绷紧，轮半径忽略，所有变长绳段均竖直。
绳I一端固定在顶端，向下绕过动滑轮 $P$，再向上经过固定导向轮后向下连接端点 $A$。
绳II一端固定在 $P$ 的轴上，向下绕过更低的动滑轮 $Q$，再向上经过另一固定导向轮后向下连接端点 $B$。
所有高度坐标 $y$ 从同一顶端水平线向下量。若 $\dot y_A=u(t)$、$\dot y_B=v(t)$，求两动滑轮的速度和加速度。
\rTwoOneFig{
\begin{scope}\draw[ground](-.5,3)--(2.7,3);\draw[thick](0,3)--(0,1.5)arc(180:360:.35)--(.7,3)--(1.5,3)--(1.5,1.9);
\draw[fill=white](.35,1.5)circle(.35);\node[right]at(.75,1.45){$P$};\node[right]at(1.5,1.9){$A$};\node at(.8,.4){绳I};\end{scope}
\begin{scope}[xshift=5cm]\draw[ground](-.5,3)--(2.7,3);\node[left]at(0,2.25){$P$轴};
\draw[thick](0,2.25)--(0,.9)arc(180:360:.35)--(.7,3)--(1.5,3)--(1.5,1.8);
\draw[fill=white](.35,.9)circle(.35);\node[right]at(.75,.85){$Q$};\node[right]at(1.5,1.8){$B$};\node at(.8,.1){绳II};\end{scope}
}{两根绳分别画出；绳II左端随 $P$ 轴运动，不能把它当作固定端。}
''',r'先逐段列绳长：绳II的左段长度包含差值 $y_Q-y_P$。',r'''
绳I的两段绕向 $P$ 的长度各为 $y_P$，另有端点段 $y_A$，故
\[
 2y_P+y_A=L_1.
\]
绳II的左段为 $y_Q-y_P$，右段为 $y_Q$，再加末端段 $y_B$，故
\[
 2y_Q-y_P+y_B=L_2.
\]
常量 $L_1,L_2$ 已扣除固定段。分别求导并顺次消元：
\[
 \boxed{\dot y_P=-\frac u2},\qquad
 \boxed{\dot y_Q=-\frac u4-\frac v2}.
\]
再次求导得
\[
 \boxed{\ddot y_P=-\frac{\dot u}2},\qquad
 \boxed{\ddot y_Q=-\frac{\dot u}4-\frac{\dot v}2}.
\]
例如 $B$ 固定、$A$ 向下匀速拉动时，$P,Q$ 分别以 $u/2,u/4$ 向上运动。
若要让 $Q$ 保持静止，应令 $v=-u/2$，即 $B$ 以 $u/2$ 向上运动。
这些约束是线性的，速度比例不随位置变；斜绳提升题的比例随位置变，二次求导才会额外出现速度平方项。
''','EDITORIAL:two independent rope constraints; compared with original chapter rope derivation')
