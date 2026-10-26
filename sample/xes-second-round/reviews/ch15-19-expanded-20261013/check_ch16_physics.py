from pathlib import Path
from itertools import product,combinations
import json,math
import sympy as s
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
HERE=Path(__file__).resolve().parent
checks=[]
def check(name,res):
    v=s.simplify(res)
    assert v==0,(name,v)
    checks.append(dict(name=name,method="independent symbolic derivation",passed=True))
def numeric(name,a,b,tol=1e-9):
    assert np.allclose(a,b,rtol=tol,atol=tol),(name,a,b)
    checks.append(dict(name=name,method="independent numerical or graph solution",passed=True))
def network_resistance(nodes,edges,A,B,conductance=1):
    active=[v for v in nodes if v!=B];idx={v:i for i,v in enumerate(active)}
    L=lil_matrix((len(active),len(active)),dtype=float);rhs=np.zeros(len(active));rhs[idx[A]]=1
    for u,v in edges:
        if u!=B:L[idx[u],idx[u]]+=conductance
        if v!=B:L[idx[v],idx[v]]+=conductance
        if u!=B and v!=B:
            L[idx[u],idx[v]]-=conductance;L[idx[v],idx[u]]-=conductance
    return float(spsolve(L.tocsr(),rhs)[idx[A]])
ne,e,m,tau,T,kb,EF=s.symbols("n e m tau T kb EF",positive=True)
numeric("aluminium number density",3*2700/.027*6.02214076e23,1.806642228e29)
numeric("aluminium drift",5000/(1.806642228e29*1.602176634e-19),1.7273782760437e-7)
numeric("aluminium mean classical thermal speed",math.sqrt(8*1.380649e-23*300/(math.pi*9.1093837139e-31)),107603.854296491)
numeric("aluminium heat density",2.8e-8*5000**2,.7)
numeric("stopped-coil q/m from integrated emf",500*.25*300/(28*1e-8),1.3392857142857143e11)
sig=ne*e*e*tau/m
Kclass=ne*(3*kb*T/m)*tau*(s.Rational(3,2)*kb)/3
check("classical Lorenz ratio",Kclass/(sig*T)-s.Rational(3,2)*(kb/e)**2)
Kfermi=ne*(2*EF/m)*tau*(s.pi**2*kb**2*T/(2*EF))/3
check("Fermi Lorenz ratio",Kfermi/(sig*T)-s.pi**2*(kb/e)**2/3)
w,wc=s.symbols("w wc",real=True);gamma=1/tau-s.I*w
sigma=sig/tau/(gamma**2+wc**2)*s.Matrix([[gamma,-wc],[wc,gamma]])
rho=m/(ne*e*e)*s.Matrix([[gamma,wc],[-wc,gamma]])
for i in range(2):
    for j in range(2):check(f"AC Hall tensor inverse {i},{j}",(sigma*rho)[i,j]-int(i==j))
check("single-carrier longitudinal magnetoresistance absent",s.diff(rho[0,0],wc))
eps1,eps2,sig1,sig2,Q,a,r,t=s.symbols("eps1 eps2 sig1 sig2 Q a r t",positive=True)
Qv=Q*s.exp(-sig2*t/eps2);Qt=Q*s.exp(-sig1*t/eps1);Qs=Qt-Qv
E2=Qv*r/(4*s.pi*eps2*a**3);E1=Qt/(4*s.pi*eps1*r**2)
check("dielectric sphere interface Gauss",eps1*E1.subs(r,a)-eps2*E2.subs(r,a)-Qs/(4*s.pi*a*a))
check("dielectric sphere interface continuity",s.diff(Qs,t)-4*s.pi*a*a*(sig2*E2.subs(r,a)-sig1*E1.subs(r,a)))
check("dielectric sphere volume continuity",s.diff(3*Qv/(4*s.pi*a**3),t)+sig2/eps2*(3*Qv/(4*s.pi*a**3)))
check("dielectric sphere exterior free density",s.diff(r*r*E1,r))
sig0,aa,R,E0,eps=s.symbols("sig0 aa R E0 eps",positive=True)
sig_r=sig0+aa*(r-R)**2
E=-sig0*E0*R*R/(r*r*sig_r)
check("atmosphere volume free charge",eps*s.diff(r*r*E,r)/r**2-
      eps*sig0*E0*R*R*2*aa*(r-R)/(r*r*sig_r**2))
