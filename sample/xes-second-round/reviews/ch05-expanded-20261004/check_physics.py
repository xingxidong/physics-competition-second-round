from pathlib import Path
import math,json,re
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp,quad
H=Path(__file__).resolve().parent;B=H.parents[1];checks=[]
def ok(name,**data):checks.append(dict(name=name,status='passed',**data))
# Radial curvature is differentiated before imposing circular equilibrium.
r,n,k,m,h=sp.symbols('r n k m h',positive=True)
V=k*r**(n+1)/(n+1)+m*h*h/(2*r*r)
assert sp.simplify(sp.diff(V,r,2).subs(k,m*h*h/r**(n+3))-m*h*h*(n+3)/r**4)==0
# Critical inverse-cube motion with a range of admissible initial states.
for C in [-.4,0,.7]:
 for vr in [-.1,0,.2]:
  r0=1.3;E=vr*vr/2+C/(2*r0*r0)
  out=solve_ivp(lambda t,y:[y[1],C/y[0]**3],[0,.4],[r0,vr],rtol=1e-11,atol=1e-12)
  assert abs(out.y[0,-1]**2-(r0*r0+2*r0*vr*.4+2*E*.4**2))<1e-10
ok('power-law curvature and critical inverse-cube exact radial solution')
# Original figure 5.2: check every annotated stationary point and turning radius.
fns=[lambda r:.5/r**2-1/(3*r**3),lambda r:.5/r**2-1/r,lambda r:.5/r**2+.5*r*r]
for f in fns:assert abs((f(1+1e-5)-f(1-1e-5))/2e-5)<1e-8
for rr in [(1-math.sqrt(.4))/.6,(1+math.sqrt(.4))/.6]:assert abs(fns[1](rr)+.3)<1e-12
for rr in [math.sqrt(2-math.sqrt(3)),math.sqrt(2+math.sqrt(3))]:assert abs(fns[2](rr)-2)<1e-12
ok('effective-potential figure stationary points and four energy intersections')
# Orbital state and LRL invariant from integrated Cartesian dynamics (not polar formulas).
a,e=1.7,.46;rp=a*(1-e);vp=math.sqrt((1+e)/(a*(1-e)));T=2*math.pi*a**1.5
ode=lambda t,y:[y[2],y[3],-y[0]/(y[0]**2+y[1]**2)**1.5,-y[1]/(y[0]**2+y[1]**2)**1.5]
sol=solve_ivp(ode,[0,T],[rp,0,0,vp],rtol=2e-11,atol=1e-12,max_step=.02,dense_output=True)
E=[];Ls=[];es=[]
for state in sol.y.T:
 pos=np.r_[state[:2],0.];vel=np.r_[state[2:],0.];L=np.cross(pos,vel);ev=np.cross(vel,L)-pos/np.linalg.norm(pos)
 E.append(vel@vel/2-1/np.linalg.norm(pos));Ls.append(L[2]);es.append(ev)
assert max(abs(np.array(E)+1/(2*a)))<1e-9 and max(abs(np.array(Ls)-rp*vp))<1e-9
assert np.max(np.abs(np.array(es)-[e,0,0]))<1e-9
assert np.max(abs(sol.y[:,-1]-sol.y[:,0]))<1e-8
# Angular basis cross product catches the previous sign error.
er=np.array([1.,0.,0.]);ez=np.array([0.,0.,1.]);assert np.allclose(np.cross(er,ez),[0,-1,0])
ok('Cartesian orbit integration: energy, angular momentum, LRL direction and period',max_LRL_error=float(np.max(abs(np.array(es)-[e,0,0]))))
# Eccentric anomaly time versus integrated position.
for EE in [.4,1.5,3,5.4]:
 tt=(EE-e*np.sin(EE))*a**1.5;xy=[a*(np.cos(EE)-e),a*np.sqrt(1-e*e)*np.sin(EE)]
 assert np.max(abs(sol.sol(tt)[:2]-xy))<1e-8
ok('eccentric anomaly and Kepler time equation against trajectory integration')
# Tangential launch classification and Hohmann endpoint matching.
for lam in [.3,.8,1,1.2,1.6]:
 energy=(lam*lam-2)/2;ecc=abs(lam*lam-1);p=lam*lam
 assert abs(ecc*ecc-1-2*energy*p)<1e-13
 if lam<math.sqrt(2):
  rr=lam*lam/(2-lam*lam);vv=lam/rr;assert abs(vv*vv/2-1/rr-energy)<1e-12
for ratio in [1.001,2,9]:
 at=(1+ratio)/2;v1=math.sqrt(2-1/at);v2=math.sqrt(2/ratio-1/at)
 assert abs(v1-ratio*v2)<1e-12 and v1>1 and v2<1/math.sqrt(ratio)
ok('tangential launch branches and two-impulse transfer conservation')
# Linear force trajectories: exact radial period and E,L.
w=1.3;A=2.;BB=1.1
for tt in np.linspace(0,10,100):
 xx,yy=A*np.cos(w*tt),BB*np.sin(w*tt);vx,vy=-A*w*np.sin(w*tt),BB*w*np.cos(w*tt)
 assert abs(xx*vy-yy*vx-w*A*BB)<1e-12
 assert abs((vx*vx+vy*vy+w*w*(xx*xx+yy*yy))/2-w*w*(A*A+BB*BB)/2)<1e-12
