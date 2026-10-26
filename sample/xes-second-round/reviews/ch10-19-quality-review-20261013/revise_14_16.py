from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def rep(file,old,new):
 p=ROOT/'chapters'/file;s=p.read_text();assert old in s,(file,old[:90]);p.write_text(s.replace(old,new,1))
rep('ch14-examples.tex',r'O(R^4/r^5)',r'O(k_{\rm e}QR^4/r^5)')
rep('ch14-examples.tex','另固定两中心，让B可绕垂直于A与连心线所成平面的轴自由转动，其转动惯量为I','另固定两中心和A的取向，令B的偶极矩始终位于$xz$平面，只允许它绕过自身中心、平行$y$轴的固定轴转动，绕该轴的转动惯量为I')
rep('ch15-equilibrium.tex',r'在电路近似中，每个电容支路已经对应一个独立场区，连接到节点$i$一侧的电荷为$C_{ij}(V_i-V_j)$。',r'''在电路近似中，每个电容支路已经对应一个独立场区。为避免与前面的麦克斯韦电容系数混淆，将正的支路电容记为$c_{ij}=c_{ji}\ge0$，连接到节点$i$一侧的电荷为$c_{ij}(V_i-V_j)$。若还存在节点$i$对参考地的支路$c_{i0}$，展开节点电荷式可知，电容矩阵的非对角元为$C_{ij}=-c_{ij}$（$i\ne j$），对角元为$C_{ii}=c_{i0}+\sum_{j\ne i}c_{ij}$。两种记号的符号不同，不能直接互换。''')
rep('ch15-examples.tex','三层介质和旁路真空','两层介质与真空旁路')
rep('ch15-examples.tex',r'$C_{AX}=C$、$C_{XB}=2C$、$C_{AY}=2C$、$C_{YB}=C$、$C_{XY}=C$',r'$c_{AX}=C$、$c_{XB}=2C$、$c_{AY}=2C$、$c_{YB}=C$、$c_{XY}=C$')
rep('ch15-examples.tex',r'都用$C_{ij}(V_i-V_j)$',r'都用正支路电容$c_{ij}(V_i-V_j)$')
rep('ch15-practice.tex','B｜接地球的电荷与电源交换','B｜定势球的电荷与电源交换')
rep('ch15-practice.tex','对同一线性静电介质中的两个有限电荷体系，证明',r'对同一线性、各向同性静电介质中的两组有限自由电荷分布$\rho,\rho^{\prime}$，证明')
rep('ch15-practice.tex','面电荷按面积分计入，远处边界项消失','自由面电荷按面积分计入，远处边界项消失')
rep('ch15-solutions.tex',r'''令$\uvec e_\theta$沿增大夹角的方向，位置受力和自身中心力矩分别为
\[
 F_r=\frac{k_{\rm e}p^2}{2}(A'\cos^2\theta+B'\sin^2\theta),\quad
 F_\theta=-\frac{k_{\rm e}p^2}{d}(A-B)\sin\theta\cos\theta,\quad
 \vect\tau=-k_{\rm e}p^2(A-B)\sin\theta\cos\theta\,\uvec e_\phi,
\]''',r'''为避免把位置转角与偶极子自身转角混淆，定义$\uvec t$沿偶极矩在垂直于$\uvec n$平面内的投影，即$\vect p=p(\cos\theta\uvec n+\sin\theta\uvec t)$，并令$\uvec u=\uvec n\times\uvec t$。位置受力与绕偶极子自身中心的力矩为
\begin{align*}
 F_r&=\frac{k_{\rm e}p^2}{2}(A'\cos^2\theta+B'\sin^2\theta),\\
 F_t&=\frac{k_{\rm e}p^2}{d}(A-B)\sin\theta\cos\theta,\\
 \vect\tau&=-k_{\rm e}p^2(A-B)\sin\theta\cos\theta\,\uvec u.
\end{align*}
保持实验室中的$\vect p$不变，把位置沿$+\uvec t$移动$\delta s$，径向单位矢量便朝$\vect p$转动，故$\delta\theta=-\delta s/d$；于是$F_t=(\partial W/\partial\theta)/d$。相反，固定位置让偶极子绕$+\uvec u$转动时$\theta$增大，力矩为$-\partial W/\partial\theta$。因此两者的角向符号相反。还可检验$dF_t\uvec u+\vect\tau=0$：绕球心的轨道力矩与自身力矩抵消，符合球体的旋转对称性。''')
rep('ch16-examples.tex',r'一个线性源的戴维南参数为$\mathcal E,r>0$',r'实际电源由理想电动势$\mathcal E>0$与唯一耗散内阻$r>0$串联组成，因而戴维南参数为$\mathcal E,r$')
rep('ch16-examples.tex','因此最大负载功率与最高能量比例是不同目标，','若只知道某个复杂有源网络的戴维南参数，只能确定端口行为，不能据此推断原网络所有内部耗散和真实能量利用比例。本题的$1/2$还依赖题设只有这一串联内阻耗散。最大负载功率与最高能量比例是不同目标，')
rep('ch16-practice.tex',r'在平面内的场为$(E\e^{-\ii\omega t},0)$',r'平面内总电场写为$(E_x,E_y)\e^{-\ii\omega t}$')
rep('ch16-practice.tex','求复面电导率及其逆，确定横向开路的纵向电阻率和霍尔系数。',r'求复面电导率及其逆，先说明$E_y=0$时是否存在横向电流，再施加$J_{sy}=0$的横向开路条件，确定纵向电阻率和霍尔系数。')
rep('ch16-solutions.tex','两矩阵相乘为单位阵，核对符号与分母。',r'两矩阵相乘为单位阵，核对符号与分母。若强制$E_y=0$，则$J_{sy}=ne^2\omega_cE_x/[m(\gamma^2+\omega_c^2)]$，一般不为零；横向开路时反而须由电荷积累建立非零的$E_y$，不能同时施加这两种边界条件。')
print('修订第14—16章完成')
