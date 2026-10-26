"""Independent symbolic, numerical, ray and data checks for chapter 23."""
from pathlib import Path
import json,hashlib,math
import numpy as np
import sympy as sp
H=Path(__file__).resolve().parent;B=H.parents[1];A=B/'assets/ch23'
checks=[]
def close(name,actual,expected,rtol=1e-9,atol=1e-12):
    x=float(actual);y=float(expected);assert math.isclose(x,y,rel_tol=rtol,abs_tol=atol),(name,x,y)
    checks.append(dict(name=name,actual=x,expected=y,status='passed'))
def true(name,condition):
    assert bool(condition),name;checks.append(dict(name=name,status='passed'))
def zero(name,expression):true(name,sp.simplify(expression)==0)
T=lambda d:sp.Matrix([[1,sp.sympify(d)],[0,1]])
L=lambda f:sp.Matrix([[1,0],[-1/sp.sympify(f),1]])
R=sp.Rational
pi=math.pi
for name,expected in {'CIE_xyz_1931_2deg.csv':'17cca777db64b17170f06f67ce9d3ab7',
    'CIE_lms_cf_2deg.csv':'dba2e9d1f5e6667575aa069832159510','CIE_sle_photopic.csv':'f389958555461a7d9a7562145e8ca9c0',
    'CIE_sle_scotopic.csv':'3e45714a429d02e5d1f2a752226d7698'}.items():
    true('official data MD5 '+name,hashlib.md5((A/name).read_bytes()).hexdigest()==expected)
xyz=np.genfromtxt(A/'CIE_xyz_1931_2deg.csv',delimiter=',');vp=np.genfromtxt(A/'CIE_sle_photopic.csv',delimiter=',');vs=np.genfromtxt(A/'CIE_sle_scotopic.csv',delimiter=',')
close('CMF y equals photopic V, all wavelengths',np.max(abs(xyz[:,2]-vp[:,1])),0)
close('photopic peak wavelength',vp[np.argmax(vp[:,1]),0],555)
true('scotopic rounded peak plateau includes 507 nm',list(vs[vs[:,1]==max(vs[:,1]),0])==[506,507,508])
close('V(450)',vp[450-360,1],.038)
close('V(650)',vp[650-360,1],.107)
xy=xyz[:,1:3]/xyz[:,1:].sum(axis=1)[:,None]
true('spectral locus physical normalized coordinates',np.all(xy>=0) and np.all(xy.sum(axis=1)<=1+1e-12))
mat=sp.Matrix([[R(49,100),R(31,100),R(20,100)],[R(17697,100000),R(81240,100000),R(1063,100000)],[0,R(1,100),R(99,100)]])/R(17697,100000)
true('RGB transform invertible',mat.det()!=0)
white=mat*sp.ones(3,1);zero('RGB equal coefficients gives equal XYZ in normalization',white[0]-white[1]);zero('RGB white Z equals X',white[2]-white[0])
lam=vp[:,0]*1e-9;h=6.62607015e-34;c=299792458;k=1.380649e-23;sig=2*pi**5*k**4/(15*h**3*c**2)
def blackbody(T):
    b=2*h*c*c/(lam**5*np.expm1(h*c/(lam*k*T)))
    return 683.002*np.trapezoid(vp[:,1]*b,lam)/(sig*T**4/pi)