ok('linear central force ellipse energy, angular momentum, radial oscillation')
# Radial-fall integral checked directly by quadrature at nonzero surface radii.
for z in [.01,.2,.7,.99]:
 exact=(math.acos(math.sqrt(z))+math.sqrt(z*(1-z)))/math.sqrt(2)
 numerical=quad(lambda r:1/math.sqrt(2*(1/r-1)),z,1,epsabs=1e-10)[0]
 assert abs(exact-numerical)<1e-9
ok('radial-fall substitution and finite-surface time')
# Halley values from data and Cartesian direction from the parametric orbit derivative.
aa=76.1**(2/3);ee=1-.590/aa;pp=aa*(1-ee*ee);th=np.deg2rad(72);rr=pp/(1+ee*np.cos(th));hh=2*np.pi*np.sqrt(pp)
def pos(t):return pp/(1+ee*np.cos(t))*np.array([np.cos(t),np.sin(t)])
vel=(pos(th+1e-6)-pos(th-1e-6))/(2e-6)*hh/rr**2
speed=np.linalg.norm(vel)*1.5e8/(365.25*86400);angle=np.degrees(np.arctan2(vel[1],vel[0]));assert abs(speed-44.12137)<1e-5 and abs(angle-126.69522)<1e-5
ok('Halley: both angle conventions and AU/year conversion',speed_km_s=float(speed),fixed_axis_angle_degrees=float(angle))
# Symmetric mass loss: eccentricity and pericentre at unchanged velocity.
for loss in [0,.3,1.49]:
 total=3.;gg=total-loss;energy=total/2-gg;eprime=loss/gg;ap=gg/(total-2*loss)
 assert abs(ap*(1-eprime)-1)<1e-12 and abs(1+2*energy*total/gg**2-eprime**2)<1e-12
ok('binary mass loss: relative energy, bound threshold, post-loss pericentre')
# Scattering: orbit endpoint velocity angle and integrated momentum transfer.
for bg in [.1,.8,4.]:
 ecc=math.sqrt(1+bg*bg);theta=math.acos(-1/ecc);chi=2*theta-math.pi
 assert abs(math.tan(chi/2)-1/bg)<1e-12
for rs,R in [(.2,2),(2,20)]:
 ag=.1
 exact=2*math.pi*ag*ag*math.log((R*R+ag*ag)/(rs*rs+ag*ag))
 val=quad(lambda b:2*math.pi*b*(1-math.cos(2*math.atan(ag/b))),rs,R,epsabs=1e-12)[0]
 assert abs(exact-val)<1e-12
# Focusing diagram generated with periapse one and impact parameter 1.5.
assert abs(3.6/(1+2.6)-1)<1e-14 and abs(3.6/math.sqrt(2.6**2-1)-1.5)<1e-14
ok('scattering angle, finite-angle drag integral and focusing diagram')
# Near-circular perturbed orbit: compare two consecutive periapses.
kk=1e-4;hh=math.sqrt(1-kk)
def radial(t,z):r,vr,theta=z;return [vr,hh*hh/r**3-1/r**2+kk*r,hh/r**2]
def peri(t,z):return z[1]
peri.direction=1
out=solve_ivp(radial,[0,25],[1.001,0,0],events=peri,rtol=1e-11,atol=1e-13,max_step=.02)
ts=out.t_events[0];zs=out.y_events[0];rate=(zs[1,2]-zs[0,2]-2*np.pi)/(ts[1]-ts[0]);pred=math.sqrt(1-kk)-math.sqrt(1-4*kk)
assert abs(rate-pred)<2e-9
ok('apsidal precession: independent radial integration',rate=float(rate),linear_amplitude_prediction=pred)
# Small drag: exact angular momentum decay and first-order secular estimates.
gamma=1e-6;ecc=.4;rp=1-ecc;vp=math.sqrt((1+ecc)/(1-ecc));end=20*math.pi
out=solve_ivp(lambda t,z:[z[2],z[3],-z[0]/(z[0]**2+z[1]**2)**1.5-gamma*z[2],-z[1]/(z[0]**2+z[1]**2)**1.5-gamma*z[3]],[0,end],[rp,0,0,vp],rtol=1e-11,atol=1e-12,max_step=.02)
x,y,vx,vy=out.y[:,-1];En=(vx*vx+vy*vy)/2-1/math.hypot(x,y);Ln=x*vy-y*vx;en=math.sqrt(1+2*En*Ln*Ln)
assert abs(Ln/(rp*vp)-math.exp(-gamma*end))<1e-9 and abs(en-ecc)<1e-7
assert abs(En/(-.5)-math.exp(2*gamma*end))<1e-7
ok('weak drag: exact L decay and secular E/e over ten periods',eccentricity_change=en-ecc)
(H/'physics_checks.json').write_text(json.dumps(dict(status='passed',checks=checks,limits=['近圆进动按径向扰动一阶；弱阻力按每周期小改变量平均；点质量奇点不跨越；撞击阻力采用完全吸收且弱聚焦。']),ensure_ascii=False,indent=2)+'\n')
print('Passed',len(checks),'physics groups')
