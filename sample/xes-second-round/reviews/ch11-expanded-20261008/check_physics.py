from pathlib import Path
import math,cmath,json
HERE=Path(__file__).resolve().parent
R=8.314462618;kB=1.380649e-23
checks=[]
def close(name,value,expected,rtol=2e-4,atol=1e-10):
 assert math.isfinite(value) and abs(value-expected)<=atol+rtol*abs(expected),(name,value,expected)
 checks.append(dict(name=name,value=value,expected=expected,passed=True))
def truth(name,value):
 assert value,name
 checks.append(dict(name=name,passed=True))
# Classical heat and compatibility, calculated directly from the given parameters.
close('NaCl sample heat',.5*2*3*R*50,1247.17)
E1=200e9;E2=100e9;A=1e-4;L=.5;a1=12e-6;a2=20e-6;dT=50
F=-(a1*L+a2*L)*dT/(L/(A*E1)+L/(A*E2))
close('series force',F,-10666.6667)
d1=a1*L*dT+F*L/(A*E1);d2=a2*L*dT+F*L/(A*E2)
close('series first actual length',d1,3.3333333e-5)
close('series total actual length',d1+d2,0)
eps=(E1*a1+E2*a2)/(E1+E2)*dT
close('parallel strain',eps,.000733333333)
s1=E1*(eps-a1*dT);s2=E2*(eps-a2*dT)
close('parallel stress',s1,26.6666667e6)
close('parallel force balance',s1+s2,0,atol=1e-6)
close('gap contact temperature',.0003/(12e-6),25)
close('gap final stress',200e9*(.0003-12e-6*100),-180e6)
close('alumina heat',.2*5*3*R*40,997.74)
close('ruler correction',100*(1+12e-6*30),100.036)
close('hole area growth',1.001*1.002-1,.003002)
beta=(.2096-.20)/(.20*80-.2096*20)
close('U tube expansion coefficient',beta,.00081300813)
close('U tube pressure balance',.20/(1+beta*20)-.2096/(1+beta*80),0)
# LJ derivatives, local expansion and a Gaussian-moment calculation.
def lj(x):return x**-12-2*x**-6
h=1e-4
close('LJ second derivative',(lj(1+h)-2*lj(1)+lj(1-h))/h**2,72,rtol=2e-6)
close('LJ third derivative',(lj(1+2*h)-2*lj(1+h)+2*lj(1-h)-lj(1-2*h))/(2*h**3),-1512,rtol=1e-5)
close('LJ expansion coefficient',3*252/(4*36**2),7/48,rtol=1e-12)
# Surface thermodynamics and state equation.
da=2*.05*.02;sigma=.03;sp=-.0001;T=300
close('film input work',sigma*da,6e-5)
close('film heat',-T*sp*da,6e-5)
close('film energy balance',(sigma-T*sp)*da,sigma*da-T*sp*da)
r0=.001;p0=1e5;sig=.025;rf=r0*math.sqrt(1+p0*r0/(4*sig))
close('vacuum bubble radius',rf,.031638584)
close('bubble gas invariant',4*sig*rf**2,(p0+4*sig/r0)*r0**3,rtol=1e-12)
# F(R)=-3nRT lnR+8pi sigma R^2, at stationary state nRT=16pi sigma R^2/3.
nrt=16*math.pi*sig*rf**2/3
truth('vacuum bubble second derivative positive',3*nrt/rf**2+16*math.pi*sig>0)
hc=2*.072*.5/(1000*9.8*.0005)
close('inclined tube vertical rise',hc,.014693878)
close('inclined tube axial length',hc/.5,.029387755)
close('droplet split area work',4*math.pi*.072*.001**2,9.04778684e-7)
close('connected bubbles pressure difference',4*.025*(1/.001-1/.002),50)
truth('smaller bubble pressure increases on shrink',-4*.025/.001**2<0)
close('ring force',4*math.pi*.01*.072,.00904778684)
close('cylindrical pressure',.05/.001,50)
close('saddle pressure',.05*(1/.002+1/(-.002)),0)
close('contact angle',math.degrees(math.acos(.036/.072)),60)
close('adhesion work',.036+.072,.108)
close('spreading coefficient',.036-.072,-.036)
close('plate rise',2*.072/(1000*9.8*.0008),.0183673469)
fs=.8*2*math.pi*.002*.072;fp=500*math.pi*.002**2
close('bridge contact force',fs,.00072382295)
close('bridge pressure force',fp,.00628318531)
close('bridge total attraction',fs+fp,.00700700826)
t=2*.001*.04**2/(.0001*.03)
close('Washburn time',t,1.066666667)
close('Washburn volume balance',math.pi*.0001**2*(.0001*.03/(4*.001*.04)),math.pi*.0001**4*(2*.03/.0001)/(8*.001*.04),rtol=1e-12)
da=-16*math.pi*.001**2
close('coalescence area',da,-5.02654825e-5)
close('coalescence recovered work',-.03*da,1.50796447e-6)
close('coalescence heat',-300*(-.0001)*da,-1.50796447e-6)
close('coalescence energy',(.03-300*(-.0001))*da,-3.01592895e-6)
# Fourier reconstruction and energy independently evaluated in the real-space bond sum.
u=[1.,0.,-1.,0.];N=4
Q=[sum(u[n]*cmath.exp(-2j*math.pi*j*n/N)for n in range(N))/N for j in range(N)]
truth('four-mode DFT inversion',all(abs(sum(Q[j]*cmath.exp(2j*math.pi*j*n/N)for j in range(N))-u[n])<1e-12 for n in range(N)))
close('nonzero Fourier mode coefficient',Q[1].real,.5)
energy=.5*sum((u[(n+1)%N]-u[n])**2 for n in range(N))
mode_energy=N/2*sum(4*math.sin(math.pi*j/N)**2*abs(Q[j])**2 for j in range(N))
close('four-atom real-space energy',energy,2)
close('four-atom mode energy equals real-space',mode_energy,energy,rtol=1e-12)
# Branch endpoints and long-wavelength limit, stiffness scaled to K=m=a=1.
def branches(q):return 11-math.sqrt(101+20*math.cos(q)),11+math.sqrt(101+20*math.cos(q))
close('optical zero-q squared frequency',branches(0)[1],22)
close('acoustic zone-edge squared frequency',branches(math.pi)[0],2)
close('optical zone-edge squared frequency',branches(math.pi)[1],20)
close('acoustic long-wave speed squared',branches(.001)[0]/.001**2,5/11,rtol=1e-6)
for q in [.1,.8,1.5,2.9]:
 w2=branches(q)[0]
 truth('alternating dynamical determinant at '+str(q),abs((11-w2)**2-abs(10+cmath.exp(1j*q))**2)<1e-12)
