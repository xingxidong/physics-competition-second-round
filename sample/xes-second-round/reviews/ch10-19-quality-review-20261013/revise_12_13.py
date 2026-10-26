from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def rep(file,old,new):
 p=ROOT/'chapters'/file;s=p.read_text();assert old in s,(file,old[:70]);p.write_text(s.replace(old,new,1))
for f in ['ch12-vapor.tex','ch12-practice.tex','ch12-solutions.tex']:
 p=ROOT/'chapters'/f;s=p.read_text().replace('A p(T_d-T_w)',r'A p(T_{\rm dry}-T_w)')
 if f=='ch12-vapor.tex':s=s.replace('这里的 $T_d$ 指干球读数，$T_w$ 为湿球读数，和上一段的露点符号不能在同一道题中混用。',r'这里 $T_{\rm dry}$ 是干球读数，$T_w$ 是湿球读数，露点仍记为 $T_d$。')
 if f=='ch12-practice.tex':s=s.replace(r'干球读数 $298\,\mathrm K$，湿球读数 $293\,\mathrm K$',r'干球读数 $T_{\rm dry}=298\,\mathrm K$，湿球读数 $T_w=293\,\mathrm K$')
 p.write_text(s)
rep('ch12-examples.tex','因此第三条方程为 $J(x_g)-J(x_l)-\pi_*(x_g-x_l)=0$。',r'''因此第三条方程为 $J(x_g)-J(x_l)-\pi_*(x_g-x_l)=0$。若直接求三个未知量，数值算法可能停在 $x_l=x_g$ 的平凡解；求共存必须保留两个不同的稳定外根。一种可复现的办法是先试压强 $P$：解 $3Px^3-(P+8\tau)x^2+9x-3=0$，取最小、最大实根为 $x_l(P),x_g(P)$，再计算
\[
 A(P)=J(x_g)-J(x_l)-P(x_g-x_l).
\]
在存在三个实根的区间内，由端点满足 $\pi(x_l)=\pi(x_g)=P$，求导时移动端点的贡献抵消，得到 $A'(P)=-(x_g-x_l)<0$。因此可在面积异号的两个试压强之间二分，也可用 $P_{n+1}=P_n+A(P_n)/(x_g-x_l)$ 迭代，并在每一步重新求两外根。''')
rep('ch13-practice.tex','若其中某状态从未出现，它能达到这个上限吗？','若其中某状态的概率严格为零，它能达到这个上限吗？有限次观测中未见该状态，能否据此断定其概率为零？')
rep('ch13-solutions.tex','把零概率项按极限 $0\ln0=0$ 处理，也不会改变这一结论。','把零概率项按极限 $0\ln0=0$ 处理，也不会改变这一结论。但有限次观测中未出现，只是一个样本结果，不能推出真实概率为零；例如概率为 $p>0$ 的状态，在 $n$ 次独立观测中仍以 $(1-p)^n$ 的概率一次也不出现。')
rep('ch13-examples.tex',r'$p=100\,\mathrm{kPa}$',r'$p=0.100\,\mathrm{Pa}$')
rep('ch13-examples.tex',r'2.87478\times10^{27}',r'2.87478\times10^{21}')
rep('ch13-examples.tex',r'2.87478\times10^{19}',r'2.87478\times10^{13}')
rep('ch13-examples.tex','从固定速率球壳来的通量正比于',r'''检验题目的稀薄条件：把分子近似为碰撞直径 $d=0.37\,\mathrm{nm}$ 的硬球，有 $\ell=1/(\sqrt2\pi d^2n)\simeq0.068\,\mathrm m$；圆孔等效直径 $D=2\sqrt{A/\pi}\simeq0.113\,\mathrm{mm}$，故 $D/\ell\simeq1.66\times10^{-3}\ll1$。若把压强改到常压而孔径不变，就不能继续按逸流处理。

从固定速率球壳来的通量正比于''')
rep('ch13-practice.tex','压强分别为120和80.0 kPa','压强分别为120和80.0 mPa')
rep('ch13-solutions.tex',r'压差 $4.00\times10^4\,\mathrm{Pa}$',r'压差 $4.00\times10^{-2}\,\mathrm{Pa}$')
rep('ch13-solutions.tex',r'1.06930\times10^{-6}\,\mathrm{kg/s}',r'1.06930\times10^{-12}\,\mathrm{kg/s}')
rep('ch13-solutions.tex','方向从120 kPa一侧到80 kPa一侧','方向从120 mPa一侧到80 mPa一侧')
print('修订第12、13章完成')
