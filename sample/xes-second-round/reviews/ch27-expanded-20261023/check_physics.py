"""Independent invariant, conservation, integration and numerical checks (c=1 unless stated)."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from scipy.integrate import quad
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def test(name,condition,detail=None):
    assert condition,name
    checks.append(dict(name=name,status='passed',detail=detail))
def close(a,b,rtol=2e-10,atol=2e-11):return np.allclose(a,b,rtol=rtol,atol=atol)
def dot(a,b):return a[0]*b[0]-np.dot(a[1:],b[1:])
def boost(P,b):
    g=1/math.sqrt(1-b*b);e,x,y,z=P
    return np.array([g*(e-b*x),g*(x-b*e),y,z])
def vel(U,b):return boost(U,b)[1:]/boost(U,b)[0]
for b in [.2,.6,.8,-.7]:
    U=np.array([1.7,.9,.4,.3]);V=boost(U,b)
    test(f'boost metric and inverse beta {b}',close(dot(U,U),dot(V,V))and close(boost(V,-b),U))
    n=np.array([.4,math.sqrt(.75),.3]);n=n/np.linalg.norm(n);K=np.r_[1.,n]
    test(f'null wave and phase beta {b}',close(dot(boost(K,b),boost(K,b)),0)and close(dot(K,U),dot(boost(K,b),V)))
for b,w in [(.8,np.array([0.,.6,0.])),(.6,np.array([.2,.7,.3])),(-.5,np.array([.6,-.2,.4]))]:
    g=1/math.sqrt(1-np.dot(w,w));P=np.r_[g,g*w];Q=boost(P,b)
    u=Q[1:]/Q[0]
    test(f'velocity and gamma {b} {w.tolist()}',np.dot(u,u)<1 and close(Q[0],1/math.sqrt(1-np.dot(u,u))))
test('event example interval',close(900**2-600**2,(300*math.sqrt(5))**2))
test('event example reverse order',close(5/3*(2-.8*3),-2/3))
test('rod event table',(close(1.25*240,300)and close(-1.25*.6*240/300,-.6)))
test('transverse projectile',close((.8**2+.36**2),1-(12/25)**2))
test('mirror maintained speed work',close(1-.25,.6*(1+.25)))
test('constant force proper-time integral',close(quad(lambda t:1/math.sqrt(1+t*t),0,math.sqrt(3))[0],math.log(2+math.sqrt(3))))
test('constant force work and mass shell',close(2**2-(math.sqrt(3))**2,1)and close(math.sqrt(1+3)-1,1))
test('inelastic energy momentum mass',close(4**2-8,(2*math.sqrt(2))**2))
test('radiative decay endpoint conservation',close((2.5-1.5)**2-(1.5-1.5)**2,1))
test('three-particle threshold',close((2.15**2-4)/2,.31125)and close(2.31125/2.15,1.075))
test('Compton electron mass shell',close(1.5**2-(1+.25),1))
test('dust charge and power',close(1.25*.8,1)and close(1.25*.6,.75))
test('lifetime distribution frames',close(600/(.8*300)/(5/3),360/(.8*300)))
for b in [.1,.6,.95]:
    t=1/(1-b);r=t
    test(f'radar reflection beta {b}',close(r,1+b*t)and close(2*t-t,r))
    n=1.5;up=(1/n+b)/(1+b/n);um=(-1/n+b)/(1-b/n)
    test(f'Fizeau exact velocities beta {b}',abs(up)<1 and abs(um)<1)
test('two photon vector sum',close(np.dot([2.5,math.sqrt(3)/2],[2.5,math.sqrt(3)/2]),7))
test('two photon inverse decay',close(10**2-8**2,36))
test('magnetic radius gamma2',close((math.sqrt(3)/math.sqrt(2))**2,1.5))
for theta in [.2,1.2,2.6]:
    b=.6;g=1.25;d=g*(1-b*math.cos(theta));co=(math.cos(theta)-b)/(1-b*math.cos(theta));si=math.sin(theta)/d
    test(f'aberration unit vector theta {theta}',close(co*co+si*si,1))
    # Transform both phase planes and compare thickness with phase gradient.
    K=boost(np.array([1,math.cos(theta),math.sin(theta),0]),b)
    test(f'pulse slab thickness theta {theta}',close(np.linalg.norm(K[1:]),d)and close(K[0],d))
    rod=np.array([g*(math.cos(theta)-b),math.sin(theta)]);rod=rod/np.linalg.norm(rod)
    test(f'telescope axis ray agreement theta {theta}',close(rod,[co,si]))
for b in [.2,.6,.9]:
    g=1/math.sqrt(1-b*b)
    emitted=quad(lambda q:1/(g**4*(1-b*q)**3),-1,1)[0]/2
    stars=quad(lambda q:1/(g*g*(1-b*q)**2),-1,1)[0]/2
    geom=quad(lambda q:g/(g*g*q*q+1-q*q)**1.5,-1,1)[0]/2
    test(f'emission and two star density normalizations beta {b}',close([emitted,stars,geom],[1,1,1]))
for a,L in [(1.,.01),(.4,1.),(2.,.8)]:
    transit=quad(lambda x:1/(1+a*x),0,L)[0]
    test(f'Born rigid light transit {a},{L}',close(transit,math.log(1+a*L)/a))
for b in [.3,.8]:
    g=1/math.sqrt(1-b*b);E=g;mom=g*b;D=2.;Bfield=2*mom/D;tE=mom;L=g-1;tB=math.pi*D/(2*b)
    test(f'beam region charge sum beta {b}',close(-(tE-b*L)-(tE+b*L)-tB,-2*tE-tB))
    for wx,wy in [(.1,.2),(-.3,.4),(.6,-.3)]:
        gw=1/math.sqrt(1-wx*wx-wy*wy);P=np.array([gw,gw*wx,gw*wy,0.]);
        # Direct differential Lorentz transform of dP/dt, independent of field transform.
        dP=np.array([0.,wy*Bfield,-wx*Bfield,0.]);Q=boost(P,b);u=Q[1:]/Q[0]
        force=boost(dP,b)[1:]/(g*(1-b*wx))
        expected=np.cross(u,[0,0,g*Bfield])+[0,-g*b*Bfield,0]
        test(f'beam magnetic force inference {b},{wx},{wy}',close(force,expected))
c=3e8;e=1.602e-19;eps=8.854e-12;m=.5110e6*e/c**2
re=e*e/(4*math.pi*eps*m*c*c);ah=5.292e-11;collapse=ah**3/(4*re**2*c)
test('hydrogen collapse integrated',1.55e-11<collapse<1.57e-11,collapse)
g=3500/.5110;u=c*math.sqrt(1-1/g**2);r=m*c*math.sqrt(g*g-1)/(e*1.27)
power=e*e*g**4*(u*u/r)**2/(6*math.pi*eps*c**3);energy=power*2*math.pi*r/u;port=.3/e*energy/20
test('synchrotron ring power with bending duty factor',close(port,21673.9714706164,rtol=1e-10),dict(gamma=g,radius_m=r,per_port_W=port,loss_eV=energy/e))
test('synchrotron observed duration asymptotic',close(2*r/c*((1/g)/(u/c)-math.sin(1/g)),4*r/(3*c*g**3),rtol=2e-7,atol=0))
for b1,b2 in [(.6,.5),(.8,.6)]:
    g1=1/math.sqrt(1-b1*b1);slope=-g1*b1*b2
    X=np.array([0.,1.,slope,0.]);mid=boost(X,b1)
    test(f'orthogonal boosts physical rod {b1},{b2}',close(mid[2]-b2*mid[0],0))
for gap,gap2,M in [(1.,1.01,1000.),(.1,.1,100.)]:
    emit=gap*(2*M+gap)/(2*(M+gap));absorb=gap2+gap2*gap2/(2*M)
    ratio=absorb/emit;b=(ratio*ratio-1)/(ratio*ratio+1)
    test(f'nuclear emission absorption shells {gap},{gap2}',close((M+gap-emit)**2-emit**2,M*M)and close((M+absorb)**2-absorb**2,(M+gap2)**2))
    test(f'resonance approaching Doppler {gap},{gap2}',close(emit*math.sqrt((1+b)/(1-b)),absorb))
for theta in [0.,.5,1.2,2.8,math.pi]:
    energy=3/(2*(2-math.cos(theta)));k=energy*np.array([math.cos(theta),math.sin(theta),0.]);other=np.array([1.,0,0])-k
    test(f'light-light outgoing shells theta {theta}',close(np.linalg.norm(k)+np.linalg.norm(other),2)and close((k[0]-.5)**2+(k[1]**2+k[2]**2)/.75,1))
for b,theta in [(.3,.4),(.8,1.2),(.95,.7),(.6,math.pi/2)]:
    r=1/(1+math.cos(theta));dt=1e-5
    dr_dth=math.sin(theta)/(1+math.cos(theta))**2
    test(f'pursuit differential trajectory {b},{theta}',close(dr_dth*(-b*math.sin(theta)/r),b*(math.cos(theta)-1)))
    d=math.sqrt(1-b*b*math.sin(theta)**2);t=r/(d-b*math.cos(theta));n=np.array([r*math.cos(theta)+b*t,r*math.sin(theta)])/t
    freq=(1-b*n[0])/(1-b*np.dot(n,[math.cos(theta),math.sin(theta)]))
    answer=d*(d-b*math.cos(theta))/(1-b*d)
    test(f'pursuit intercept and frequency {b},{theta}',close(np.dot(n,n),1)and close(freq,answer))
for gamma in [1.2,2.,4.]:
    b=math.sqrt(1-1/gamma**2)
    for th in [.2,.9,2.2,4.5]:
        K=np.array([-gamma*math.sin(th),math.cos(th)/gamma]);sig=-gamma*b*math.sin(th);normal=np.array([math.cos(th),math.sin(th)])
        rel=K-sig*np.array([b,0.]);jump=K+b*math.cos(th)*np.array([0,gamma*b])
        test(f'elliptic sheet current and Maxwell jump {gamma},{th}',close(rel,np.array([-math.sin(th),math.cos(th)])/gamma)and close(jump,gamma*np.array([-math.sin(th),math.cos(th)]))and close(np.dot(K,normal),sig*b*normal[0]))
for q in [.001,.1,1.]:
    M=lambda n:n*(1+q)if n>=2 else 1.
    eta=0.;E=20*(1+q);P=0.
    for n in range(20,1,-1):
        C=(M(n)**2+M(n-1)**2-1)/(2*M(n)*M(n-1));chi=math.acosh(C)
        daughter=boost(np.array([M(n-1)*math.cosh(chi),M(n-1)*math.sinh(chi),0,0]),-math.tanh(eta))
        emitted=np.array([E,P,0,0])-daughter
        test(f'fission daughter emitted mass shells q={q} n={n}',close(dot(emitted,emitted),1,rtol=1e-8)and emitted[0]>0)
        eta+=chi;E,P=daughter[:2]
    test(f'fission maximum rapidity and total release q={q}',close(P/E,math.tanh(eta))and close(M(20)-20,20*q))
mt,mp,mn,me=1777.,938.2,939.6,.5110
En=((mt+mp)**2-mn*mn)/(2*mn);Et=mt*(En+mn)/(mt+mp);pt=mt*En/(mt+mp);b=pt*math.cos(math.pi/6);C=(mt*mt+me*me)/2
Ee=(Et*C+b*math.sqrt(C*C-me*me*(Et*Et-b*b)))/(Et*Et-b*b);pe=math.sqrt(Ee*Ee-me*me)
Q=np.array([Et-Ee,pt-pe*math.cos(math.pi/6),-pe*math.sin(math.pi/6),0])
test('tau production threshold and decay endpoint',close((En+mn)**2-En**2,(mt+mp)**2)and close(dot(Q,Q),0,atol=1e-7)and Q[0]>0,dict(threshold_MeV=En,electron_endpoint_MeV=Ee))
for a,b in [(1.,1.),(2.,1.),(3.,.6)]:
    speed=lambda z:math.sqrt((a*math.sin(z))**2+(b*math.cos(z))**2)
    per=quad(speed,0,2*math.pi)[0]
    for amp in [0.,.4]:
        ps=lambda z:1+amp*math.cos(z)
        i1=quad(lambda z:speed(z)/ps(z),0,2*math.pi)[0];i2=quad(lambda z:speed(z)*ps(z),0,2*math.pi)[0]
        test(f'closed-clock Cauchy isoperimetry {a},{b},{amp}',i1*i2>=per*per-1e-9 and per*per>=4*math.pi*(math.pi*a*b)-1e-9)
test('two-photon threshold numerical',close(.5110e6**2,2.61121e11))
for ratio in [1.,.8,.2]:
    eta=math.log(1/ratio);Er=ratio*math.cosh(eta);Pr=ratio*math.sinh(eta);Eg=(1-ratio*ratio)/2
    test(f'photon rocket complete-system conservation mass ratio {ratio}',close(Er+Eg,1)and close(Pr,Eg))
for b,photon in [(0.,.3),(.6,.2),(.9,1.4)]:
    g=1/math.sqrt(1-b*b);p=g*b;back=photon*(g-p)/(g+p+2*photon);Ef=g+photon-back;pf=p+photon+back
    test(f'finite mirror exact mass shell {b},{photon}',back>0 and close(Ef*Ef-pf*pf,1))
for v,w in [(.6,.2),(.6,.6),(.6,-.4),(.1,.8)]:
    g=1/math.sqrt(1-w*w);vp=(v-w)/(1-v*w);Bfield=2.
    direct=-v*Bfield/(g*(1-v*w));via_fields=-g*w*Bfield-vp*g*Bfield
    test(f'neutral wire arbitrary boost v={v} w={w}',close(direct,via_fields))
for q in [.2,.5,.8]:
    # Differentiate the plotted dog curve and check its tangent points at the rat.
    x=.5*math.log(1/q)-(1-q*q)/4;y=1-q;xr=.5*math.log(1/q)+(1-q*q)/4
    tangent=np.array([-.5/q+q/2,-1.]);toward=np.array([xr-x,1-y]);
    test(f'pursuit full-trajectory drawing q={q}',close(tangent[0]*toward[1]-tangent[1]*toward[0],0))
record=dict(status='passed',count=len(checks),checks=checks,source_tex_sha256={p.name:sha(p)for p in sorted((B/'chapters').glob('ch27*.tex'))},scope='独立不变量、守恒、积分与数值检查；不把采样替代逐段物理审读。')
(R/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Physics checks passed:',len(checks),flush=True)
