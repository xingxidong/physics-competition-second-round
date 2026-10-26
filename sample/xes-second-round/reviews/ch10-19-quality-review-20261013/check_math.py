"""Independent recalculations. Prior scripts are executed in memory; historical evidence is never overwritten."""
from pathlib import Path
import contextlib,io,json,math,sys
from unittest.mock import patch
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
from scipy.special import jv,expit
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];sys.path.insert(0,str(BOOK/'tools'))
from quality import sha256
legacy={};new=[]
for n in range(10,20):
 if n<15:
  date={10:'20261008',11:'20261008',12:'20261010',13:'20261011',14:'20261011'}[n]
  path=BOOK/f'reviews/ch{n}-expanded-{date}/check_physics.py'
 else:path=BOOK/f'reviews/ch15-19-expanded-20261013/check_ch{n}_physics.py'
 code=path.read_text();adapt=[]
 if n==13:
  assert 'p0=1e5;' in code and '2e-8*40000*' in code
  code=code.replace('p0=1e5;','p0=.1;').replace('2e-8*40000*','2e-8*.04*');adapt=['例13.5压力改0.1Pa','练13.13压差改0.04Pa']
 dest=HERE/f'ch{n}/legacy';dest.mkdir(parents=True,exist_ok=True);write=Path.write_text
 def redirect(p,text,*args,**kwargs):
  assert p.parent==path.parent and p.suffix=='.json',p
  return write(dest/p.name,text,*args,**kwargs)
 with patch.object(Path,'write_text',redirect),contextlib.redirect_stdout(io.StringIO()):exec(compile(code,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
 result=json.loads(next(dest.glob('*checks.json')).read_text());legacy[str(n)]=dict(count=result['count'],script=str(path.relative_to(BOOK)),script_sha256=sha256(path),adaptations=adapt)
 print('REGRESSION',n,result['count'],flush=True)
def close(n,name,got,want,rtol=1e-9,atol=1e-12):
 assert np.allclose(got,want,rtol=rtol,atol=atol),(n,name,got,want)
 new.append(dict(chapter=n,name=name,method='独立数值积分/差分/线性求解',passed=True))
def exact(n,name,got,want=0):
 assert s.simplify(got-want)==0,(n,name,s.simplify(got-want))
 new.append(dict(chapter=n,name=name,method='独立符号推导',passed=True))
def yes(n,name,ok):
 assert bool(ok),(n,name);new.append(dict(chapter=n,name=name,method='条件与极限检查',passed=True))
# 10: explicit total versus molar entropy, differentiated from the state function.
x,nu,Cv,R=s.symbols('x nu Cv R',positive=True)
T=2*x-x*x;V=x;S=nu*(Cv*s.log(T)+R*s.log(V))
exact(10,'任意物质量熵的一阶导数',s.diff(S,x),nu*(Cv*s.diff(T,x)/T+R/x))
exact(10,'熵导数随物质量线性缩放',s.diff(S,x,2).subs(nu,3),3*s.diff(S,x,2).subs(nu,1))
R0=8.314462618;cv=1.5*R0;a=.36;b=4.3e-5;v1=.01;v2=.02;t1=300;t2=t1+a/cv*(1/v2-1/v1)
close(10,'范德瓦耳斯自由膨胀温度',t2,298.5567316,rtol=1e-8)
dS=cv*math.log(t2/t1)+R0*math.log((v2-b)/(v1-b))
close(10,'范德瓦耳斯熵的分段可逆积分',quad(lambda t:cv/t,t1,t2)[0]+quad(lambda v:R0/(v-b),v1,v2)[0],dS)
yes(10,'自由膨胀熵增',dS>0)
# 11: unconstrained translation and constrained parallel rods.
t,q0,u0,m,k=s.symbols('t q0 u0 m k',real=True)
exact(11,'零频模式包含匀速平移',s.diff(q0+u0*t,t,2),0)
K=np.array([[2,-1,0,-1],[-1,2,-1,0],[0,-1,2,-1],[-1,0,-1,2]])
close(11,'四原子周期链零模与其余本征值',np.linalg.eigvalsh(K),[0,2,2,4])
for EA,EB,aa,ab in [(2,5,.01,.03),(7,1,.05,.02)]:
 strain=(EA*aa+EB*ab)/(EA+EB);FA=EA*(strain-aa);FB=EB*(strain-ab)
 close(11,'平行导向杆轴向合力',FA+FB,0);yes(11,'杆力一般需要导向约束力矩',abs(FA)>1e-5)
# 12: independent roots and equal-area numerical integration, nontrivial stable roots.
tau=.85
pressure=lambda v:8*tau/(3*v-1)-3/v**2
roots=lambda p:sorted(r.real for r in np.roots([3*p,-p-8*tau,9,-3]) if abs(r.imag)<1e-7 and r.real>1/3)
def area(p):
 rr=roots(p);assert len(rr)==3
 return quad(lambda v:pressure(v)-p,rr[0],rr[-1])[0]
pstar=brentq(area,.4,.6);rr=roots(pstar)
close(12,'等面积求共存压力',pstar,.50449165,rtol=1e-8)
close(12,'液气共存非平凡根',rr[::2],[.55336046,3.12763929],rtol=1e-8)
close(12,'面积函数单调导数',(area(pstar+1e-5)-area(pstar-1e-5))/2e-5,-(rr[-1]-rr[0]),rtol=1e-8)
yes(12,'等面积两端稳定中根不稳定',all((-24*tau/(3*v-1)**2+6/v**3)<0 for v in rr[::2]) and (-24*tau/(3*rr[1]-1)**2+6/rr[1]**3)>0)
# 13: physically valid effusion, strict relative tolerances for tiny flow.
kB=1.380649e-23;NA=6.02214076e23;T0=300;M=.028;mass=M/NA;pressure0=.1;A0=1e-8;diam=.37e-9
n0=pressure0/(kB*T0);mean=math.sqrt(8*R0*T0/(math.pi*M));flux=n0*mean/4
close(13,'低压逸流粒子通量',flux,2.87478e21,rtol=2e-6,atol=0)
close(13,'低压逸流单位时间数目',flux*A0,2.87478e13,rtol=2e-6,atol=0)
ell=1/(math.sqrt(2)*math.pi*diam**2*n0);D=2*math.sqrt(A0/math.pi)
yes(13,'孔径远小于平均自由程',D/ell<.002)
yes(13,'原常压孔径不满足逸流',D/(ell*1e-6)>1000)
mdot=2e-8*.04*math.sqrt(M/(2*math.pi*R0*T0))
close(13,'净质量流率严格相对误差核验',mdot,1.06930e-12,rtol=5e-6,atol=0)
close(13,'双向分子通量乘质量与净流率一致',2e-8*(.12-.08)/(kB*T0)*mean/4*mass,mdot,rtol=3e-10,atol=0)
yes(13,'有限样本未见不推出零概率',(1-.001)**100>.9)
# 14: constrained xz rotation, Hessian of dipole energy about alignment.
theta,EA,p=s.symbols('theta EA p',positive=True)
exact(14,'受约束偶极沿场小振动刚度',s.diff(-p*EA*s.cos(theta),theta,2).subs(theta,0),p*EA)
z,Q,rad,ke=s.symbols('z Q rad ke',positive=True)
phi=2*ke*Q/rad**2*(s.sqrt(z*z+rad*rad)-z)
exact(14,'圆盘远场第一个被省略项携带电势量纲',s.limit(z**5*(phi-ke*Q/z+ke*Q*rad**2/(4*z**3)),z,s.oo),ke*Q*rad**4/8)
# 15: convert branch capacitors to Maxwell coefficients; derive Cartesian force, independent of theta sign choices.
branches=np.array([[0,2,3],[2,0,4],[3,4,0]],float);ground=np.array([1,0,2]);CM=np.diag(branches.sum(axis=1)+ground)-branches;vv=np.array([.4,-.7,1.1]);qq=CM@vv
close(15,'正支路与麦克斯韦系数电荷相等',qq,ground*vv+np.sum(branches*(vv[:,None]-vv[None,:]),axis=1))
close(15,'支路储能与矩阵储能相等',.5*vv@CM@vv,.5*np.sum(ground*vv**2)+.5*sum(branches[i,j]*(vv[i]-vv[j])**2 for i in range(3) for j in range(i)))
yes(15,'有接地支路电容矩阵正定',np.linalg.eigvalsh(CM).min()>0)
def AB(d,a):return a*((d*d+a*a)/(d*d-a*a)**3-1/d**4),a**3/(d*d-a*a)**3
for a0,d,th in [(.5,1.2,.4),(1,2,.9),(.7,3,1.2)]:
 pp=np.array([math.sin(th),0,math.cos(th)]);rr=np.array([0.,0.,d]);h=1e-5
 def energy(r):
  dist=np.linalg.norm(r);normal=r/dist;AA,BB=AB(dist,a0);pn=pp@normal
  return -.5*(AA*pn*pn+BB*(pp@pp-pn*pn))
 F=np.array([-(energy(rr+np.eye(3)[i]*h)-energy(rr-np.eye(3)[i]*h))/(2*h) for i in range(3)])
 AA,BB=AB(d,a0);Etensor=np.array([BB*pp[0],0,AA*pp[2]]);tor=np.cross(pp,Etensor)
 close(15,f'固定偶极的笛卡尔切向力 d={d}',F[0],(AA-BB)*math.sin(th)*math.cos(th)/d,rtol=2e-8)
 close(15,f'自身力矩由p叉E求得 d={d}',tor[1],-(AA-BB)*math.sin(th)*math.cos(th))
 close(15,f'轨道与自身力矩抵消 d={d}',np.cross(rr,F)+tor,[0,0,0],rtol=1e-8,atol=1e-9)
# 16: Hall boundary conditions and low-temperature integral coefficient.
gam,oc,scale,Ex=s.symbols('gam oc scale Ex',nonzero=True)
mat=scale/(gam**2+oc**2)*s.Matrix([[gam,-oc],[oc,gam]])
exact(16,'横向开路构造Ey消去Jy',(mat*s.Matrix([Ex,-oc/gam*Ex]))[1])
exact(16,'横向短接保留横向电流',(mat*s.Matrix([Ex,0]))[1],scale*oc*Ex/(gam**2+oc**2))
close(16,'费米积分系数数值积分',quad(lambda x:x*expit(-x),0,np.inf)[0],math.pi**2/12)
for temp in [.01,.02]:
 # Exact fixed-density free-electron integrals (EF=1); compare the leading T^2 correction.
 mu=brentq(lambda u:quad(lambda E:math.sqrt(E)*expit((u-E)/temp),0,3,epsabs=1e-11)[0]-2/3,.9,1.1)
 U=quad(lambda E:E**1.5*expit((mu-E)/temp),0,3,epsabs=1e-11)[0]
 close(16,f'固定N的低温化学势 T={temp}',(1-mu)/temp**2,math.pi**2/12,rtol=.002)
 close(16,f'固定N的低温内能 T={temp}',(U-.4)/temp**2,math.pi**2/6,rtol=.001)
# The same Thevenin source with an extra internal source shunt has equal load response, unequal global efficiency.
close(16,'单串联内阻最大功率效率',(.5**2)/(.5),.5)
yes(16,'并联源内耗不改变端口却降低总效率',(.5**2)/(.5+1)<.5)
# 17: derive Hamiltonian radial Hessian, rather than substituting into the stated result.
r,pr=s.symbols('r pr',positive=True);p0=s.Rational(5,3);ell=p0*s.Rational(3,5);Pz=p0*s.Rational(4,5)
H=s.sqrt(pr**2+ell**2/r**2+(Pz+s.log(r))**2)-s.log(r)/5
exact(17,'螺旋轨道哈密顿量一阶平衡',s.diff(H,r).subs({r:1,pr:0}))
exact(17,'螺旋径向小振动二阶系数',s.diff(H,r,2).subs({r:1,pr:0})*s.diff(H,pr,2).subs({r:1,pr:0}),s.Rational(666,625))
exact(17,'小振动与螺旋周期比',3/(5*s.sqrt(s.Rational(666,625))),5/s.sqrt(74))
# 18: curl determines radial differences, never the uniform axial field; critical/underdamped ODE solutions.
r,B0,Bdot,Eb,a,b,q=s.symbols('r B0 Bdot Eb a b q',positive=True)
Ez=Eb+Bdot*s.log(r/b)
exact(18,'轴向场径向导数符合感应定律',s.diff(Ez,r),Bdot/r)
exact(18,'理想内壁条件抵消内腔轴向场',Ez.subs({r:a,Eb:Bdot*s.log(b/a)}),0)
for gamma,w0 in [(1,1),(.4,1.3)]:
 T=s.symbols('T',real=True);v_inf=2.;acc0=.7
 if gamma==w0:v=v_inf+(-v_inf+(acc0-gamma*v_inf)*T)*s.exp(-gamma*T)
 else:
  om=math.sqrt(w0*w0-gamma*gamma);v=v_inf+s.exp(-gamma*T)*(-v_inf*s.cos(om*T)+(acc0-gamma*v_inf)/om*s.sin(om*T))
 fun=s.lambdify(T,s.diff(v,T,2)+2*gamma*s.diff(v,T)+w0*w0*v-w0*w0*v_inf,'numpy')
 close(18,f'导杆暂态微分方程 gamma={gamma}',fun(np.array([0.,.3,1.,3.])),0,atol=1e-13)
 close(18,f'导杆速度初值 gamma={gamma}',float(v.subs(T,0)),0)
 close(18,f'导杆加速度初值 gamma={gamma}',float(s.diff(v,T).subs(T,0)),acc0)
# 19: reconstruct Bessel series, independently integrate both field energies.
y=s.symbols('y',positive=True);J0=sum((-1)**n*(y/2)**(2*n)/s.factorial(n)**2 for n in range(6));J1=-s.diff(J0,y);J2=2*J1/y-J0
exact(19,'贝塞尔场方程级数残差前八阶',s.series(s.diff(J0,y,2)+s.diff(J0,y)/y+J0,y,0,8).removeO())
ce=4*J1**2/(y*y*(J0**2+J1**2));le=2*(1-J0*J2/J1**2)
exact(19,'能量定义电容首修正',s.series(ce,y,0,6).removeO(),1-y**4/192)
exact(19,'能量定义电感首修正',s.series(le,y,0,4).removeO(),1+y*y/12)
for xx in [.1,.7,1.5]:
 close(19,f'J0平方积分x={xx}',quad(lambda r:r*jv(0,r)**2,0,xx)[0],xx**2/2*(jv(0,xx)**2+jv(1,xx)**2))
 close(19,f'J1平方积分x={xx}',quad(lambda r:r*jv(1,r)**2,0,xx)[0],xx**2/2*(jv(1,xx)**2-jv(0,xx)*jv(2,xx)))
for ang in [.1,.5,math.pi/2]:close(19,f'不重叠双极锥积分theta={ang}',1.5*quad(lambda th:math.sin(th)**3,0,ang)[0],1-1.5*math.cos(ang)+.5*math.cos(ang)**3)
result=dict(status='passed',regression=legacy,regression_count=sum(v['count'] for v in legacy.values()),new_count=len(new),new_by_chapter={str(n):sum(c['chapter']==n for c in new) for n in range(10,20)},checks=new,source_sha256={p.name:sha256(p) for n in range(10,20) for p in (BOOK/'chapters').glob(f'ch{n}*.tex')},limits='复算覆盖既有主要推导和本轮变化，不是穷尽性零错误证明。文字与视觉验收分别记录。')
(HERE/'math_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('ALL MATH PASSED',result['regression_count'],len(new),flush=True)
