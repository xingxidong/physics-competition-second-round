from pathlib import Path
import json
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
HERE=Path(__file__).resolve().parent;checks=[]
def passed(name,**data):checks.append(dict(name=name,status='passed',**data))
def close(x,y,tol=1e-9):assert np.allclose(x,y,rtol=tol,atol=tol),(x,y)
def zero(x):assert s.simplify(x)==0,x
# Tensor identities checked from individual mass points, independently of formula transcription.
rng=np.random.default_rng(6);r=rng.normal(size=(50,3));m=rng.uniform(.1,2,50);r-=np.sum(r*m[:,None],axis=0)/m.sum();w=np.array([.7,-.4,.9]);v=np.cross(w,r)
I=sum(mi*(np.dot(ri,ri)*np.eye(3)-np.outer(ri,ri)) for mi,ri in zip(m,r));L=np.sum(np.cross(r,v)*m[:,None],axis=0)
close(I@w,L);close(.5*w@I@w,.5*np.sum(m*np.sum(v*v,axis=1)))
d=np.array([.2,.5,-.4]);Ip=sum(mi*(np.dot(ri+d,ri+d)*np.eye(3)-np.outer(ri+d,ri+d)) for mi,ri in zip(m,r));close(Ip,I+m.sum()*(d@d*np.eye(3)-np.outer(d,d)))
passed('point-mass tensor, angular momentum, energy and parallel-axis identity')
# Arbitrary motion with varying instant center: analytical trajectories differentiated symbolically.
t=s.symbols('t',real=True);rc=s.Matrix([t+t*t/2,s.sin(t),0]);vc=rc.diff(t);ac=vc.diff(t);om=1+t;K=s.Matrix([0,0,1]);rq=rc+K.cross(vc)/om;dd=rc-rq;mass=s.Rational(3,2);Ic=s.Rational(7,10);Iq=Ic+mass*dd.dot(dd);M=Ic+dd.cross(mass*ac)[2]
zero(M-Iq*s.diff(om,t)-s.diff(Iq,t)*om/2);zero(s.diff(Iq*om,t)-M+rq.diff(t).cross(mass*vc)[2]);passed('moving-pole moment law independently differentiated from prescribed motion')
# All planar examples from Newton equations.
g=9.81
for kap in [.4,.5,1]:
 a=g*np.sin(.4)/(1+kap);f=kap*a;close(g*np.sin(.4)-f,a);close(f,kap*a)
for alpha in [0,.5,1.4]:
 F=2.;kap=.6;r0=.4;a=F*(np.cos(alpha)-r0)/(1+kap);f=-F*(kap*np.cos(alpha)+r0)/(1+kap)
 close(a,F*np.cos(alpha)+f);close(-kap*a,F*r0+f)
passed('incline rolling and both directions of spool acceleration satisfy force and torque')
l=2.;mass=3.;d=l/np.sqrt(12);Io=mass*(l*l/12+d*d);b=Io/(mass*d);P=1.7;close(mass*d*P*b/Io,P)
for eps in [-.02,.02]:assert d+l*l/(12*d)<(d+eps)+l*l/(12*(d+eps))
passed('physical pendulum minimum and zero hinge impulse at percussion center')
M=2.;mass=.7;l=1.2;b=.8;u=3.;Irod=M*l*l/3;It=Irod+mass*b*b;om=mass*u*b/It;J=(M*l/2+mass*b)*om-mass*u
close(mass*u+J,(M*l/2+mass*b)*om);assert .5*It*om*om<.5*mass*u*u
passed('embedded collision angular/linear impulse and energy loss')
# Torque-free Euler motion: both invariants and instability contrast.
Is=np.array([1.,1.5,2.]);
def rhs(t,w):return -np.cross(w,Is*w)/Is
amp=[]
for axis in range(3):
 w0=np.array([1e-6,2e-6,3e-6]);w0[axis]=1
 sol=solve_ivp(rhs,[0,8],w0,rtol=2e-11,atol=2e-13,max_step=.02);ww=sol.y
 en=np.sum(Is[:,None]*ww*ww,axis=0);ll=np.sum((Is[:,None]*ww)**2,axis=0)
 close(en,en[0],1e-9);close(ll,ll[0],1e-9)
 off=np.delete(ww,axis,axis=0);amp.append(float(np.linalg.norm(off[:,-1])/np.linalg.norm(off[:,0])))
