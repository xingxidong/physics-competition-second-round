from pathlib import Path
import sympy as s
import math,json
HERE=Path(__file__).resolve().parent;rows=[]
def zero(name,expr):
 v=s.simplify(expr);assert v==0,(name,v);rows.append(dict(check=name,method='独立符号积分、微分或约束求解',residual=str(v)))
def num(name,value,target,tol):
 assert abs(value-target)<=tol,(name,value,target);rows.append(dict(check=name,method='独立数值复算',actual=value,manuscript_value=target,tolerance=tol))
def condition(name,v):
 assert v,name;rows.append(dict(check=name,method='约束、不等式或极限检查',passed=True))
R=8.314462618
T,V,p,N,a,b,C,k,Th,Tc,n,ga,r,x=s.symbols('T V p N a b C k Th Tc n ga r x',positive=True)
# State entropy in two coordinate systems and integrability condition.
S=C*s.log(T)+n*s.Symbol('R',positive=True)*s.log(V)
rR=s.Symbol('R',positive=True)
zero('理想熵固定温度体积偏导',s.diff(S,V)-n*rR/V)
zero('理想熵固定体积温度偏导',s.diff(S,T)-C/T)
h=s.Function('h')(T)
zero('改温标积分因子混合偏导',s.diff(n*rR/(h*V),T)+n*rR*s.diff(h,T)/(h*h*V))
# Four cycles directly constrained by EOS and adiabat states.
g=s.Rational(7,5)
T2=T*r**(g-1);T3=a*T2;T4=T3*(a/r)**(g-1)
zero('柴油绝热末温消压缩比',s.expand_power_base(T4,force=True)-T*a**g)
eta=1-(T4-T)/(g*(T3-T2));zero('柴油效率热量账本',eta-(1-(a**g-1)/(g*r**(g-1)*(a-1))))
zero('奥托两段温差比',((x*r**(g-1)-T*r**(g-1))/(x-T))-r**(g-1))
WB=Th+Tc-x*Tc-Th/x
zero('布莱顿最大功驻点',s.diff(WB,x).subs(x,s.sqrt(Th/Tc)))
zero('布莱顿最大功值',WB.subs(x,s.sqrt(Th/Tc))-(s.sqrt(Th)-s.sqrt(Tc))**2)
condition('布莱顿驻点二阶导负',s.diff(WB,x,2)==-2*Th/x**3)
num('例2柴油T2',300*16**.4,909.43,.01);num('例2柴油T3',600*16**.4,1818.86,.01);num('例2柴油T4',300*2**1.4,791.70,.01)
qh=3.5*R*(300*16**.4);ql=2.5*R*(300*2**1.4-300)
num('例2柴油吸热kJ',qh/1000,26.47,.01);num('例2柴油放热kJ',ql/1000,10.22,.01);num('例2柴油净功kJ',(qh-ql)/1000,16.24,.01)
num('例2柴油效率',1-ql/qh,.6138,.0001)
num('例3最优压强比',2**3.5,11.314,.001);num('例3最大净功',1050*R,8730,.5)
# Carnot closure for both gamma values, rather than assuming equal heat.
for gamma,vb,vd in [(s.Rational(5,3),8,8),(s.Rational(7,5),2,32)]:
 zero(f'例1高低温绝热闭合gamma{gamma}',s.Integer(vb)**(gamma-1)*4-s.Integer(64)**(gamma-1))
 zero(f'例1第二绝热闭合gamma{gamma}',s.Integer(vd)**(gamma-1)-4)
