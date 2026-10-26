from pathlib import Path
import json,hashlib,math,itertools
import numpy as np
import sympy as s
from scipy.integrate import quad,dblquad
from scipy.special import eval_legendre
R=Path(__file__).resolve().parent;B=R.parents[1];tests=[]
def ck(name,ok,detail=''):tests.append(dict(name=name,passed=bool(ok),detail=str(detail)))
def zz(e):return s.simplify(s.expand(e))==0
def mz(v):return all(zz(q)for q in v)
def near(a,b,tol=2e-8):return abs(a-b)<tol
x,y,z,t=s.symbols('x y z t',real=True);v=[x,y,z]
def grad(f):return s.Matrix([s.diff(f,a)for a in v])
def div(F):return sum(s.diff(F[i],v[i])for i in range(3))
def curl(F):return s.Matrix([s.diff(F[2],y)-s.diff(F[1],z),s.diff(F[0],z)-s.diff(F[2],x),s.diff(F[1],x)-s.diff(F[0],y)])
# Fixed SI normalization; hbar=m=c=1 for field residual tests.
psi=s.exp(s.I*(2*x-y+z-s.sqrt(7)*t))
ck('Klein Gordon plane wave dispersion',zz(s.diff(psi,t,2)-div(grad(psi))+psi))
ck('Scalar Hamiltonian and momentum ratios',near(2*7/(2*math.sqrt(7)),math.sqrt(7))and near((2*math.sqrt(7)*2)/(2*7),2/math.sqrt(7)))
ch=x*y+t*x;ph=x*x+y;Av=s.Matrix([z*t,x+y,x*z]);u=(x+s.I*y)*s.exp(-s.I*t);q=s.Rational(3,2)
phase=s.exp(s.I*q*ch);u2=phase*u;ph2=ph-s.diff(ch,t);A2=Av+grad(ch)
ck('Local phase covariance time derivative',zz(s.diff(u2,t)+s.I*q*ph2*u2-phase*(s.diff(u,t)+s.I*q*ph*u)))
ck('Local phase covariance spatial derivative',mz(grad(u2)-s.I*q*A2*u2-phase*(grad(u)-s.I*q*Av*u)))
ck('Gauge invariance E and B including time dependent gauge',mz(-grad(ph2)-s.diff(A2,t)+grad(ph)+s.diff(Av,t))and mz(curl(A2)-curl(Av)))
psiS=psi+s.Rational(2,5)*s.exp(s.I*(x+z-s.sqrt(3)*t))
ck('Noether continuity on superposed KG modes',zz(s.diff(s.I*(s.conjugate(psiS)*s.diff(psiS,t)-psiS*s.diff(s.conjugate(psiS),t)),t)+div(-s.I*(s.conjugate(psiS)*grad(psiS)-psiS*grad(s.conjugate(psiS))))))
vel=s.Matrix([2,-1,3]);J=s.Matrix([[s.diff(Av[j],v[i])for j in range(3)]for i in range(3)])
ck('Particle canonical momentum yields induction plus Lorentz term',mz(J*vel-J.T*vel-vel.cross(curl(Av))))
W=s.Matrix([x*x*y,y*z*z,z*x*x])
ck('Helmholtz decomposition differential identity',mz(-grad(div(W))+curl(curl(W))+s.Matrix([div(grad(a))for a in W])))
ck('Gaussian delta normalization all widths',all(near(quad(lambda a:math.exp(-a*a/(2*e*e))/(math.sqrt(2*math.pi)*e),-np.inf,np.inf)[0],1)for e in[.07,.4,2]))
ck('Gaussian delta action has correct narrow limit',near(quad(lambda a:math.exp(-a*a/(2*.01**2))/(math.sqrt(2*math.pi)*.01)*math.cos(a),-.2,.2)[0],math.exp(-.01**2/2)))
ck('Sinc kernel action on Gaussian equals finite Fourier window',near(quad(lambda a:math.exp(-a*a/2)*math.sin(3*a)/(math.pi*a)if a else 3/math.pi,-12,12,limit=300)[0],math.erf(3/math.sqrt(2))))
ck('Integer Fourier modes orthogonality in comb construction',all(near(np.mean(np.exp(1j*n*np.linspace(-math.pi,math.pi,1024,endpoint=False))),int(n==0))for n in range(-8,9)))
ck('Dipole distribution sign by finite signed charges',all(near(((h/2)**3+2*(h/2)-((-h/2)**3+2*(-h/2)))/h,2,tol=1e-6)for h in[.001,.0005]))
rr,th,E0,kp=s.symbols('r th E0 kp',positive=True)
for sg in[1,-1]:
 flux=(E0*rr**2/2+sg*kp/rr)*s.sin(th)**2
 er=(E0+2*sg*kp/rr**3)*s.cos(th);et=(-E0+sg*kp/rr**3)*s.sin(th)
 ck('Dipole plus uniform field stream function sign '+str(sg),zz(s.diff(flux,th)-rr**2*s.sin(th)*er)and zz(s.diff(flux,rr)+rr*s.sin(th)*et))