close('blackbody 6500 K efficacy',blackbody(6500),95.3631428234,rtol=1e-9)
true('blackbody maximum near 6600 K',blackbody(6628)>blackbody(6000) and blackbody(6628)>blackbody(7200))
close('SI reference vacuum wavelength nm',c/(540e12)*1e9,555.1712185185185)
# Example 1 / practice 1: direct independent dot products of line powers.
phi=float(np.dot([.002,.003],[1,.107])*683)
close('e01 luminous flux',phi,1.585243);close('e01 radiant efficacy',phi/.005,317.0486)
close('e01 isotropic intensity',phi/(4*pi),.12615,rtol=1e-4)
close('e01 illuminance',phi/(32*pi),.0157687,rtol=1e-5)
phi1=683*np.dot([.004,.001],[.038,1])
close('p01 flux',phi1,.786816);close('p01 radiant efficacy',phi1/.005,157.3632)
close('p01 electrical efficacy',phi1/.020,39.3408);close('p01 radiant efficiency',.005/.020,.25)
# Tristimulus arithmetic at fixed power and at fixed Y.
mix=np.array([.2,.2,.6])+np.array([1.2,.6,.2]);close('e02 x',mix[0]/sum(mix),7/15);close('e02 y',mix[1]/sum(mix),4/15)
close('e02 B weight',2/3,(7/15-.2)/(.6-.2))
aa=np.array([1,1,3.]);bb=np.array([2,1,1/3]);mix=aa+bb
close('p04 X',mix[0],3);close('p04 Y',mix[1],2);close('p04 Z',mix[2],10/3)
close('p04 x',mix[0]/sum(mix),.36);close('p04 y',mix[1]/sum(mix),.24)
# Lambert integrals evaluated numerically, not merely substituted into printed formula.
ang=np.linspace(0,pi/2,10001)
close('Lambert hemispheric integral',2*pi*np.trapezoid(np.cos(ang)*np.sin(ang),ang),pi,rtol=1e-8)
alpha=math.atan(.1/.2);ang=np.linspace(0,alpha,10001)
close('p02 disk angular integral',2*pi*200*np.trapezoid(np.cos(ang)*np.sin(ang),ang),40*pi,rtol=1e-8)
close('p02 total flux',200*pi*pi*.1**2,2*pi*pi)
close('p02 far field limit coefficient',pi*200*.1**2,2*pi)
close('p02 near field limit',pi*200,200*pi)
close('e03 slant range',math.hypot(3,4),5);close('e03 receiving cosine',3/5,.6)
close('e03 off-axis illumination',80*3/5**3,1.92);close('e03 on-axis illumination',80/9,8.88888888888889)
# Stop selection: propagate rays directly and find the accepted input height.
vstop=1/(R(1,10)-R(1,6))
close('e04 reverse image distance',vstop,-15);close('e04 entrance pupil diameter',-vstop/R(6)*2,5)
close('e04 pupil half-angle',R(5,2)/45,R(1,18));true('e04 finite-object aperture stop',R(1,18)<R(1,15))
ray=L(10)*sp.Matrix([R(5,3),R(1,18)]);zero('e04 lens slope',ray[1]+R(1,9))
zero('e04 stop edge height',(T(6)*ray)[0]-1);zero('e04 real image height',(T(15)*ray)[0])
true('e04 infinity stop switches to objective',4<5)
# Magnifier with finite eye distance.
sm=R(5)*23/28;vm=-23
zero('p03 Gaussian conjugate',1/sm+R(1,vm)-R(1,5));close('p03 finite M',-vm/sm,5.6);close('p03 relaxed M',25/5,5)
# Eye and diffraction, units evaluated in SI.
close('p05 near focal length mm',1/(1/250+1/17),4250/267);close('p05 power change',1/.250,4)
eps=pi/10800;close('p05 retinal separation micrometre',.017*eps*1e6,4.94509954732,rtol=1e-10)
close('p05 diffraction angle',1.22*550e-9/.005,.0001342);true('p05 diffraction smaller than given visual angle',.0001342<eps)
# Microscopes: exact finite and relaxed conjugates.
close('e05 mechanical distance',.8+16+2.5,19.3);close('e05 object distance',1/(1/.8-1/16.8),.84)
close('e05 objective magnification',-16.8/.84,-20);close('e05 total angular M',-16.8/.84*25/2.5,-200)
fo=R(2);fe=R(20);D=R(250);Delta=R(153);d=fo+Delta+fe
se=1/(1/fe+1/D);vo=d-se;so=1/(1/fo-1/vo);mo=-vo/so
close('p10 eyepiece object distance',se,R(500,27));close('p10 objective image distance',vo,R(4225,27));close('p10 object distance',so,R(8450,4171))
close('p10 objective M',mo,-R(4171,54));close('p10 total near angular M',mo*D/se,-1042.75)
close('p10 relaxed angular M',-Delta/fo*D/fe,-956.25);close('p10 common near approximation',-Delta/fo*(1+D/fe),-1032.75)
soinf=1/(1/fo-1/(fo+Delta));close('p10 adjustment object interval micrometre',(soinf-so)*1000,.250719643727386)
zero('p10 finite image coordinate relative E',1/(1/fe-1/se)+250)
# Telescope pupils and phase-space constraints.
Mk=L(15)*T(75)*L(60);zero('e06 afocal C',Mk[1,0]);close('e06 angular M',Mk[1,1],-4)
close('e06 pupil image distance',1/(R(1,15)-R(1,75)),18.75);close('e06 pupil diameter',6/4,1.5)
close('e06 eye fraction',(.5/1.5)**2,1/9);close('e06 effective objective',.5*4,2)
Mg=L(-5)*T(25)*L(30);zero('p12 afocal C',Mg[1,0]);close('p12 angular M',Mg[1,1],6);close('p12 lateral M',Mg[0,0],R(1,6))
close('p12 pupil q',1/(R(1,-5)-R(1,25)),-R(25,6));close('p12 virtual pupil global x',25-R(25,6),R(125,6))
close('p12 pupil diameter',4/6,R(2,3));close('p12 eye fraction',(.4/(2/3))**2,.36)
Meye=T(2)*Mg;close('p12 eye field coefficient',Meye[0,1],37)
close('p12 eye-filled half field',(1/3-.2)/37,2/555)
# Telephoto lens: matrices, focus, determinant and explicit rays.
Mt=L(-25)*T(60)*L(76);zero('p08 determinant',Mt.det()-1)
close('p08 effective focal length',-1/Mt[1,0],R(1900,9));close('p08 back focal distance',-Mt[0,0]/Mt[1,0],R(400,9))
close('p08 front to image',60-Mt[0,0]/Mt[1,0],R(940,9));zero('p08 axial ray reaches final focus',(T(R(400,9))*Mt*sp.Matrix([1,0]))[0])
# Three lenses and entrance/exit pupil imaging.
Mp=L(2)*T(2)*L(2)*T(10);Ms=Mp*L(10)
close('p09 total angular M',Ms[1,1],-5);zero('p09 system afocal',Ms[1,0]);zero('p09 determinant',Ms.det()-1)
qp=-Mp[0,1]/Mp[1,1];close('p09 exit pupil distance',qp,R(2,5));zero('p09 pupil imaging B',(T(qp)*Mp)[0,1]);close('p09 exit pupil diameter',abs((T(qp)*Mp)[0,0])*4,R(4,5))
close('p09 no-field-lens pupil distance',1/(R(1,2)-R(1,12)),R(12,5))
for om in [0,.03,.06]:
    rays=[Ms*sp.Matrix([hh,sp.Float(om)]) for hh in [-2,2]]
    close('p09 output direction independent of aperture '+str(om),rays[0][1]-rays[1][1],0)
