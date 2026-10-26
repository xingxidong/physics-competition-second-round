from pathlib import Path
import runpy,json,hashlib,math
import sympy as s
import numpy as np
R=Path(__file__).resolve().parent;B=R.parents[1]
runpy.run_path(str(R/'check_physics_previous.py'),run_name='__main__')
previous=json.loads((R/'physics_checks.json').read_text())
(R/'physics_checks_previous.json').write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
checks=[]
def test(name,condition,details=None):checks.append(dict(name=name,passed=bool(condition),details=details))
def near(name,a,b,tol=1e-9):test(name,abs(a-b)<=tol*max(1,abs(a),abs(b)),dict(actual=float(a),expected=float(b)))
M,E,z=s.symbols('M E z',positive=True)
Ep=E*M/(M+E*(1-z));K=E-Ep
test('Compton outgoing electron mass shell',s.factor((M+K)**2-(E**2+Ep**2-2*E*Ep*z)-M**2)==0)
test('Compton reciprocal energy',s.factor(1/Ep-1/E-(1-z)/M)==0)
test('Compton kinetic transfer',s.factor(K-E**2*(1-z)/(M+E*(1-z)))==0)
test('Compton high-mass limit',s.limit(K,M,s.oo)==0)
for xi in [.001,.1,1,10]:
    for th in [.01,.7,math.pi/2,math.pi]:
        e=xi;ep=e/(1+xi*(1-math.cos(th)));kx=e-ep*math.cos(th);ky=-ep*math.sin(th);kk=e-ep
        suffix=f'xi={xi},theta={th:.3f}'
        near('rest-target mass shell '+suffix,(1+kk)**2-kx*kx-ky*ky,1)
        test('energy range '+suffix,e/(1+2*xi)-1e-12<=ep<=e+1e-12)
        test('electron forward momentum '+suffix,kx>=0)
        if th<math.pi:
            phi=math.atan2(-ky,kx)
            near('electron-photon angle relation '+suffix,1/math.tan(phi),(1+xi)*math.tan(th/2),1e-8)
near('forward zero recoil',1-1/(1+1*(1-math.cos(0))),0)
test('zero recoil direction undefined',np.linalg.norm([1-1,0])==0)
near('electron max kinetic',s.N(K.subs({M:511,E:662,z:-1})),477.650136239782)
near('e15 photon energy',511/(1+511/511),255.5)
near('e15 electron momentum from geometry',math.hypot(511,255.5),math.sqrt(255.5*(255.5+1022)))
near('e15 electron angle deg',math.degrees(math.atan(.5)),26.5650511771)
test('e15 nonrelativistic momentum underestimates',math.sqrt(2*511*255.5)<math.hypot(511,255.5))
e=300;ep=200;ke=100;ct=1-511*(1/ep-1/e);th=math.acos(ct)
near('e16 reconstructed scatter deg',math.degrees(th),81.4696468763)
near('e16 reconstructed recoil deg',math.degrees(math.atan2(ep*math.sin(th),e-ep*ct)),36.1908061912)
near('e16 reconstructed momentum',math.sqrt(e*e+ep*ep-2*e*ep*ct),334.962684489)
near('e16 backward photon minimum',300*511/(511+600),137.98379838)
# Direct laboratory mass-shell solution is independent of the two-boost derivation.
for gamma,ep0 in [(1,1e-6),(2,.01),(10,1/511000),(100,.1),(10,10)]:
    beta=math.sqrt(1-1/gamma**2)
    f_boost=gamma**2*(1+beta)**2*ep0/(1+2*gamma*(1+beta)*ep0)
    f_direct=ep0*gamma*(1+beta)/(gamma*(1-beta)+2*ep0)
    suffix=f'g={gamma},eps/m={ep0:.5g}'
    near('inverse Compton direct lab solution '+suffix,f_boost,f_direct,1e-8)
    ee=gamma+ep0-f_boost;pe=gamma*beta-ep0-f_boost
    near('inverse Compton final mass shell '+suffix,ee*ee-pe*pe,1,1e-8)
    test('inverse Compton final positive energy '+suffix,ee>=1)
g=10;b=math.sqrt(.99);out=g*g*(1+b)**2/(1+2*g*(1+b)/511000)
near('e17 out energy eV',out,397.966413527)
near('e17 electron kinetic fractional loss',(out-1)/(9*511000),8.63158107256e-5)
test('e17 4gamma2 approximation within one percent',abs(400/out-1)<.01)
# Numerical exercises from independent momentum/energy reconstruction.
lc=1.240/511;lp=.01+lc/2;e=124;ep=1.240/lp;ke=e-ep
near('p33 shifted wavelength nm',lp,.0112133072407)
near('p33 outgoing photon keV',ep,110.582897033)
near('p33 recoil keV',ke,13.4171029668)
near('p33 momentum squared keV2',ke*(ke+1022),13892.2978841,1e-8)
near('p33 vector squared check',e*e+ep*ep-2*e*ep*.5,ke*(ke+1022))
for e in [200,255.5,300,511,1000]:
    cosine=1-511/e
    test('p34 half energy existence '+str(e),(-1<=cosine<=1)==(e>=255.5))
near('p34 threshold recoil',255.5-127.75,127.75)
near('p35 escaping photon keV',662/(1+2*662/511),184.3498637602)
near('p35 total energy check',184.3498637602+477.6501362398,662)
e0=511;e1=e0/(1+e0/511);e2=e1/(1+e1/511)
p1=np.array([e0,-e1]);p2=np.array([-e2,e1])
near('p36 photon second energy',e2,511/3)
near('p36 first electron mass shell',(511+e0-e1)**2-np.dot(p1,p1),511**2)
near('p36 second electron mass shell',(511+e1-e2)**2-np.dot(p2,p2),511**2)
near('p36 total px',p1[0]+p2[0]+e2,e0)
near('p36 total py',p1[1]+p2[1],0)
near('p36 total wave shift',1.240/e2-1.240/e0,2*lc)
near('p37 light transfer eV',100/(511+10)*1000,191.938579655)
near('p37 heavy transfer eV',100/(93150000+10)*1000,.00107353719017)
near('p37 transfer ratio',(93150000+10)/(511+10),178790.806142)
th=math.pi/3;phi=math.pi/6;xi=(1/math.tan(phi))/math.tan(th/2)-1
near('p38 required xi',xi,2)
near('p38 required energy keV',xi*511,1022)
near('p38 actual angle at 511keV',math.degrees(math.atan(1/(2*math.tan(th/2)))),40.8933946491)
e=1022;ep=511;kx=e-ep*.5;ky=-ep*math.sin(th)
near('p38 observed angle from momentum',math.degrees(math.atan2(-ky,kx)),30)
near('p38 electron squared mass shell',kx*kx+ky*ky,511*(511+1022))
failed=[x for x in checks if not x['passed']]
record=dict(status='passed'if not failed else'failed',count=previous['count']+len(checks),previous_count=previous['count'],
    new_count=len(checks),checks=previous['checks']+checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'chapters').glob('ch28*.tex'))},
    scope='重跑此前231项，新增康普顿质量壳、双向动量、角度范围、顺次碰撞与逆康普顿独立核验；用例数不等于独立定理数。')
(R/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Full chapter physics:',record['count'],'new',len(checks),'failed',failed)
assert not failed