gam=(.0038*16-.0062*4)/12;bd=(.0062-.0038)/12
close('electronic gamma',gam,.003)
close('Debye beta',bd,.0002)
close('Debye temperature',(12*math.pi**4*R/(5*bd))**(1/3),213.4,rtol=4e-4)
close('heat contributions crossover',math.sqrt(gam/bd),3.872983346)
close('heat at 3 K',gam*3+bd*27,.0144)
def ef(x):return x*x*math.exp(-x)/(-math.expm1(-x))**2
close('Einstein C at 100 K',3*R*ef(3),12.38,rtol=3e-4)
close('Einstein C at 300 K',3*R*ef(1),22.97,rtol=3e-4)
close('Einstein heat ratio',ef(3)/ef(1),.53903)
# Debye integral checked numerically at both low and high temperatures.
def simpson(f,lo,hi,n=4000):
 step=(hi-lo)/n
 return step/3*(f(lo)+f(hi)+sum((4 if j%2 else 2)*f(lo+j*step)for j in range(1,n)))
def db(x):return 0 if x==0 else x**4*math.exp(-x)/(-math.expm1(-x))**2
close('Debye low-T normalized coefficient',3*.02**3*simpson(db,0,50),4*math.pi**4/5*.02**3,rtol=2e-7)
close('Debye high-T classical limit',3*100**3*simpson(db,0,.01),1,rtol=1e-5)
close('representative-wave temperature',.02*10*(.30e-9)**2/kB,1303.7,rtol=4e-5)
ratio=math.exp(.1/(8.61733e-5)*(1/300-1/600))
close('vacancy attenuation ratio',ratio,6.918,rtol=1e-4)
close('vacancy low-temperature velocity',math.sqrt(.99),.99499)
close('vacancy high-temperature velocity',math.sqrt(1-.01*ratio),.96479)
close('ultrarelativistic effective degrees',16+7/8*24,37)
(HERE/'physics_checks.json').write_text(json.dumps(dict(status='passed',count=len(checks),checks=checks),ensure_ascii=False,indent=2)+'\n')
print('passed',len(checks))