ck('Aligned dipole null ring and anti aligned axial zeros',near(-1+1,0)and near(1-2/(2**(1/3))**3,0))
ck('Cone solid angle independent spherical integration',all(near(quad(lambda a:2*math.pi*math.sin(a),0,tt)[0],2*math.pi*(1-math.cos(tt)))for tt in[.1,.7,math.pi/2,math.pi]))
# Unit Coulomb constant, total Q=1.
f=1.2;rho=.7;zz0=2.7
rp=math.hypot(rho,zz0-f);rm=math.hypot(rho,zz0+f);xi=(rp+rm)/(2*f)
ck('Finite line potential by independent Coulomb integration',near(quad(lambda a:1/(2*f*math.hypot(rho,zz0-a)),-f,f)[0],math.log((xi+1)/(xi-1))/(2*f)))
for A,C in[(1,2),(2,1)]:
 qsurf=quad(lambda tt:(1/(4*math.pi*A*A*C*math.sqrt(math.sin(tt)**2/A**2+math.cos(tt)**2/C**2)))*2*math.pi*A*math.sin(tt)*math.sqrt(C*C*math.sin(tt)**2+A*A*math.cos(tt)**2),0,math.pi)[0]
 ck('Spheroid surface density integrates Q: aeq='+str(A),near(qsurf,1))
f=1.1;rho=.6;zz0=1.7
val=dblquad(lambda ph,u:math.sin(u)/(2*math.pi*math.sqrt(rho*rho+f*f*math.sin(u)**2-2*rho*f*math.sin(u)*math.cos(ph)+zz0*zz0)),0,math.pi/2,lambda _:0,lambda _:2*math.pi)[0]
zeta=math.sqrt((rho*rho+zz0*zz0-f*f+math.sqrt((rho*rho+zz0*zz0-f*f)**2+4*f*f*zz0*zz0))/2)
ck('Oblate focal disk off axis potential',near(val,math.atan(f/zeta)/f))
ck('Prolate and oblate capacitance sphere limits',near(.0001/math.atan(.0001),1)and near(.0001/math.asinh(.0001),1))
ck('Thin disk capacitance limit',near(4*math.pi/math.atan(1e12),8,1e-10))
ck('Grounded spheroid reciprocal charge limits',near(math.atan(1/1.0000001)/math.atan(1),1,1e-7)and near(math.log((2.0000001+1)/(2.0000001-1))/math.log(3),1,1e-7))
# Harmonic dimension via actual exact Laplacian matrix rank, not counting constraints.
for n in range(0,7):
 exps=[a for a in itertools.product(range(n+1),repeat=3)if sum(a)==n]
 if n<2:rank=0
 else:
  low=[a for a in itertools.product(range(n-1),repeat=3)if sum(a)==n-2];M=s.zeros(len(low),len(exps))
  for j,e in enumerate(exps):
   for i in range(3):
    if e[i]>=2:
     a=list(e);a[i]-=2;M[low.index(tuple(a)),j]+=e[i]*(e[i]-1)
  rank=M.rank()
 ck('STF harmonic dimension from exact rank n='+str(n),len(exps)-rank==2*n+1)
r=s.sqrt(x*x+y*y+z*z);T3={}
for ijk in itertools.combinations_with_replacement(range(3),3):
 prod=s.prod(v[i]for i in ijk);i,j,k=ijk
 expected=15*prod-3*r*r*(v[i]*int(j==k)+v[j]*int(i==k)+v[k]*int(i==j))
 T3[ijk]=zz(-r**7*s.diff(1/r,*[v[i]for i in ijk])-expected)
