from pathlib import Path
import math,json
import sympy as s
import numpy as np
from scipy.integrate import quad_vec,solve_ivp,quad
HERE=Path(__file__).resolve().parent;checks=[]
def symbolic(name,value):
    value=s.simplify(value);assert value==0,(name,value)
    checks.append(dict(name=name,method="independent symbolic derivation",passed=True))
def numeric(name,value,expected,tol=1e-9):
    assert np.allclose(value,expected,rtol=tol,atol=tol),(name,value,expected)
    checks.append(dict(name=name,method="independent numerical integration",passed=True))
rho,kap,eps,B,a,V,g,ang=s.symbols('rho kap eps B a V g ang',positive=True)
vx,vz,om,En=s.symbols('vx vz om En',real=True)
# Eliminate induced polarization and the uniform normal field using the zero-free-charge constraint.
wmean=B*vz;w2=B**2*(vz**2+om**2*a**2/4)
Lfield=eps*V/2*(kap*En**2+2*(kap-1)*En*wmean+(kap-1)*w2)
Esol=s.solve(s.diff(Lfield,En),En)[0];Leff=s.factor(Lfield.subs(En,Esol))
symbolic("rolling zero mean displacement constraint",Esol+(kap-1)*wmean/kap)
symbolic("rolling induced electromagnetic translational inertia",s.diff(Leff,vz,2)-eps*V*B**2*(kap-1)/kap)
symbolic("rolling induced rotational inertia",s.diff(Leff,om,2)-eps*V*B**2*(kap-1)*a**2/4)
M=rho*V;dm=eps*V*B**2*(kap-1)/kap;J=M*a*a/2+eps*V*B**2*(kap-1)*a*a/4
acc=M*g*s.sin(ang)/(M+dm*s.sin(ang)**2+J/a**2)
friction=J*acc/a**2;N=M*g*s.cos(ang)-dm*acc*s.sin(ang)*s.cos(ang)
beta=eps*B*B/rho
symbolic("rolling full force/torque friction ratio",friction/N-s.tan(ang)*(2+beta*(kap-1))/(6+beta*(kap-1)))
symbolic("rolling no-field acceleration limit",acc.subs(B,0)-2*g*s.sin(ang)/3)
symbolic("rolling no-contrast acceleration limit",acc.subs(kap,1)-2*g*s.sin(ang)/3)
# Integrate the actual rod motional EMFs through each deformation and solve the instantaneous 8-node network.
labels=['A','B','C','D','E','F','G','H']
xyz=[(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]
rr=np.array(xyz,dtype=float)-.5;n=np.ones(3)/math.sqrt(3);Q=np.outer(n,n);P=np.eye(3)-Q
edges=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
Lap=np.zeros((8,8))
for i,j in edges:Lap[i,i]+=1;Lap[j,j]+=1;Lap[i,j]-=1;Lap[j,i]-=1
theta0=math.asin(math.sqrt(2/3))
def current_per_angle(theta):
    T=math.sin(theta)/math.sqrt(2/3)*P+math.cos(theta)*math.sqrt(3)*Q
    Tp=math.cos(theta)/math.sqrt(2/3)*P-math.sin(theta)*math.sqrt(3)*Q
    r=rr@T.T;dr=rr@Tp.T;emf=np.array([.5*np.cross(r[j]-r[i],dr[i]+dr[j])[2] for i,j in edges])
    rhs=np.zeros(8)
    for k,(i,j) in enumerate(edges):rhs[i]-=emf[k];rhs[j]+=emf[k]
    potentials=np.r_[np.linalg.solve(Lap[:7,:7],rhs[:7]),0.]
    return np.array([potentials[i]-potentials[j]+emf[k] for k,(i,j) in enumerate(edges)])
num={}
for tag,end,expected in [('stretch',0.,[.25]*8+[0.]*4),('compress',math.pi/2,[.25,0,0,.25,0,.25,.25,0,0,.25,0,-.25])]:
    charge,error=quad_vec(current_per_angle,theta0,end,epsabs=1e-11,epsrel=1e-11)
    numeric(f"cube actual motional-EMF network integrated through {tag}",charge,expected)
    netcurrents=[]
    for i in range(8):
        net=sum((charge[k] if i==u else -charge[k] if i==v else 0) for k,(u,v) in enumerate(edges))
        netcurrents.append(net)
        assert abs(net)<1e-11
    numeric(f"cube integral KCL in all vertices after {tag}",netcurrents,np.zeros(8))
    num[tag]=dict(charges=charge.tolist(),quadrature_error=float(error))
# Frozen flux images: exact dipole axis gradients and stability after eliminating mass.
z,aa,bb,mu,md=s.symbols('z aa bb mu md',positive=True)
F=3*mu*md**2/(2*s.pi)*(1/(16*z**4)-1/(z+aa)**4)
symbolic("frozen-grid force vanishes at cooling height",F.subs(z,aa))
omega2=-g*s.diff(F,z).subs(z,bb)/F.subs(z,bb)
symbolic("frozen-grid period eliminates unknown mass",omega2-g*(1/(4*bb**5)-4/(aa+bb)**5)/(1/(16*bb**4)-1/(aa+bb)**4))
numeric("frozen-grid upward and restoring force sample",[float(F.subs({z:1,aa:2,mu:1,md:1})),float(s.diff(F,z).subs({z:1,aa:2,mu:1,md:1}))],[3/(2*math.pi)*(1/16-1/81),3/(2*math.pi)*(-1/4+4/243)])
# Switching circuits.
t,L,R,r,E=s.symbols('t L R r E',positive=True);Rp=R*r/(R+r)
Iclose=E/Rp+(E/R-E/Rp)*s.exp(-Rp*t/L)
Iopen=E/R+(E/Rp-E/R)*s.exp(-R*t/L)
symbolic("shunt close circuit differential equation",L*s.diff(Iclose,t)+Rp*Iclose-E)
symbolic("shunt close current continuity",Iclose.subs(t,0)-E/R)
symbolic("shunt open circuit differential equation",L*s.diff(Iopen,t)+R*Iopen-E)
symbolic("shunt open current continuity",Iopen.subs(t,0)-E/Rp)
L1,L2,Mut=s.symbols('L1 L2 Mut',positive=True);S=L1+L2-2*Mut;D=L1*L2-Mut**2
ip=E/R*(1-s.exp(-R*t*S/D));i1=(L2-Mut)/S*ip;i2=(L1-Mut)/S*ip
u=L1*s.diff(i1,t)+Mut*s.diff(i2,t)
symbolic("parallel mutual equal terminal voltage",u-Mut*s.diff(i1,t)-L2*s.diff(i2,t))
symbolic("parallel mutual main-loop voltage",u+R*ip-E)
symbolic("parallel mutual difference-flux invariant",(L1-Mut)*i1-(L2-Mut)*i2)
lc,lg=s.symbols('lc lg',positive=True)
symbolic("same-direction coax inner current fraction",((L2-Mut)/S).subs({L1:lc+lg,L2:lc,Mut:lc}))
# Transfer modes checked directly against the two coupled differential equations.
C,Qc=s.symbols('C Qc',positive=True);wp=1/s.sqrt(C*(L+Mut));wm=1/s.sqrt(C*(L-Mut))
q1=Qc/2*(s.cos(wp*t)+s.cos(wm*t));q2=Qc/2*(s.cos(wp*t)-s.cos(wm*t))
symbolic("LC transfer coupled equation 1",L*s.diff(q1,t,2)+Mut*s.diff(q2,t,2)+q1/C)
symbolic("LC transfer coupled equation 2",Mut*s.diff(q1,t,2)+L*s.diff(q2,t,2)+q2/C)
for mm,nn in [(2,1),(3,2),(4,1)]:
    coupling=(mm*mm-nn*nn)/(mm*mm+nn*nn);omplus=1/math.sqrt(1+coupling);omminus=1/math.sqrt(1-coupling);T=nn*math.pi/omplus
    numeric(f"exact LC transfer phase and zero currents m={mm},n={nn}",[.5*(math.cos(omplus*T)+math.cos(omminus*T)),.5*(math.cos(omplus*T)-math.cos(omminus*T)),math.sin(omplus*T),math.sin(omminus*T)],[0,(-1)**nn,0,0])
R1,R2,R3=s.symbols('R1 R2 R3',positive=True);U0=E*R2/(R1+R2);Rparallel=R2*R3/(R2+R3)
Uinf=E*Rparallel/(R1+Rparallel);Rth=1/(1/R1+1/R2+1/R3)
Uc=Uinf+(U0-Uinf)*s.exp(-t/(C*Rth))
symbolic("RC transient entire node equation",(E-Uc)/R1-Uc/R2-Uc/R3-C*s.diff(Uc,t))
symbolic("RC initial capacitor discharge current",C*s.diff(Uc,t).subs(t,0)+U0/R3)
symbolic("RC initial voltage continuity",Uc.subs(t,0)-U0)
symbolic("RC missing-load limit",s.limit(Uc,R3,s.oo)-U0)
# Solve the coupled electromechanical equations numerically and compare terminal force balance.
k,mass,Force=s.symbols('k mass Force',positive=True)
v,cur,vdot,idot=s.symbols('v cur vdot idot',real=True)
power=s.diff(mass*v*v/2,v)*vdot+s.diff(L*cur*cur/2,cur)*idot+R*cur*cur
symbolic("sliding rod energy conservation",power.subs({vdot:(Force-k*cur)/mass,idot:(k*v-R*cur)/L})-Force*v)
ode=solve_ivp(lambda t,Y:[(1-Y[1]),(Y[0]-Y[1])],[0,45],[0,0],rtol=1e-11,atol=1e-12,max_step=.02)
numeric("sliding rod damped coupled ODE terminal values",ode.y[:,-1],[1,1],1e-8)
phi=s.symbols('phi',real=True)
diskemf=s.integrate(B*s.Symbol('w')*r,(r,0,a))
symbolic("Faraday disk distributed emf",diskemf-B*s.Symbol('w')*a*a/2)
tau=L/R;istep=E/R*(1-s.exp(-t/tau))
Wsrc=s.integrate(E*istep,(t,0,t));Wmag=L*istep**2/2;Wheat=s.integrate(R*istep**2,(t,0,t))
symbolic("RL source/field/heat energy",Wsrc-Wmag-Wheat)
T=s.symbols('T',positive=True);iT=istep.subs(t,T)
totalheat=Wheat.subs(t,T)+L*iT*iT/2
symbolic("finite voltage pulse all-time heat",totalheat-E*E/R*(T-tau*(1-s.exp(-T/tau))))
sig,kk,length=s.symbols('sig kk length',positive=True)
WB=(mu*sig*kk*a*t)**2/(2*mu)*s.pi*a*a*length
WE=s.integrate(eps/2*(mu*sig*kk*a*r/2)**2*2*s.pi*r*length,(r,0,a))
symbolic("accelerating charged shell internal induced electric energy",WE-s.pi*eps*mu**2*sig**2*kk**2*a**6*length/16)
symbolic("charged shell electric/magnetic energy ratio",WE/WB-eps*mu*a*a/(8*t*t))
result=dict(status="passed",count=len(checks),checks=checks,cube_direct_integration=num)
(HERE/'ch18_physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),"independent checks passed")
