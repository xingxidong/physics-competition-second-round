from pathlib import Path
C=Path('chapters')
def change(file,old,new):
 p=C/file;s=p.read_text();assert old in s,(file,old[:80]);p.write_text(s.replace(old,new,1))
change('ch12-diagrams.tex',r'$T_w<T_d$',r'$T_w<T_{\rm dry}$')
p=C/'ch19-dynamics.tex';b=p.read_bytes();assert b.count(b'\r')==5;p.write_bytes(b.replace(b'\r',br'\r'))
change('ch17-examples.tex','无自由电流。求束缚电流','无自由电流，无外加场，远处磁场趋零。求束缚电流')
p=C/'ch17-practice.tex';s=p.read_text();start=s.index(r'\label{r2ch17:pr:nonuniform}');end=s.index(r'\end{practicebox}',start);block=s[start:end];print(block)
s=s[:start]+block.replace('求','无外加场，远处磁场趋零。求',1)+s[end:];p.write_text(s)
change('ch18-practice.tex','求使小球沿$+z$发射的开关位置和最终动量、速度。','（1）在补充轴向场边界$E_z(b,t)=0$的给定电流近似下，求使小球沿$+z$发射的开关位置和最终动量、速度。（2）若只给回路总电阻而未给该场边界，结果是否唯一？')
change('ch18-practice.tex','若非相对论条件不成立，另给速度修正。','若非相对论条件不成立，另给速度修正。第一问把电流薄层视为外部控制的场源，不再对内筒施加理想导体的零切向电场条件；$r_0$只用来指定电流终值。')
change('ch18-solutions.tex',r'内筒长直区的磁场为零，但磁矢势可以不为零。取外筒$A_z(b)=0$',r'''先由实际场边界确定轴向电场，不能仅凭磁矢势非零判断小球受力。准静态下$a<r<b$有$B_\varphi=\mu_0I/(2\pi r)$。法拉第方程给$\partial_rE_z=\partial_tB_\varphi$，因而
\[
 E_z(r<a,t)=E_z(b,t)-\frac{\mu_0\dot I}{2\pi}\ln\frac ba.
\]
题给第一问的$E_z(b,t)=0$才使内区总场等于后一个感应项。可取外筒$A_z(b)=0$''')
change('ch18-solutions.tex','标势不沿$z$变化，因此','在这个规范和题给场边界下，标势不沿$z$变化，因此')
change('ch18-solutions.tex','就须另解耦合过程。','''就须另解耦合过程。

第二问不能唯一确定。若外筒处还存在轴向场$E_b(t)$，同一推导给
\[
 p_{zf}=q\int E_b(t)\dd t-\frac{q\mu_0\Delta I}{2\pi}\ln\frac ba.
\]
总电阻与电流终值不足以确定第一项，它取决于供电、导体电阻分布和表面电荷。若另把内筒设成理想导体，切向总电场须为零，空腔内均匀轴向场也为零；这时标势项会抵消所算的矢势时间导数，不能仍用第一问的加速公式。场边界是物理条件，选择规范不能代替它。
'''.replace('\\','\\'))
# Note: following strings are raw to preserve TeX control sequences.
change('ch18-solutions.tex','重根情形取连续极限，复根情形合并为实的衰减正弦。',r'''令$\gamma=R/(2L)$、$\omega_0^2=k_B^2/(mL)$。临界阻尼$\gamma=\omega_0$时，直接满足两个初值的实解为
\[
 v=v_\infty+[-v_\infty+(F/m-\gamma v_\infty)t]\e^{-\gamma t}.
\]
欠阻尼$\gamma<\omega_0$时，令$\Omega=\sqrt{\omega_0^2-\gamma^2}$，则
\[
 v=v_\infty+\e^{-\gamma t}
 \left[-v_\infty\cos\Omega t+
 \frac{F/m-\gamma v_\infty}{\Omega}\sin\Omega t\right].
\]
两种情况下电流仍由$I=(F-m\dot v)/k_B$求出，$t=0$均给$I=0$。''')
change('ch16-microscopic.tex','平方温度项来自阶跃两侧对称的热激发，奇数阶的某些贡献相消。',r'''这个展开的首项可直接推导。令$\vartheta=k_{\rm B}T$，将积分在$\mu$两侧分开，再以$x=|E-\mu|/\vartheta$换元。略去$\mu/\vartheta\gg1$时指数小的带底误差，有
\[
 \Delta=\vartheta\int_0^\infty
 \frac{H(\mu+\vartheta x)-H(\mu-\vartheta x)}{\e^x+1}\dd x
 \simeq2\vartheta^2 H'(\mu)\int_0^\infty\frac{x}{\e^x+1}\dd x.
\]
被积函数的常数项相消；展开$1/(\e^x+1)=\sum_{n=1}^\infty(-1)^{n-1}\e^{-nx}$，并用$\int_0^\infty x\e^{-nx}\dd x=1/n^2$，得积分为$\sum_{n\ge1}(-1)^{n-1}/n^2=\pi^2/12$。最后一个求和是平方倒数和$\pi^2/6$扣除两倍偶数项。因此$\Delta=(\pi^2/6)\vartheta^2H'(\mu)$，说明首个修正为何是温度的平方，而不是仅凭公式记住系数。''')
change('ch19-solutions.tex','它们来自圆柱波动方程，不需先假定场仍处处均匀。',r'''它们来自圆柱波动方程，不需先假定场仍处处均匀。若令$J_0(x)=\sum_{n=0}^\infty a_nx^{2n}$，代回$J_0''+J_0'/x+J_0=0$即得$a_{n+1}=-a_n/[4(n+1)^2]$，取$a_0=1$便逐项得到上述级数。再定义$J_1=-J_0'$、$J_2=2J_1/x-J_0$，就有$(xJ_1)'=xJ_0$；因此电荷积分和下面的平方积分也能由求导核对，而不必另记特殊函数积分表。''')
change('ch19-solutions.tex','比较场能积分与题给能量定义，得',r'''第一式的原函数是$x^2(J_0^2+J_1^2)/2$，第二式是$x^2(J_1^2-J_0J_2)/2$，对$x$求导分别得到$xJ_0^2$与$xJ_1^2$，下限均为零。换回$x=kr$时补$1/k^2$，即得上式。比较场能积分与题给能量定义，得''')
change('ch19-examples.tex','并求两极轴夹角$\theta_0$内两个圆锥所占功率份额。',r'并求两极轴夹角$\theta_0$内两个圆锥所占功率份额，$0\le\theta_0\le\pi/2$。')
# Check escape errors immediately, including accidental backspace/formfeed/carriage return.
for p in C.glob('ch1*.tex'):
 bad=[x for x in p.read_bytes() if x<32 and x not in (9,10)]
 assert not bad,(p,bad)
print('修订与数学衔接已写入')
