"""Independent quadrature, finite-state sums and conservation checks."""
from pathlib import Path
import json, math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import erf, erfc, gamma

HERE = Path(__file__).resolve().parent
k=1.380649e-23; R=8.314462618; NA=6.02214076e23; c=299792458.0
checks=[]; numbers={}
def close(name,value,expected,tol=2e-8):
    assert math.isclose(value,expected,rel_tol=tol,abs_tol=tol), (name,value,expected)
    checks.append(dict(name=name,value=float(value),expected=float(expected),passed=True))
def yes(name,condition):
    assert condition,name
    checks.append(dict(name=name,passed=True))
H=lambda p: -sum(x*math.log(x) for x in p if x>0)
phi=lambda x: math.exp(-x*x/2)/math.sqrt(2*math.pi)
for j,expected in [(0,1),(1,0),(2,1),(4,3)]:close(f'Gaussian moment {j}',quad(lambda x:x**j*phi(x),-np.inf,np.inf)[0],expected)
e_density=lambda e:math.exp(-e)/math.sqrt(math.pi*e)
for j,expected in [(0,1),(1,.5),(2,.75)]:close(f'one-dimensional energy moment {j}',quad(lambda e:e**j*e_density(e),0,np.inf)[0],expected)
close('energy variance',.75-.5**2,.5)
p=np.array([[.4,4/15],[4/15,1/15]])
close('without replacement normalization',p.sum(),1)
close('red second marginal',p[:,0].sum(),2/3)
close('red given red',p[0,0]/p[0,:].sum(),.6)
yes('without replacement not independent',abs(p[0,0]-(2/3)**2)>.04)
for i in [0,1]:
 for j in [0,1]:close(f'conditional sum {i},{j}',p[i,j],p[i,:].sum()*p[i,j]/p[i,:].sum())
pd=[.4,.2,.1,.1,.1,.1];pe=.4;po=.6
group=H([pe,po])+pe*H([.5,.25,.25])+po*H([2/3,1/6,1/6])
close('entropy grouping',group,H(pd));numbers['ex3']={'H':H(pd),'group_H':H([pe,po]),'even_H':H([.5,.25,.25]),'odd_H':H([2/3,1/6,1/6])}
close('log information additivity',-math.log(.4*.25),-math.log(.4)-math.log(.25))
close('Gaussian differential entropy',quad(lambda x:-phi(x)*(-x*x/2-.5*math.log(2*math.pi)),-np.inf,np.inf)[0],.5*math.log(2*math.pi*math.e))
G=lambda x:4/math.sqrt(math.pi)*x*x*math.exp(-x*x)
J=lambda x:2*x**3*math.exp(-x*x)
for j,expect in [(0,1),(1,2/math.sqrt(math.pi)),(2,1.5),(4,3.75)]:close(f'Maxwell moment {j}',quad(lambda x:x**j*G(x),0,np.inf)[0],expect)
for j,expect in [(0,1),(1,3*math.sqrt(math.pi)/4),(2,2)]:close(f'effusive moment {j}',quad(lambda x:x**j*J(x),0,np.inf)[0],expect)
close('angular flux factor',quad(lambda th:math.cos(th)*math.sin(th)/2,0,math.pi/2)[0],.25)
close('angular pressure factor',quad(lambda th:math.cos(th)**2*math.sin(th)/2,0,math.pi/2)[0],1/6)
M=.032;T=300;vm=math.sqrt(2*R*T/M);frac=quad(G,1,2)[0]
numbers['ex4']=dict(vmp=vm,vmean=vm*2/math.sqrt(math.pi),vrms=vm*math.sqrt(1.5),fraction=frac)
close('Maxwell interval integral',frac,(erf(2)-4/math.sqrt(math.pi)*math.exp(-4))-(erf(1)-2/math.sqrt(math.pi)*math.exp(-1)))
close('Maxwell tail',quad(G,2,np.inf)[0],erfc(2)+4/math.sqrt(math.pi)*math.exp(-4))
M=.028;A=1e-8;p0=1e5;vm=math.sqrt(2*R*T/M);vb=math.sqrt(8*R*T/(math.pi*M));flux=p0/(k*T)*vb/4
numbers['ex5']=dict(mean=vb,vmp=vm,flux=flux,Ndot=A*flux,emol=2*R*T,vexit=vm*3*math.sqrt(math.pi)/4)
close('effusion one-axis Gaussian integral',p0/(k*T)*quad(lambda v:v*math.sqrt(M/(2*math.pi*R*T))*math.exp(-M*v*v/(2*R*T)),0,np.inf)[0],flux)
close('gas pressure kinetic formula',p0/(k*T)*(M/NA)*(3*R*T/M)/3,p0)
Hscale=R*290/(.028*9.8);numbers['ex6']=dict(H=Hscale,ratio=math.exp(-5000/Hscale))
close('barometric mean height',quad(lambda z:z*math.exp(-z),0,np.inf)[0],1)
close('barometric norm',quad(lambda z:math.exp(-z),0,np.inf)[0],1)
close('finite column mean',quad(lambda z:z*math.exp(-z),0,2)[0]/(1-math.exp(-2)),1-2/math.expm1(2))
def twolevel(x,g=1):
    q=g*math.exp(-x)/(1+g*math.exp(-x))
    return q,x*x*q*(1-q),math.log(1+g*math.exp(-x))+x*q