check("atmosphere stationary current",s.diff(r*r*sig_r*E,r))
numeric("atmosphere 99 percent decay seconds",8.8541878128e-12/3e-14*math.log(100),1359.1680578881892,1e-8)
R1,R2,R3,R4,Z=s.symbols("R1 R2 R3 R4 Z",positive=True)
vx,vy=s.symbols("vx vy")
sol=s.solve([(vx-1)/R1+vx/R2+(vx-vy)/Z,(vy-1)/R3+vy/R4+(vy-vx)/Z],(vx,vy))
input_current=(1-sol[vx])/R1+(1-sol[vy])/R3
Req=s.factor(1/input_current)
parallel=lambda x,y:x*y/(x+y)
R0=parallel(R1,R3)+parallel(R2,R4)
Ri=parallel(R1+R2,R3+R4)
Rstar=parallel(R1+R3,R2+R4)
check("variable bridge entire resistance function",Req-(Ri*Z+R0*Rstar)/(Z+Rstar))
check("Rayleigh derivative on bridge",s.diff(Req,Z)-(((sol[vx]-sol[vy])/Z)/input_current)**2)
check("zero-current balanced bridge independent of bridge resistor",Req.subs({R3:R1,R4:R2})-(R1+R2)/2)
numeric_sol={R1:10,R2:100,R3:20,R4:300,Z:100}
X=s.Rational(3,2)*sol[vx].subs(numeric_sol)
Y=s.Rational(3,2)*sol[vy].subs(numeric_sol)
check("numerical bridge current", (Y-X)/100-s.Rational(1,3000))
J1,J2,J3=s.symbols("J1 J2 J3")
mesh=s.solve([130*J1-100*J2-20*J3,-100*J1+500*J2-300*J3,
              -20*J1-300*J2+320*J3-s.Rational(3,2)],(J1,J2,J3))
check("independent mesh bridge current",mesh[J2]-mesh[J1]-s.Rational(1,3000))
currents=[(s.Rational(3,2)-X)/10,X/100,(s.Rational(3,2)-Y)/20,Y/300,(Y-X)/100]
check("numerical bridge all-edge dissipation",sum(i*i*rr for i,rr in zip(currents,[10,100,20,300,100]))-s.Rational(11,400))
u1,u2,u3,x,y,z=s.symbols("u1 u2 u3 x y z")
weighted=s.solve([4*x-2*y-u1,-2*x+5*y-2*z-u2,4*z-2*y-u3],(x,y,z))
check("three-input weighted output",weighted[x]-u1/3-u2/6-u3/12)
g1,g2,g3,v1,v2,v3=s.symbols("g1 g2 g3 v1 v2 v3")
Gsum=g1+g2+g3;V0=(g1*v1+g2*v2+g3*v3)/Gsum
check("star-mesh first terminal current",g1*(v1-V0)-g1*g2/Gsum*(v1-v2)-g1*g3/Gsum*(v1-v3))
check("star-mesh second terminal current",g2*(v2-V0)-g2*g1/Gsum*(v2-v1)-g2*g3/Gsum*(v2-v3))
# Hypercube Fourier result compared to direct graph solves for three dimensions.
for N in [2,3,4,5]:
    nodes=list(product([0,1],repeat=N))
    edges=[(u,v) for i,u in enumerate(nodes) for v in nodes[i+1:] if sum(a!=b for a,b in zip(u,v))==1]
    assert len(edges)==N*2**(N-1)
    for distance in range(1,N+1):
        A=(0,)*N;B=(1,)*distance+(0,)*(N-distance)
        actual=network_resistance(nodes,edges,A,B)
        total=s.Rational(0)
        for size in range(1,N+1):
            for odd in range(1,size+1,2):
                total+=s.binomial(distance,odd)*s.binomial(N-distance,size-odd)/size
        expected=total/2**(N-1)
        numeric(f"hypercube direct graph N={N}, k={distance}",actual,float(expected))
# Circular ladder includes all distinct edges and the one-cell offset.
for N in [3,4,5,8,12]:
    nodes=list(product([0,1],range(N)));edges=[]
    for layer in [0,1]:
        for j in range(N):edges.append(((layer,j),(layer,(j+1)%N)))
    edges += [((0,j),(1,j)) for j in range(N)]
    direct=network_resistance(nodes,edges,(0,0),(1,1))
    expected=math.sqrt(3)/2/math.tanh(N*math.acosh(2)/2)-1/(2*N)
    numeric(f"circular ladder direct graph N={N}",direct,expected)