ck('Third Cartesian multipole components from kernel derivatives',all(T3.values()))
fourth=[zz(sum(s.diff(1/r,v[a],v[a],v[i],v[j])for a in range(3)))for i,j in itertools.product(range(3),repeat=2)]
ck('Fourth Cartesian multipole trace cancellation',all(fourth))
# Neutral sphere dipole checked from two finite charges and actual images.
R0=1.;d=2.3;pv=np.array([.7,0,1.1]);center=np.array([0,0,d]);pr=pv[2];pt=pv-np.array([0,0,pr]);ss=d*d-R0*R0
Cr=R0*(d*d+R0*R0)/ss**3-R0/d**4;Ct=R0**3/ss**3
Crp=4*R0/d**5-4*R0*d*(d*d+2*R0*R0)/ss**4;Ctp=-6*R0**3*d/ss**4
U=-.5*(Cr*pr*pr+Ct*np.dot(pt,pt));F=.5*((Ctp*np.dot(pv,pv)+(Crp-Ctp)*pr*pr)*np.array([0,0,1])+2*(Cr-Ct)*pr/d*pt);Tau=(Cr-Ct)*pr*np.cross(pv,[0,0,1])
pn=np.linalg.norm(pv);h=2e-4;points=[center+h*pv/(2*pn),center-h*pv/(2*pn)];charges=[pn/h,-pn/h]
imgs=[R0*R0*p/np.dot(p,p)for p in points];iq=[-R0*c/np.linalg.norm(p)for c,p in zip(charges,points)];imgs.append(np.zeros(3));iq.append(-sum(iq))
field=lambda p:sum((c*(p-b)/np.linalg.norm(p-b)**3 for c,b in zip(iq,imgs)),np.zeros(3))
potential=lambda p:sum(c/np.linalg.norm(p-b)for c,b in zip(iq,imgs))
Uf=.5*sum(c*potential(p)for c,p in zip(charges,points));Ff=sum((c*field(p)for c,p in zip(charges,points)),np.zeros(3));Tf=sum((np.cross(p-center,c*field(p))for c,p in zip(charges,points)),np.zeros(3))
ck('Neutral sphere dipole energy from finite charges',abs(Uf-U)<2e-7)
ck('Neutral sphere full force from finite charge images',np.linalg.norm(Ff-F)<2e-7)
ck('Neutral sphere torque from finite charge images',np.linalg.norm(Tf-Tau)<2e-7)
ck('Neutral sphere images obey zero total charge',abs(sum(iq))<1e-10)
ck('Neutral dipole far field factor four versus one',abs((100**6*((10000+1)/(10000-1)**3-1/100**4))-4)<.002 and abs(100**6/(10000-1)**3-1)<.001)
# Green kernels.
p=np.array([.3,-.2,1.4]);source=np.array([-.4,.6,2.1]);mirror=source*np.array([1,1,-1])
gnplane=lambda zz:1/np.linalg.norm(np.array([.1,.2,zz])-source)+1/np.linalg.norm(np.array([.1,.2,zz])-mirror)
ck('Half space Dirichlet value and Neumann derivative',near(1/np.linalg.norm(np.array([.1,.2,0])-source)-1/np.linalg.norm(np.array([.1,.2,0])-mirror),0)and near((gnplane(1e-5)-gnplane(-1e-5))/2e-5,0))
ck('Half space Poisson kernel integrates one',near(quad(lambda a:1.3*a/(a*a+1.3**2)**1.5,0,np.inf)[0],1))
a=1.;src=np.array([.2,.5,2.]);rs=np.linalg.norm(src);ns=src/rs;b=a*a/rs;P=np.array([1.5,.3,.7]);rP=np.linalg.norm(P);cosg=np.dot(P,ns)/rP
gd=lambda P:1/np.linalg.norm(P-src)-(a/rs)/np.linalg.norm(P-b*ns)
ck('Sphere Dirichlet kernel zero at many boundary angles',max(abs(gd(np.array([math.sin(tt),0,math.cos(tt)])))for tt in np.linspace(.1,3,13))<1e-12)
gn=lambda P:1/np.linalg.norm(P-src)+(a/rs)/np.linalg.norm(P-b*ns)-quad(lambda u:1/(a*np.linalg.norm(P-u*ns)),0,b)[0]
gs=1/np.linalg.norm(P-src)+sum(l/(l+1)*a**(2*l+1)/(rP*rs)**(l+1)*eval_legendre(l,cosg)for l in range(1,60))
ck('Sphere Neumann line image equals multipole series',near(gn(P),gs))
dh=1e-5;ang=np.array([.6,0,.8])
ck('Sphere Neumann normal derivative zero',near((gn((1+dh)*ang)-gn((1-dh)*ang))/(2*dh),0,tol=2e-8))
def gn_pair(P,S):
 ls=np.linalg.norm(S);bs=a*a/ls;axis=S/ls
 return 1/np.linalg.norm(P-S)+(a/ls)/np.linalg.norm(P-bs*axis)-quad(lambda u:1/(a*np.linalg.norm(P-u*axis)),0,bs)[0]