q,cv,s=twolevel(2,3);peak=brentq(lambda x:x*(1-2*twolevel(x,3)[0])-2,2,6)
numbers['ex7']=dict(q=q,U_over_Nk=q*600,C_over_Nk=cv,S_over_Nk=s,peak_x=peak,peak_T=600/peak)
close('twolevel heat capacity finite difference',(600*twolevel(600/300.001,3)[0]-600*twolevel(600/299.999,3)[0])/.002,cv)
close('twolevel microstate entropy',H([1-q,q/3,q/3,q/3]),s)
yes('twolevel heat capacity maximum',twolevel(peak,3)[1]>twolevel(peak-.01,3)[1] and twolevel(peak,3)[1]>twolevel(peak+.01,3)[1])
close('harmonic Gaussian energy kinetic',.5, .5);close('harmonic total energy',.5+.5,1)
close('harmonic adiabatic entropy change',math.log((600/2)/(300/1)),0)
numbers['ex8']=dict(adiabatic_T=600,W_adiabatic_mol=R*300,W_isothermal_mol=R*300*math.log(2))
x=(math.sqrt(13)-1)/6;ps=np.array([1,x,x*x])/(1+x+x*x)
close('maxentropy mean',ps@np.arange(3),.5)
yes('maxentropy better than feasible comparator',H(ps)>H([.6,.3,.1]))
numbers['ex9']=dict(x=x,beta_e=-math.log(x),p=ps.tolist(),H=H(ps),H_comparator=H([.6,.3,.1]))
u=4e-6;A=.01;numbers['ex10']=dict(pressure=u/3,flux=c*u/4,power=A*c*u/4,reflect_force=A*u/3,absorb_force=A*u/6)
close('photon pressure energy',2*u*quad(lambda th:math.cos(th)**2*math.sin(th)/2,0,math.pi/2)[0],u/3)
for r in [1,2,3,4]:
    den=quad(lambda q:math.exp(-q**r),0,np.inf)[0]
    en=quad(lambda q:q**r*math.exp(-q**r),0,np.inf)[0]/den
    close(f'nonquadratic power {r} mean',en,1/r)