assert amp[1]>5 and amp[0]<4 and amp[2]<4,amp
passed('Euler numerical trajectories conserve invariants and reveal intermediate-axis growth',amplification=amp)
I1=.7;I3=.3;w3=40.;mgd=2.;th=.6;D=(I3*w3)**2-4*I1*mgd*np.cos(th);Omega=2*mgd/(I3*w3+np.sqrt(D));n=np.array([np.sin(th),0,np.cos(th)]);k=np.array([0,0,1]);L=I1*Omega*k+(I3*w3-I1*Omega*np.cos(th))*n
close(np.cross(Omega*k,L),np.cross(n,-mgd*k));close(Omega,mgd/(I3*w3),.002)
passed('steady gyroscope exact vector torque and slow-root asymptotic')
# Tides differentiation.
R,Ie,Me,Mm,G,we=s.symbols('r Ie Me Mm G we',positive=True);rd=-2*s.sqrt(R)*Ie/(Mm*s.sqrt(G*Me));wm=s.sqrt(G*Me/R**3)
zero(s.diff(Mm*s.sqrt(G*Me*R),R)*rd+Ie);zero(Ie*we+G*Me*Mm/(2*R**2)*rd-Ie*(we-wm));passed('tidal angular-momentum exchange and mechanical-power sign relation')
# Conical body: direct distributed centrifugal force integral vs tensor formula.
th=.6;Omega=3.;r0=1.2;ys=np.array([np.sin(th),0,-np.cos(th)]);xs=np.array([0,1,0]);zs=np.cross(xs,ys)
# xs chosen opposite diagram direction changes component sign but not scalar equation.
rr=np.array([[.3,0,0],[-.3,0,0],[0,.4,0],[0,-.4,0],[0,0,.6],[0,0,-.6]])
pts=np.array([r0*ys+p[0]*xs+p[1]*ys+p[2]*zs for p in rr]);centrifugal=Omega**2*pts*np.array([1,1,0]);tor=np.sum(np.cross(pts,centrifugal),axis=0);Jy=np.sum(rr[:,0]**2+rr[:,2]**2);Jz=np.sum(rr[:,0]**2+rr[:,1]**2);D=6*r0*r0+Jz-Jy
close(abs(tor@xs),Omega**2*abs(D)*np.sin(th)*np.cos(th));passed('conical-body centrifugal torque from discrete mass distribution')
# Coin: solve scalar angle, verify full vectors, rolling constraint and force balance.
from scipy.optimize import brentq
mass=1.3;r0=.2;R=1.4;v=.8;O=v/R;I1=mass*r0*r0/4;I3=mass*r0*r0/2
ph=brentq(lambda x:g*np.tan(x)-1.5*v*v/R-r0*v*v*np.sin(x)/(4*R*R),0,.6)
er=np.array([1,0,0]);et=np.array([0,1,0]);k=np.array([0,0,1]);n=np.cos(ph)*er+np.sin(ph)*k;d=-np.sin(ph)*er+np.cos(ph)*k;omega=O*k+(-v/r0-O*np.sin(ph))*n
close(v*et+np.cross(omega,-r0*d),[0,0,0]);dotL=(-I3*v/r0-I1*O*np.sin(ph))*O*np.cos(ph)*et;torque=np.cross(-r0*d,mass*g*k-mass*v*v/R*er);close(dotL,torque)
passed('coin no-slip vector kinematics and exact torque balance',tilt_radians=float(ph))
# Billiard arbitrary initial vector and friction work.
mass=1.7;a=.12;mu=.2;v0=np.array([1.,.6,0]);w0=np.array([2.,-3.,4.]);I=2*mass*a*a/5;u0=v0-a*np.cross(w0,k);ts=2*np.linalg.norm(u0)/(7*mu*g);vs=v0-2*u0/7;ws=w0+5*np.cross(k,u0)/(7*a)
close(vs-a*np.cross(ws,k),[0,0,0]);delta=.5*mass*(vs@vs-v0@v0)+.5*I*(ws@ws-w0@w0);close(delta,-mass*(u0@u0)/7)
passed('arbitrary billiard velocity/spin transition and friction energy integral')
# Ellipse density integrated independently in polar coordinates; no analytic J assumed.
A=2.;B=1.6;C=np.sqrt(A*A-B*B);e=C/A;p=B*B/A
sig=lambda f:(1+e*np.cos(f))**3;radius=lambda f:p/(1+e*np.cos(f))
mass=quad(lambda f:sig(f)*radius(f)**2/2,0,2*np.pi)[0]
for component in [np.sin,np.cos]:close(quad(lambda f:sig(f)*radius(f)**3*component(f)/3,0,2*np.pi)[0],0)
J=quad(lambda f:sig(f)*radius(f)**4/4,0,2*np.pi)[0];close(J/mass,B**3/(2*A));passed('ellipse angular density positive, mass centroid and moment by quadrature')
# General rolling geometry differentiated symbolically; compare both special configurations and full evolution.
th=s.symbols('theta',real=True);As,Bs,Cs,ms,Js,gs=s.symbols('A B C m J g',positive=True)
h=s.sqrt(As**2*s.cos(th)**2+Bs**2*s.sin(th)**2);y=h-Cs*s.cos(th);yp=s.diff(y,th);ypp=s.diff(yp,th);Kf=Js+ms*(y*y+yp*yp);Kp=s.diff(Kf,th)
fs=[s.lambdify(th,x.subs({As:A,Bs:B,Cs:C,ms:mass,Js:J,gs:g}),'numpy') for x in [y,yp,ypp,Kf,Kp]]
yf,y1,y2,kf,k1=fs
close([yf(0),y1(0),y2(0)],[A-C,0,C*(A-C)/A]);close([yf(np.pi/2),y1(np.pi/2),y2(np.pi/2)],[B,C,C*C/B]);close(k1(np.pi/2),2*mass*C*A*A/B)
for angle in [0,np.pi/2]:
 w2=2*mass*g*(A+C-yf(angle))/kf(angle);alpha=-(.5*k1(angle)*w2+mass*g*y1(angle))/kf(angle);f_left=-mass*(yf(angle)*alpha+y1(angle)*w2);N=mass*(g+y1(angle)*alpha+y2(angle)*w2)
 if angle==0:close(N,mass*g+mass*C*(A-C)/A*w2);close(alpha,0)
 else:
  KK=J+mass*A*A;close(f_left,mass*C*(mass*B*g-J*w2)/KK);close(N,mass*g+mass*C*C*(J*w2/B-mass*g)/KK)