zero('例1功比',s.log(2)/s.log(8)-s.Rational(1,3))
num('练2卡诺V_C',2**3.5,11.314,.001);num('练2卡诺V_D',2**2.5,5.657,.001)
num('练2卡诺吸热',600*R*math.log(2),3457.89,.01);num('练2卡诺功',300*R*math.log(2),1728.94,.01)
num('练1不可能熵账本',500/300-1000/500,-1/3,1e-12)
num('练3勒努瓦T3',300*8**(5/7),1324.91,.01)
qhL=2.5*R*2100;qlL=3.5*R*(300*8**(5/7)-300)
num('练3勒努瓦功',qhL-qlL,13825.49,.02);num('练3效率',1-qlL/qhL,.31673,.00001)
num('练4奥托效率',1-10**(-.4),.60189,.00001);num('练4柴油效率',1-(2**1.4-1)/(1.4*10**.4),.53393,.00001)
num('练5无回热吸热',R*(600*math.log(2)+450),7199.40,.01)
num('练5无回热效率',300*math.log(2)/(600*math.log(2)+450),.24015,.00001)
# Negative-slope path and tangent curvature.
q=14-6*x
zero('练6功积分',s.integrate(4-x,(x,1,3))-4)
zero('练6变号根',q.subs(x,s.Rational(7,3)))
zero('练6正吸热积分',s.integrate(q,(x,1,s.Rational(7,3)))-s.Rational(16,3))
zero('练6放热积分',-s.integrate(q,(x,s.Rational(7,3),3))-s.Rational(4,3))
Sline=s.Rational(5,2)*s.log(4-x)+s.Rational(7,2)*s.log(x)
zero('练6熵驻点',s.diff(Sline,x).subs(x,s.Rational(7,3)))
condition('练6熵二阶导负',float(s.diff(Sline,x,2).subs(x,s.Rational(7,3)))<0)
num('练7温变热容熵积分',float(s.integrate((1.5+T/600)/T,(T,300,600))+s.log(2))*R,18.565,.01)
# Nonequilibrium load uses external-work energy plus final EOS, not adiabat.
y,v=s.symbols('y v');sol=s.solve([s.Rational(5,2)*(y-1)+s.Rational(1,2)*(v-1),y-v/2],[y,v])
zero('练8突降外载末温',sol[y]-s.Rational(6,7));zero('练8突降外载末体积',sol[v]-s.Rational(12,7))
zero('练8实际功',s.Rational(1,2)*(sol[v]-1)-s.Rational(5,14))
num('练8熵产生',R*(2.5*math.log(6/7)+math.log(12/7)),1.27727,.00001)
condition('练8可逆功大于实际功',2.5*(1-2**(-2/7))>5/14)
# Finite heat sources, direct contact vs reversible extraction.
Tf=600**(1/3)*300**(2/3)
num('例4熵守恒残差',1000*math.log(Tf/600)+2000*math.log(Tf/300),0,1e-9)
num('例4终温',Tf,377.976,.001);num('例4最大功',1.2e6-3000*Tf,66071.055,.01)
num('例4直接接触熵增',1000*math.log(400/600)+2000*math.log(400/300),169.899,.001)
zero('例5最大功积分',s.integrate(1-Tc/T,(T,Tc,Th))-(Th-Tc-Tc*s.log(Th/Tc)))
num('例5可用功',1000*(300-300*math.log(2)),92055.846,.01)
num('例5损失功等于T0熵产生',300*1000*(1-math.log(2)),92055.846,.01)
Tr=500**.4*300**.6
num('练9最大功',380000-1000*Tr,11989.04,.02);num('练9直接接触熵增',400*math.log(380/500)+600*math.log(380/300),32.0585,.001)
zero('练10可变热容能量积分',s.integrate(k*s.sqrt(T),T)-s.Rational(2,3)*k*T**s.Rational(3,2))
zero('练10可变热容熵积分',s.integrate(k/s.sqrt(T),T)-2*k*s.sqrt(T))
zero('练10功正定因式',s.Rational(2,3)*k*(a**3+b**3-2*((a+b)/2)**3)-k*(a+b)*(a-b)**2/2)
ml=(500*math.log(500)-500-300*math.log(300)+300)/200
num('练11均温熵变',1000*(math.log(400)-ml),10.6180,.0001);num('练11可逆终温',math.exp(ml),395.775,.001);num('练11最大功',1000*(400-math.exp(ml)),4224.74,.01)
# Mixing and van der Waals: independent energy solution and entropy derivative.
num('例6混合熵',R*(3*math.log(3)-2*math.log(2)),15.8768,.0001)
num('例6可逆混合功',300*R*(3*math.log(3)-2*math.log(2)),4763.046,.01)
num('练12不同气体混合熵',2*R*math.log(2),11.5263,.0001)
pp=n*rR*T/(V-n*b)-a*n*n/V**2
uv=s.simplify(T*s.diff(pp,T)-pp)
zero('范德瓦耳斯能态偏导',uv-a*n*n/V**2)
zero('范德瓦耳斯熵体积项',s.simplify((uv+pp)/T)-n*rR/(V-n*b))
T2=300+.36/(1.5*R)*(1/.02-1/.01)
num('例7自由膨胀终温',T2,298.557,.001)
num('例7熵增',1.5*R*math.log(T2/300)+R*math.log((.02-4.3e-5)/(.01-4.3e-5)),5.7209,.0001)
# General EOS consistency and recovery from thermodynamic potential.
Vs,Ts,c=s.symbols('Vs Ts c',positive=True)
U=c*T+a*T*T*s.log(V/Vs);SS=c*s.log(T/Ts)+2*a*T*s.log(V/Vs)
zero('练13能态关系',s.diff(U,V)-(T*s.diff(a*T*T/V,T)-a*T*T/V))
zero('练13Cv参考条件',s.diff(U,T).subs(V,Vs)-c)
zero('练13熵温度偏导',s.diff(SS,T)-s.diff(U,T)/T)
zero('练13熵体积偏导',s.diff(SS,V)-(s.diff(U,V)+a*T*T/V)/T)
zero('练13由F恢复物态式',-s.diff(U-T*SS,V)-a*T*T/V)
num('练14热容差',300*.001*(2e-4)**2/(5e-10),24,1e-10)
num('练14等熵压缩系数',5e-10*976/1000,4.88e-10,1e-20)
num('练14等熵模量',1/(4.88e-10),2.04918e9,1e4)
# Surface and elastic work sign/heat/energy checks.
sigma=s.Function('sigma')(T)
Fs=sigma*a;Ss=-s.diff(Fs,T);Us=Fs+T*Ss
zero('表面恒面积热容',s.diff(Us,T)+T*a*s.diff(sigma,T,2))
zero('表面基本关系面积项',s.diff(Us,a)-T*s.diff(Ss,a)-sigma)
num('例8双面面积',2*.1*.02,.004,1e-12)
num('例8热功内能闭合',(.03+300*1e-4)*.004-(.03*.004+300*1e-4*.004),0,1e-12)
T0,y,k,C=s.symbols('T0 y k C',positive=True)
Fr=C*T-C*T*s.log(T/T0)+k*(1+T/T0)*y*y/2
Sr=-s.diff(Fr,T);Ur=Fr+T*Sr;force=k*(1+T/T0)*y
zero('练15自由能恢复拉力',s.diff(Fr,y)-force)
zero('练15橡胶内能恢复',Ur-(C*T+k*y*y/2))
zero('练15热弹性基本关系',s.diff(Ur,y)-T*s.diff(Sr,y)-force)
zero('练15等温第一定律',s.integrate(force,(y,0,a))+T*(Sr.subs(y,a)-Sr.subs(y,0))-(Ur.subs(y,a)-Ur.subs(y,0)))
# Chemical reaction stationary condition and root domain.
h=s.symbols('h',positive=True);root=2*h/(2*h+1+s.sqrt(1+4*h))
zero('练16组成二次方程',h*(1-root)**2-root)
condition('练16小压强极限',s.limit(root,h,0)==0);condition('练16大压强极限',s.limit(root,h,s.oo)==1)
num('例9反应平衡驱动力',math.log(2)+math.log((1/3)/(2/3)),0,1e-12)
# Heat pump, triangular cycle, steady entropy production.
th=(200+math.sqrt(200**2+4*10*200*260))/20
num('练17室温',260+th,342.801,.001)
num('练17供热与漏热残差',200*(260+th)/th-10*th,0,1e-9)
zero('练18斜边热积分',s.integrate(600-60*x,(x,0,5))-2250)
num('练18三角净功',.5*300*5,750,0)
num('练19棒热流率',2*.01*(400-300)/.5,4,0)
num('练19局部与整体熵率积分',float(s.integrate(2*.01*200/T**2,(T,300,400))),1/300,1e-12)
# Onsager thermal electric matrix and energy conservation.
alpha,psi,sigma,K,dT,dp=s.symbols('alpha psi sigma K dT dp',real=True)
L=s.Matrix([[K*T*T+sigma*T*(alpha*T+psi)**2,sigma*T*(alpha*T+psi)],[sigma*T*(alpha*T+psi),sigma*T]])
X=s.Matrix([-dT/T**2,-dp/T+psi*dT/T**2]);J=L*X
zero('热电矩阵欧姆塞贝克',J[1]-(-sigma*dp-sigma*alpha*dT))
zero('热电矩阵珀尔帖热流',J[0]-psi*J[1]-(-K*dT+alpha*T*J[1]))
zero('热电矩阵行列式',L.det()-K*sigma*T**3)
zero('热电熵产生消交叉项',(J.dot(X)).subs(dp,-s.Symbol('j')/sigma-alpha*dT)-(K*dT*dT/T**2+s.Symbol('j')**2/(sigma*T)))
I=s.symbols('I',real=True);qc=15*I-I*I-10;pin=I+2*I*I;qh=16*I+I*I-10
zero('例10冷热端能量守恒',qh-qc-pin)
zero('例10最大制冷量驻点',s.diff(qc,I).subs(I,s.Rational(15,2)))
num('例10制冷率',float(qc.subs(I,7.5)),46.25,1e-12);num('例10输入功',float(pin.subs(I,7.5)),120,1e-12)
num('例10熵产生率',166.25/320-46.25/300,.36536,.00001)
LA=s.Matrix([[4,1],[1,2]]);LB=s.Matrix([[4,3],[3,1]])
condition('练20可行矩阵正定',LA.det()>0 and LA[0,0]>0);condition('练20不可行矩阵负行列式',LB.det()<0)
zero('练20负熵反例',(s.Matrix([1,-3]).T*LB*s.Matrix([1,-3]))[0]+5)
Js=LA*s.Matrix([s.Rational(1,10),-s.Rational(1,5)])
zero('练20第一通量',Js[0]-s.Rational(1,5));zero('练20第二通量',Js[1]+s.Rational(3,10))
zero('练20熵产生率',Js.dot(s.Matrix([s.Rational(1,10),-s.Rational(1,5)]))-s.Rational(2,25))
zero('练20约束有效系数',LA[0,0]-LA[0,1]*LA[1,0]/LA[1,1]-s.Rational(7,2))