# The self-similar wire network is constructed independently on an integer grid.
G,H=s.symbols("G H",positive=True)
p=2*G*(G+H)/(2*G+H);q=(G+H)**2/(2*G+H)
lam=lambda c:6*p*(p+2*q)*(1-c)/(p*p+2*p*(q+1)+2*q*(1-c))
check("fractal fixed mode pi/2",(lam(0)-2*(G+H)).subs({G:s.Rational(7,6),H:s.Rational(7,30)}))
check("fractal fixed mode pi",(lam(-1)-4*G).subs({G:s.Rational(7,6),H:s.Rational(7,30)}))
gv,hv=1.,0.
finite=[]
for depth in range(5):
    M=3**depth;edge_set=set()
    def wire_square(x,y,L,level):
        for j in range(L):
            for edge in [((x+j,y),(x+j+1,y)),((x+j,y+L),(x+j+1,y+L)),
                         ((x,y+j),(x,y+j+1)),((x+L,y+j),(x+L,y+j+1))]:
                edge_set.add(tuple(sorted(edge)))
        if level:
            z=L//3
            for dx,dy in [(0,0),(L-z,0),(0,L-z),(L-z,L-z)]:
                wire_square(x+dx,y+dy,z,level-1)
    wire_square(0,0,M,depth)
    nodes=sorted(set(v for edge in edge_set for v in edge))
    direct=network_resistance(nodes,sorted(edge_set),(0,0),(M,0),M)
    expected=1/(2*(gv+hv))+1/(4*gv)
    numeric(f"fractal explicit wires versus reduced model level={depth}",direct,expected)
    finite.append(dict(level=depth,nodes=len(nodes),edges=len(edge_set),R_adjacent_over_R=direct))
    pv=2*gv*(gv+hv)/(2*gv+hv);qv=(gv+hv)**2/(2*gv+hv)
    l1=6*pv*(pv+2*qv)/(pv*pv+2*pv*(qv+1)+2*qv)
    l2=12*pv*(pv+2*qv)/(pv*pv+2*pv*(qv+1)+4*qv)
    gv,hv=l2/4,l1/2-l2/4
assert all(finite[i+1]["R_adjacent_over_R"]<finite[i]["R_adjacent_over_R"] for i in range(4))
assert finite[-1]["R_adjacent_over_R"]>4/7
for _ in range(100):
    pv=2*gv*(gv+hv)/(2*gv+hv);qv=(gv+hv)**2/(2*gv+hv)
    l1=6*pv*(pv+2*qv)/(pv*pv+2*pv*(qv+1)+2*qv)
    l2=12*pv*(pv+2*qv)/(pv*pv+2*pv*(qv+1)+4*qv)
    gv,hv=l2/4,l1/2-l2/4
numeric("fractal reduced limit after explicit finite graph checks",1/(2*(gv+hv))+1/(4*gv),4/7)
# Full rhombic and magic-cube graphs.
corners=list(product([-1,1],repeat=3))
faces=[tuple(sign if j==i else 0 for j in range(3)) for i in range(3) for sign in [-1,1]]
center=(0,0,0)
edges=[(f,v) for f in faces for v in corners if any(f[i]!=0 and f[i]==v[i] for i in range(3))]
edges += [(center,v) for v in corners]
assert len(edges)==32
numeric("rhombic-plus-center full 15-node graph",network_resistance(corners+faces+[center],edges,(-1,-1,-1),(1,1,1)),5/8)
nodes=[v for v in product(range(4),repeat=3) if any(k in [0,3] for k in v)]
edges=[(u,v) for i,u in enumerate(nodes) for v in nodes[i+1:] if sum(abs(u[j]-v[j]) for j in range(3))==1]
assert len(nodes)==56 and len(edges)==108
numeric("surface cube full 56-node graph",network_resistance(nodes,edges,(0,0,0),(3,3,3)),847/690)
aa,bb,cc,dd,ee,ff,gg=s.symbols("aa bb cc dd ee ff gg")
reduced=s.solve([4*aa-1-bb-2*dd,4*bb-aa-cc-2*ee,3*cc-bb-2*ff,
                2*dd-aa-ee,4*ee-dd-gg-bb-ff,5*ff-cc-ee+gg-2,
                2*gg-ee-1+ff],(aa,bb,cc,dd,ee,ff,gg))
check("surface cube independent symmetry reduction",1/(3*(1-reduced[aa]))-s.Rational(847,690))
result=dict(status="passed",count=len(checks),checks=checks,fractal_finite_networks=finite,
            limits="Selected independent physics and network checks; source and visual review remain separate.")
(HERE/"ch16_physics_checks.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(f"Chapter 16: {len(checks)} independent checks passed")
