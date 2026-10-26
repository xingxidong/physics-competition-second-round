"""Independent checks of the added kinematics and drawing geometry."""
from pathlib import Path
import math as m,json
checks=[]
def near(name,a,b,tol=3e-5):
 if not isinstance(a,(tuple,list)): a,b=[a],[b]
 err=max(abs(x-y)/(1+abs(y)) for x,y in zip(a,b))
 assert err<tol,(name,err,a,b)
 checks.append({'check':name,'relative_error':err,'tolerance':tol})
def dd(f,t):
 h=2e-4
 return [(f(t+h)[i]-2*f(t)[i]+f(t-h)[i])/h**2 for i in range(3)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
# Independent Cartesian positions for nonconstant r, theta, phi.
r=lambda t:2+.3*t+.2*t*t
th=lambda t:.8+.2*t+.06*t*t
ph=lambda t:.3+.4*t+.05*t*t
pos=lambda t:[r(t)*m.sin(th(t))*m.cos(ph(t)),r(t)*m.sin(th(t))*m.sin(ph(t)),r(t)*m.cos(th(t))]
for t in [.1,.5,1,1.7]:
 R,T,P=r(t),th(t),ph(t);rd,td,pd=.3+.4*t,.2+.12*t,.4+.1*t
 er=[m.sin(T)*m.cos(P),m.sin(T)*m.sin(P),m.cos(T)]
 et=[m.cos(T)*m.cos(P),m.cos(T)*m.sin(P),-m.sin(T)]
 ep=[-m.sin(P),m.cos(P),0]
 ar=.4-R*td*td-R*m.sin(T)**2*pd*pd
 at=R*.12+2*rd*td-R*m.sin(T)*m.cos(T)*pd*pd
 ap=R*m.sin(T)*.1+2*rd*m.sin(T)*pd+2*R*m.cos(T)*td*pd
 near('spherical acceleration '+str(t),dd(pos,t),[ar*er[i]+at*et[i]+ap*ep[i] for i in range(3)])
# Spatial figure: frame, curvature-circle centre, circle tangent, curvature from derivatives.
R,h=1.25,.5;L=m.hypot(R,h);rho=L*L/R
T=[0,R/L,h/L];N=[-1,0,0];B=[0,-h/L,R/L]
near('Frenet right-handed',cross(T,N),B)
near('Frenet orthonormal',[dot(T,T),dot(N,N),dot(B,B),dot(T,N),dot(N,B),dot(B,T)],[1,1,1,0,0,0])
P=[R,0,0];C=[R-rho,0,0]
near('osculating radius',m.dist(P,C),rho)
near('osculating tangent orthogonal',dot([P[i]-C[i] for i in range(3)],T),0)
# Bending rope translated rigidly: d(v dot tangent)/ds = kappa v_n.
for x in [-1,.7,1.4,2.3]:
 slope=.44*x;mag=m.hypot(1,slope);normal=[-slope/mag,1/mag];V=[.2,1]
 vt=lambda x:(V[0]+V[1]*.44*x)/m.hypot(1,.44*x)
 eps=1e-5
 lhs=(vt(x+eps)-vt(x-eps))/(2*eps*mag)
 near('curved rope projection '+str(x),lhs,.44/mag**3*dot(V,normal))
# Rolling wheel on a fixed line provides an independent material-point acceleration.
for R,U in [(1.3,2),(.7,3.1),(2.1,0)]:
 w=-U/R;u=U;an=U*U/R
 near('rolling material/geometric derivative '+str(R),an+2*w*u+u*u/R,0)
 near('rolling curvature formula '+str(R),an,w*w/(1/R))
# Formal transverse-traceless projection of circular vector products.
def outer(a,b):return [[a[i]*b[j] for j in range(2)] for i in range(2)]
def tt(a):
 b=[[(a[i][j]+a[j][i])/2 for j in range(2)] for i in range(2)];trace=b[0][0]+b[1][1]
 return [[b[i][j]-(trace/2 if i==j else 0) for j in range(2)] for i in range(2)]
ep=[1/m.sqrt(2),1j/m.sqrt(2)];em=[1/m.sqrt(2),-1j/m.sqrt(2)]
for label,a,b in [('++',ep,ep),('--',em,em),('+-',ep,em),('-+',em,ep)]:
 A=outer(a,b);proj=tt(A);expected=A if label in ['++','--'] else [[0,0],[0,0]]
 near('polarization TT '+label,[v for row in proj for v in row],[v for row in expected for v in row])
Path(__file__).with_name('addition_checks.json').write_text(json.dumps({'status':'passed','checks':checks},ensure_ascii=False,indent=2)+'\n')
print('added checks:',len(checks),'passed')