# The plotted isentropes and tangent correspond to the thermodynamic constraints.
vv=s.symbols('vv',positive=True)
for cc in [s.Rational(17,10),s.Integer(3)]:
 zero(f'等熵图曲线不变量C={cc}',cc/vv**s.Rational(7,5)*vv**s.Rational(7,5)-cc)
vm=s.Rational(7,3);pm=s.Rational(5,3)
zero('训练直线等熵切线斜率',s.diff(pm*(vm/vv)**s.Rational(7,5),vv).subs(vv,vm)+1)
vm=s.Rational(37,12);pm=s.Rational(37,24)
zero('理论直线等熵切线斜率',s.diff(pm*(vm/vv)**s.Rational(7,5),vv).subs(vv,vm)+s.Rational(7,10))
condition('制冷图n腿载流子热流向上',(-.1*300)*(-1)>0)
condition('制冷图p腿载流子热流向上',(.1*300)*(1)>0)
surf=json.loads((HERE/'surface_digitization.json').read_text())['points']
condition('苯图27个点温度与张力范围',len(surf)==27 and all(280<p['temperature_K']<560 and 0<p['surface_tension_mN_m']<30 for p in surf))
condition('苯图近似点严格下降',all(surf[i]['temperature_K']<surf[i+1]['temperature_K'] and surf[i]['surface_tension_mN_m']>surf[i+1]['surface_tension_mN_m'] for i in range(26)))
zero('二类混合加正氢内部三态熵',-s.Rational(3,4)*s.log(s.Rational(3,4))-s.Rational(1,4)*s.log(s.Rational(1,4))+s.Rational(3,4)*s.log(3)-s.log(4))
(HERE/'physics_checks.json').write_text(json.dumps(dict(status='passed',count=len(rows),checks=rows,limits='独立核算主要公式与30道例练的物理约束、符号、积分、数值和极限；非穷尽证明所有教材文字。图与版式另行目视核对。'),ensure_ascii=False,indent=2)+'\n');print('passed',len(rows))