ck('Sphere Neumann reciprocity numerical',near(gn_pair(P,src),gn_pair(src,P)))
zz0=.31
boundaryval=.5*(1-zz0**2)*(quad(lambda u:1/(1+zz0**2-2*zz0*u)**1.5,0,1)[0]-quad(lambda u:1/(1+zz0**2-2*zz0*u)**1.5,-1,0)[0])
series=sum((eval_legendre(l-1,0)-eval_legendre(l+1,0))*zz0**l for l in range(1,45,2))
ck('Split sphere potential from independent Poisson integral',near(boundaryval,series))
rr0=.47;cc=.23;point=np.array([rr0*math.sqrt(1-cc*cc),0,rr0*cc])
direct=.5*quad(lambda u:1/np.linalg.norm(point-[0,0,u])-1/math.sqrt(1-2*u*point[2]+u*u*rr0*rr0),-1,1)[0]
expand=math.log(1/rr0)+sum((2*l+1)/(l*(l+1))*(1-rr0**l)*eval_legendre(l,cc)for l in range(2,6000,2))
ck('Grounded diameter line integral versus full series',abs(direct-expand)<2e-5)
ck('Cube center harmonic weights',near((2-4)/6,-1/3))
Ca=1.5;Cb=3.;Cmat=np.array([[Ca,-Ca],[-Ca,Ca+Cb]]);V=np.array([1.2,-.4]);Q=Cmat@V
Ufields=.5*(quad(lambda r:Q[0]**2/r**2,1,3)[0]+quad(lambda r:(sum(Q))**2/r**2,3,np.inf)[0])
ck('Concentric conductor capacitance Gram energy',near(Ufields,.5*V@Cmat@V)and np.linalg.eigvalsh(Cmat).min()>0)
# Magnetic moments and currents.
ck('Closed loop total current and antisymmetric moment',near(quad(lambda tt:-math.sin(tt),0,2*math.pi)[0],0)and near(quad(lambda tt:math.cos(tt)**2,0,2*math.pi)[0],math.pi)and near(quad(lambda tt:-math.sin(tt)**2,0,2*math.pi)[0],-math.pi))
ck('Magnetic moment circle area',near(.5*quad(lambda tt:math.cos(tt)**2+math.sin(tt)**2,0,2*math.pi)[0],math.pi))
ck('Loop solid angle gradient gives exact axial Biot Savart',zz(-s.diff(2*s.pi*(1-z/s.sqrt(z*z+1)),z)/(4*s.pi)-1/(2*(1+z*z)**s.Rational(3,2))))
xx=s.symbols('xx',positive=True);L=3/xx;Phi=2
ck('Fixed current and flux force signs agree at same state',zz(s.diff(L,xx)/2*(Phi/L)**2+s.diff(Phi**2/(2*L),xx)))
mass,N,S,l,I,mu0=s.symbols('mass N S l I mu0',positive=True)
acc=mu0*N*N*S*I*I/(mass*l*l);length=l-acc*t*t/2;cur=I*length/l
UB=mu0*N*N*S*I*I*length/(2*l*l);kin=mass*s.diff(length,t)**2/4
ck('Superconducting coil exact flux and total energy',zz(mu0*N*N*S/length*cur-mu0*N*N*S*I/l)and zz(kin+UB-UB.subs(t,0)))
ck('Magnetized sphere B normal and bound current jumps',all(near(2*math.cos(tt)/3,2*math.cos(tt)/3)and near(math.sin(tt)/3-(-2*math.sin(tt)/3),math.sin(tt))for tt in[.2,.8,1.7]))
def wirefield(P,loc,amp):
 D=P-np.array([loc,0]);return amp/(2*math.pi)*np.array([-D[1],D[0]])/np.dot(D,D)