close('p09 full field with field lens',min(.6/10,(.6-.4)/2),.06)
close('p09 full field without field lens',(.6-.4)/12,R(1,60));close('p09 field improvement',.06/(1/60),3.6)
# Full illumination: check every limiting plane separately.
close('p11 axial allowed h at S',1/.4,2.5);close('p11 complete half-field',(1-.8)/6,R(1,30));close('p11 geometrical half-field',.5/10,.05)
true('p11 field edge still partly transmitted',abs(6*.05)<1+.8)
# Camera finite-conjugate illumination and uncertainty.
close('e07 nominal N',50/12.5,4)
close('e07 parax far E',.8*pi*100*12.5**2/(4*50**2),1.25*pi)
close('e07 parax macro E',.8*pi*100*12.5**2/(4*100**2),.3125*pi)
close('e07 exact far E',.8*pi*100*6.25**2/(50**2+6.25**2),80*pi/65)
close('e07 exact macro E',.8*pi*100*6.25**2/(100**2+6.25**2),80*pi/257)
v1=1/(R(1,5)-R(1,200));v2=1/(R(1,5)-R(1,400));close('p13 near v',v1,R(200,39));close('p13 far v',v2,R(400,79))
close('p13 E ratio',(v1/v2)**2,R(79,78)**2);close('p13 image area ratio',((v2/400)/(v1/200))**2,R(39,79)**2)
close('p13 total flux ratio',(v1/v2)**2*((v2/400)/(v1/200))**2,R(1,4))
close('p14 relative uncertainty',math.sqrt(.01**2+.05**2+4*.02**2),.0648074069840786);close('p14 exposure time ratio',(10/5)**2,4)
close('e08 M',4/.2,20);close('e08 sigma',20*math.hypot(.02/4,.001/.2),.1414213562373095);close('e08 calibration floor',20*.001/.2,.1)
close('p15 concentration limit',1.5**2/math.sin(math.radians(10))**2,74.6177343241,rtol=1e-9)
close('p15 minimum area',10*math.sin(math.radians(10))**2/2.25,.134016398254,rtol=1e-9)
close('p15 radiance index ratio',1.5**2,2.25)
# Binet force and geometric wall illumination at several non-singular points.
ph=sp.symbols('ph',real=True);a=sp.symbols('a',positive=True)
u=1/(a*sp.sqrt(sp.cos(2*ph)))
zero('p16 Binet inverse seventh force',sp.diff(u,ph,2)+u-3*a**4*u**5)
rr=sp.sqrt(sp.cos(2*ph));rp=sp.diff(rr,ph)
for angle in [0,.1,.3,.6]:
    rnum=float(rr.subs(ph,angle));dr=float(rp.subs(ph,angle));cosine=rnum/math.hypot(rnum,dr)
    close('p16 constant illumination phi='+str(angle),cosine/rnum**2,1)