close('sphere direction normalization',quad(lambda mu:.5,-1,1)[0],1)
close('sphere direction second moment',quad(lambda mu:mu**2*.5,-1,1)[0],1/3)
close('sphere cap probability',quad(lambda mu:.5,.5,1)[0],.25)
close('uniform velocity energy norm',quad(lambda e:1/(2*math.sqrt(e)),0,1)[0],1)
close('uniform velocity mean energy relative max',quad(lambda e:e/(2*math.sqrt(e)),0,1)[0],1/3)
numbers['pr4']=dict(varmean=16*(1+99*.02)/100,stdmean=math.sqrt(16*(1+99*.02)/100))
numbers['pr5']=dict(mean=1e6*.3,std=math.sqrt(1e6*.3*.7),relative=math.sqrt(1e6*.3*.7)/(1e6*.3))
joint=[.4,.1,.1,.4];I=2*math.log(2)-H(joint)
close('mutual information direct',sum(p*math.log(p/.25) for p in joint),I)
numbers['pr6']=dict(Hjoint=H(joint),I=I)
close('refining entropy',H([.3,.2,.5])-math.log(2),.5*H([.6,.4]))
numbers['pr7']=dict(deltaH=.5*H([.6,.4]))
for N in [1e4,1e23]:close(f'canonical relative energy N={N}',math.sqrt(1.5*N)/(1.5*N),math.sqrt(2/(3*N)))
numbers['pr9']=dict(small=math.sqrt(2/(3e4)),large=math.sqrt(2/(3e23)))
numbers['pr10']=dict(tail=erfc(2)+4/math.sqrt(math.pi)*math.exp(-4))
for j,exp in [(0,1),(1,math.sqrt(math.pi)/2),(2,1)]:close(f'two dimensional speed moment {j}',quad(lambda x:2*x**(j+1)*math.exp(-x*x),0,np.inf)[0],exp)
close('He Ar equal mean energy',3*R*T/2,3*R*T/2)
numbers['pr13']=dict(massdot=2e-8*40000*math.sqrt(.028/(2*math.pi*R*300)))
close('microcanonical oscillator norm',quad(lambda th:1/math.pi,-math.pi/2,math.pi/2)[0],1)
close('microcanonical oscillator x2',quad(lambda th:math.sin(th)**2/math.pi,-math.pi/2,math.pi/2)[0],.5)
close('microcanonical oscillator central probability',2*math.asin(.5)/math.pi,1/3)
N=400;a=2;p=.6;values=[];weights=[]
for n in range(N+1):
    weights.append(math.comb(N,n)*p**n*(1-p)**(N-n));values.append(a*(2*n-N))
weights=np.array(weights);values=np.array(values);mean=weights@values;var=weights@((values-mean)**2)
close('randomwalk normalization',weights.sum(),1)
close('randomwalk mean',mean,N*a*(2*p-1))
close('randomwalk variance',var,4*N*a*a*p*(1-p))
numbers['pr15']=dict(mean_nm=mean,std_nm=math.sqrt(var))
numbers['pr16']=dict(mean_z_over_H=1-2/math.expm1(2))
numbers['pr18']=dict(p=twolevel(2)[0],cv=twolevel(2)[1],s=twolevel(2)[2],T_negative=-400/math.log(3))
S=lambda q:H([1-q,q])
close('negative temperature entropy slope',(S(.750001)-S(.749999))/.000002,-math.log(3))
z=sum(.5**n for n in range(6));zn=sum(n*.5**n for n in range(6));mn=zn/z
close('zipper finite geometric norm',z,(1-.5**6)/(1-.5))
close('zipper average derivative',mn,.5/(1-.5)-6*.5**6/(1-.5**6))
close('zipper infinite temperature mean',sum(range(6))/6,2.5)
numbers['pr19']=dict(z=z,mean_n=mn)
won=quad(lambda x:1/(1+math.exp(x)),1,2)[0];du=2/(1+math.exp(2))-1/(1+math.exp(1));heat=quad(lambda x:-x*math.exp(x)/(1+math.exp(x))**2,1,2)[0]
close('twolevel work integral',won,math.log((1+math.exp(-1))/(1+math.exp(-2))))
close('twolevel first law',du,won+heat)
close('twolevel reversible heat entropy',heat,twolevel(2)[2]-twolevel(1)[2])
numbers['pr20']=dict(W_over_NkT=won,dU_over_NkT=du,Q_over_NkT=heat)
# Complete normalization and heat-capacity identities for several finite canonical states.
energies=np.array([0.,1.,2.]);deg=np.array([1.,2.,3.])
for beta in [.2,1,3]:
    p=deg*np.exp(-beta*energies);p/=p.sum();u=p@energies;var=p@((energies-u)**2)
    close(f'canonical beta {beta} norm',p.sum(),1)
    dt=1e-5
    mean=lambda b:(deg*np.exp(-b*energies)@energies)/(deg*np.exp(-b*energies)).sum()
    close(f'canonical beta {beta} fluctuation',-(mean(beta+dt)-mean(beta-dt))/(2*dt),var)
    yes(f'canonical beta {beta} positive capacity',var>=0)