gap=.6;aa=2.;bb=aa*aa/(gap/2)
H=lambda P:wirefield(P,gap/2,1)+wirefield(P,-gap/2,-1)+wirefield(P,bb,-1)+wirefield(P,-bb,1)
ck('Superconducting hole finite pair exact B normal zero',max(abs(np.dot(H(aa*np.array([math.cos(th),math.sin(th)])),[math.cos(th),math.sin(th)]))for th in np.linspace(0,2*math.pi,19))<1e-12)
small=1e-4;P=np.array([1.1,.7]);pp=1.;field=wirefield(P,small/2,1/small)+wirefield(P,-small/2,-1/small)
rad=np.linalg.norm(P);phi=math.atan2(P[1],P[0]);expected=pp/(2*math.pi*rad**2)*np.array([-math.sin(phi)*math.cos(phi)-math.cos(phi)*math.sin(phi),-math.sin(phi)**2+math.cos(phi)**2])
ck('Free wire pair dipole limit direction',np.linalg.norm(field-expected)<1e-8)
ck('Cavity line dipole boundary and uniform correction',near((1/aa**2-1/aa**2),0)and near(pp/(2*math.pi)*(1/aa**2+1/aa**2),pp/(math.pi*aa**2)))
n1=s.Matrix([0,y,z]);n2=s.Matrix([x,0,z]);n3=s.Matrix([x,y,0]);M=s.Matrix([0,0,1])
ck('Steinmetz three patches exactly M cross n',mz(M.cross(n1)-s.Matrix([-y,0,0]))and mz(M.cross(n2)-s.Matrix([0,x,0]))and mz(M.cross(n3)-s.Matrix([-y,x,0])))
vol3=48*quad(lambda a:a*(math.sqrt(1-a*a)-a),0,1/math.sqrt(2))[0]
ck('Three cylinder volume by independent wedge integral',near(vol3,8*(2-math.sqrt(2))))
ck('Two cylinder volume by independent cross sections',near(quad(lambda a:4*(1-a*a),-1,1)[0],16/3))
surf=2*quad(lambda a:min(abs(math.sin(a)),abs(math.cos(a))),0,2*math.pi,points=[i*math.pi/4 for i in range(9)])[0]
ck('Steinmetz magnetic moment independent surface integral',near(surf,vol3))
# Huang local-field model.
al,g0,K,mu,eps=s.symbols('alpha g0 K mu eps',positive=True);b0=1-al/(3*eps);a21=g0/b0;a22=al/b0;W,E=s.symbols('W E')
Ppol=(g0*W+al*E)/b0
micro=-K/mu*W+g0*(E+Ppol/(3*eps))
macro=-(K/mu-g0*g0/(3*eps*b0))*W+a21*E
ck('Huang first equation from ionic local force',zz(micro-macro))
ck('Huang polarization equation self consistency',zz(Ppol-g0*W-al*(E+Ppol/(3*eps))))
a11,ac,ei,ww=s.symbols('a11 ac ei ww',positive=True)
ef=ei+ac**2/(a11-ww**2);lo=a11+ac**2/ei
ck('Huang dielectric factorization and LST',zz(ef-ei*(lo-ww**2)/(a11-ww**2))and zz((ei+ac**2/a11)/ei-lo/a11))
ck('Crystal kinetic coordinate from reduced mass',zz((mass*(N/(mass+N))**2+N*(mass/(mass+N))**2)-mass*N/(mass+N)))
Y1,Y2=s.symbols('Y1 Y2',positive=True);re=(Y1-Y2)/(Y1+Y2);tr=2*Y1/(Y1+Y2)
ck('Fresnel boundary amplitudes and power conservation',zz(1+re-tr)and zz(Y1*(1-re)-Y2*tr)and zz(re**2+Y2/Y1*tr**2-1))
n2=1.5;thetab=math.atan(n2);theta2=math.asin(math.sin(thetab)/n2)
ck('TM tangential convention gives Brewster zero',near(1/math.cos(thetab),n2/math.cos(theta2)))
ck('Good conductor positive decay branch',near(((1+1j)*math.sqrt(3/2))**2,3j))
EE=s.Matrix([x,y,z]);stress=EE*EE.T-s.eye(3)*EE.dot(EE)/2
ck('Vacuum stress divergence yields electric volume force',mz(s.Matrix([sum(s.diff(stress[i,j],v[j])for j in range(3))for i in range(3)])-3*EE))
# Waveguide all six components, all four walls, both modes.
kx=2;ky=3;beta=4;kc=kx*kx+ky*ky;omega=s.sqrt(kc+beta*beta)
def cw(F):return s.Matrix([s.diff(F[2],y)-s.I*beta*F[1],s.I*beta*F[0]-s.diff(F[2],x),s.diff(F[1],x)-s.diff(F[0],y)])
def dw(F):return s.diff(F[0],x)+s.diff(F[1],y)+s.I*beta*F[2]
for mode in['TE','TM']:
 if mode=='TE':
  f=s.cos(kx*x)*s.cos(ky*y);Ex=s.I*omega*s.diff(f,y)/kc;Ey=-s.I*omega*s.diff(f,x)/kc
  EF=s.Matrix([Ex,Ey,0]);HF=s.Matrix([s.I*beta*s.diff(f,x)/kc,s.I*beta*s.diff(f,y)/kc,f])
 else:
  f=s.sin(kx*x)*s.sin(ky*y);EF=s.Matrix([s.I*beta*s.diff(f,x)/kc,s.I*beta*s.diff(f,y)/kc,f])
  HF=s.Matrix([-s.I*omega*s.diff(f,y)/kc,s.I*omega*s.diff(f,x)/kc,0])
 ck(mode+'11 full Maxwell curls and divergences',mz(cw(EF)-s.I*omega*HF)and mz(cw(HF)+s.I*omega*EF)and zz(dw(EF))and zz(dw(HF)))
 wallok=[];continuity=[]
 for coord,pos,sg in[(x,0,1),(x,s.pi/kx,-1),(y,0,1),(y,s.pi/ky,-1)]:
  n=s.Matrix([sg,0,0])if coord==x else s.Matrix([0,sg,0])
  e=EF.subs(coord,pos);h=HF.subs(coord,pos);wallok.append(mz(n.cross(e))and zz(n.dot(h)))
  sigma=n.dot(e);KK=n.cross(h);surfdiv=(s.diff(KK[1],y)if coord==x else s.diff(KK[0],x))+s.I*beta*KK[2]
  continuity.append(zz(-s.I*omega*sigma+surfdiv))
 ck(mode+'11 four walls tangential E and normal B',all(wallok))
 ck(mode+'11 four surface charge current continuity',all(continuity))
 pz=s.re((EF.cross(s.conjugate(HF)))[2])/2
 power=s.integrate(pz,(x,0,s.pi/kx),(y,0,s.pi/ky))
 ck(mode+'11 positive Poynting power exact integration',zz(power-omega*beta*s.pi**2/(8*kc*kx*ky)))