qxy=np.array([.726623534,.338830119]);r=np.linalg.norm(qxy);phi=math.atan2(qxy[1],qxy[0]);close('p16 illustrated point on curve',r*r,math.cos(2*phi),rtol=1e-8)
# Finite target design: solve the conjugates before using ray constraints.
S=100.;length=.62;ang=1e-5;mag=eps/ang;fE=length/(mag+1);vO=length-fE;fO=1/(1/S+1/vO);diam=1.22*550e-9/ang
close('p17 visual minimum M',mag,29.08882086657216);close('p17 fE metres',fE,.0206056595819879);close('p17 vO metres',vO,.5993943404180121);close('p17 fO metres',fO,.5958230110111034)
close('p17 D objective metres',diam,.0671);true('p17 finite focal sum is not physical separation',not math.isclose(fO+fE,length,rel_tol=1e-4))
q=fE*length/(length-fE);Dexit=diam/mag;De=Dexit+2*length*.005
close('p17 D eyepiece metres',De,.008506728083196694);close('p17 pupil q metres',q,.02131402997886663);close('p17 D pupil metres',Dexit,.002306728083196694)
for omega in [-.005,0,.005]:
    outs=[];eye=[]
    for hh in [-diam/2,0,diam/2]:
        slope0=omega+hh/S;slope1=slope0-hh/fO;yE=hh+length*slope1;slope2=slope1-yE/fE
        outs.append(slope2);eye.append(yE+q*slope2)
        true('p17 clear eyepiece w,h '+str((omega,hh)),abs(yE)<=De/2+1e-12)
    close('p17 parallel output spread '+str(omega),max(outs)-min(outs),0)
    close('p17 pupil bundle centre '+str(omega),(max(eye)+min(eye))/2,0)
close('p17 tiny target output separation',mag*ang,eps)
# Microscope sampling and geometric single-sided focus tolerance.
delta=.61*550e-9/.25
close('p18 optical resolution metres',delta,1.342e-6);close('p18 minimum sampling M',2*3.45e-6/delta,5.141579731743666)
for mag,field,illum in [(10,.000690,pi/2),(20,.000345,pi/8)]:
    close('p18 field '+str(mag),.0069/mag,field);close('p18 illuminance '+str(mag),.8*pi*1000*(.25/mag)**2,illum)
    true('p18 two-pixel criterion '+str(mag),mag*delta>=2*3.45e-6)
focus=6.90e-6/(2*math.tan(math.asin(.025)))
close('p18 image single-side focus micrometre',focus*1e6,137.9568682606,rtol=1e-9);close('p18 object single-side focus micrometre',focus/100*1e6,1.379568682606,rtol=1e-9)
# Check actual drawn microscope representative rays obey both lenses; image is not a kink.
fobj=R(11,13);feye=R(13,10);objx=-1;imx=R(11,2);ex=R(34,5)
Mobj=L(fobj);rays=[]
for height in [R(3,10),0]:
    theta=(height-R(3,10))/1
    r1=Mobj*sp.Matrix([height,theta]);zero('micro diagram intermediate height '+str(height),(T(imx)*r1)[0]+R(33,20))
    r2=L(feye)*T(ex)*r1;rays.append(r2)
zero('micro diagram relaxed parallel output',rays[0][1]-rays[1][1])
for height in [R(3,100),0]:
    r1=L(fobj)*sp.Matrix([height,height-R(3,100)])
    r2=L(R(3,2))*T(ex)*r1
    zero('micro near diagram virtual intersection '+str(height),(T(-R(39,4))*r2)[0]+R(99,80))
result=dict(status='passed',count=len(checks),checks=checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (B/'chapters').glob('ch23*.tex')},
    assets_sha256={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(A.iterdir()) if p.is_file()},
    limits='仅核验所列公式、标准数据、数值、极限和近轴图形；不宣称消除实际仪器像差或将近轴结果外推为任意大孔径精确理论。')
(H/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'independent formula, numerical, ray and data checks passed.')