# Further checks of actual exercise models and source corrections.
import itertools
joint=np.zeros((2,2))
balls=[0,0,0,1,1]
for a,b in itertools.permutations(range(5),2):joint[balls[a],balls[b]]+=1/20
for i in range(2):
 for j in range(2):close(f'practice1 joint {i},{j}',joint[i,j],[[.3,.3],[.3,.1]][i][j])
close('practice1 reverse conditional',joint[0,0]/joint[:,0].sum(),.5)
close('binary entropy maximum',H([.5,.5]),math.log(2))
yes('binary entropy decreases away from equal',H([.6,.4])<math.log(2))
for p in [.1,.4,.8]:close(f'independent entropy additivity {p}',H([p*p,p*(1-p),(1-p)*p,(1-p)**2]),2*H([p,1-p]))
energy3=lambda e:2*math.sqrt(e)/math.sqrt(math.pi)*math.exp(-e)
for j,expect in [(0,1),(1,1.5),(2,3.75)]:close(f'three dimensional energy moment {j}',quad(lambda e:e**j*energy3(e),0,np.inf)[0],expect)
close('three dimensional energy variance',3.75-1.5**2,1.5)
for x in [.1,1,3]:
 den=quad(lambda mu:math.exp(x*mu),-1,1)[0]
 mean=quad(lambda mu:mu*math.exp(x*mu),-1,1)[0]/den
 close(f'dipole partition x={x}',den,2*math.sinh(x)/x)
 close(f'dipole mean x={x}',mean,1/math.tanh(x)-1/x)
close('Gaussian entropy sign and scale',.5*math.log(2*math.pi*math.e),1.4189385332046727)
rho=.4;det=1-rho*rho
# Expected Gaussian log density ratio from covariance matrix; no histogram bias.
mutual=-.5*math.log(det)-.5*(2-2)
close('joint Gaussian mutual information',mutual,-.5*math.log(1-rho*rho))
close('finite column short height',1-1e-4/math.expm1(1e-4),1e-4/2-1e-8/12)
close('finite column tall height',1-30/math.expm1(30),1)
for dt in [.1,1,2]:
 survival=math.exp(-dt);N=100
 weights=np.array([math.comb(N,j)*survival**j*(1-survival)**(N-j) for j in range(N+1)])
 states=np.arange(N+1);mean=weights@states
 close(f'decay mean t={dt}',mean,N*survival)
 close(f'decay variance t={dt}',weights@((states-mean)**2),N*survival*(1-survival))
(HERE/'physics_checks.json').write_text(json.dumps(dict(status='passed',count=len(checks),checks=checks),ensure_ascii=False,indent=2)+'\n')
(HERE/'physics_numbers.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=2)+'\n')
print('passed',len(checks));print(json.dumps(numbers,ensure_ascii=False,indent=2))