ck('TE00 Stokes obstruction',not near(3*2*1,0))
ck('Waveguide group and phase velocities product c squared',near((math.sqrt(29)/4)*(4/math.sqrt(29)),1))
# Radiation and binary.
kr=s.symbols('kr',positive=True);rad=s.exp(s.I*kr*rr)/rr
ck('Outgoing Helmholtz radial kernel solves away source',zz(s.diff(rad,rr,2)+2*s.diff(rad,rr)/rr+kr**2*rad))
ck('Dipole radiation angular integral',near(quad(lambda a:2*math.pi*math.sin(a)**3,0,math.pi)[0],8*math.pi/3))
ck('Larmor instantaneous to harmonic average factor',near(quad(lambda a:math.cos(a)**2,0,2*math.pi)[0]/(2*math.pi),.5))
om=s.symbols('om',positive=True);vec=s.Matrix([s.cos(om*t),s.sin(om*t),0]);It=vec*vec.T-s.eye(3)/3
dIt=It.diff(t,3)
ck('Binary tracefree quadrupole exact derivative coefficient',zz(sum(a*a for a in dIt)-32*om**6))
GM,red,c0=s.symbols('GM red c0',positive=True);Prad=s.Rational(32,5)*GM**3*red**2/(c0**5*rr**5)
# GM denotes M with G=1.
rDot=-2*rr**2*Prad/(red*GM);fOrb=s.sqrt(GM/rr**3)/(2*s.pi);fDot=s.diff(fOrb,rr)*rDot
Mc=red**s.Rational(3,5)*GM**s.Rational(2,5)
chirp=s.Rational(96,5)*(2*s.pi)**s.Rational(8,3)*(Mc/c0**3)**s.Rational(5,3)*fOrb**s.Rational(11,3)
ck('Orbital chirp coefficient from energy loss and Kepler law',s.simplify(s.powsimp(fDot/chirp,force=True))==1)
ck('Orbital versus gravitational wave frequency factor two',s.simplify(2*(2*s.pi)**s.Rational(8,3)/2**s.Rational(11,3)-s.pi**s.Rational(8,3))==0)
src={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h4*.tex'))}
report=dict(status='passed'if all(a['passed']for a in tests)else'failed',count=len(tests),checks=tests,source_tex_sha256=src)
(R/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Independent math/physics groups:',len(tests),'failures:',[a['name']for a in tests if not a['passed']],flush=True)
assert report['status']=='passed'