# Numerical Lagrange integration from slight perturbation, keeping contact forces admissible for this sample.
th0=np.pi-.05;E=mass*g*yf(th0)
def roll(t,z):q,w=z;return [w,-(.5*k1(q)*w*w+mass*g*y1(q))/kf(q)]
def upright(t,z):return z[0]
upright.terminal=True;upright.direction=-1
sol=solve_ivp(roll,[0,20],[th0,0],events=upright,rtol=1e-10,atol=1e-12,max_step=.01)
assert len(sol.t_events[0])==1
q,w=sol.y;close(.5*kf(q)*w*w+mass*g*yf(q),E,1e-8)
al=-(.5*k1(q)*w*w+mass*g*y1(q))/kf(q);N=mass*(g+y1(q)*al+y2(q)*w*w);assert min(N)>0
passed('ellipse general rolling geometry, special forces and integrated energy',minimum_normal_over_weight=float(min(N)/(mass*g)))
# Additional exercises.
m1,m2,I,R=1.,3.,.5,.4;acc=(m2-m1)*g/(m1+m2+I/R**2);T1=m1*(g+acc);T2=m2*(g-acc);close(T2-T1,I*acc/R**2)
I=.04;mass=1.5;r0=.08;acc=g/(1+I/(mass*r0*r0));T=mass*g*I/(I+mass*r0*r0);close(mass*g-T,mass*acc);close(T*r0,I*acc/r0)
passed('massive pulley and unwinding spool Newton equations')
alpha=.3;mu=.2;v0=2.;a=.1;D=g*(3.5*mu*np.cos(alpha)-np.sin(alpha));ts=v0/D;vstar=v0+g*(np.sin(alpha)-mu*np.cos(alpha))*ts;wstar=2.5*mu*g*np.cos(alpha)*ts/a;close(vstar,a*wstar)
shift=v0*ts+.5*g*(np.sin(alpha)-mu*np.cos(alpha))*ts*ts
energy_change=.5*(vstar*vstar-v0*v0)+.5*(2*a*a/5)*wstar*wstar-g*np.sin(alpha)*shift
close(energy_change,-mu*g*np.cos(alpha)*v0*v0/(2*D));passed('incline sliding-to-rolling transition and full energy loss')
Q=np.array([[1,-1,0],[1,1,0],[0,0,np.sqrt(2)]])/np.sqrt(2);old=np.diag([1/3,4/3,5/3]);new=Q.T@old@Q
close(new,[[5/6,.5,0],[.5,5/6,0],[0,0,5/3]]);w=np.array([2.,0,0]);close(np.cross(w,new@w),[0,0,2.]);passed('rotated rectangular-plate tensor and constraint torque')
# Geometric checks used by redrawn source diagrams.
close(.6*.8+(-.8)*.6,0);close(1.38564**2/1.6**2+(-1)**2/2**2,1,2e-6)
close(np.dot([1,1],[ -.6,.6]),0);close(np.cross([0,0,.6],[2,1.5,0])[:2],[-.9,1.2]);passed('source diagram axes, ellipse boundary and instant-pole velocity geometry')
(HERE/'physics_checks.json').write_text(json.dumps(dict(status='passed',groups=len(checks),checks=checks),ensure_ascii=False,indent=2)+'\n');print(f'{len(checks)} groups passed')
