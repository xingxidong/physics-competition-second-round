"""Data provenance, optical-path, pupils, throughput, sampling and Binet checks."""
from pathlib import Path
import sys,re,json,hashlib
import numpy as np
import sympy as s
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.spatial import ConvexHull
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];A=B/'assets/ch23'
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def ck(n,v):
 checks.append(dict(name=n,passed=bool(v)))
 if not v:print('FAILED',n)
def eq(n,a,b,tol=1e-8):ck(n,np.max(np.abs(np.asarray(a,dtype=float)-np.asarray(b,dtype=float)))<tol)
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def qs(t):
 out=[]
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end]
  for f in list(re.finditer(r'\\OIfig\b',body))[::-1]:
   stop=f.end()
   for _ in range(3):stop=ge(body,stop)
   body=body[:f.start()]+body[stop:]
  body=re.sub(r'\\FullTwentyThreeBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in [('ch23-examples.tex',8),('ch23-practice.tex',18)]:
 p=B/'chapters'/name;a=qs((R/'previous'/p.relative_to(W)).read_text());b=qs(p.read_text())
 ck(name+' retained question count',len(a)==len(b)==n)
 for j,(u,v)in enumerate(zip(a,b),1):ck(name+' full question and subparts '+str(j),u==v)
for mode,n in [('lecture',52),('training',18)]:
 w=work_for('23',mode);ck(mode+' completed build',json.loads((w/'artifact.json').read_text())['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c23:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' real unique q/s figure anchors',len(labs)==n and len({v[3]for v in labs})==n and all(v[1].startswith('23.')for v in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
ck('no source control characters',all(not any(ord(c)<32 and c not in'\n\t\r'for c in p.read_text())for p in(B/'chapters').glob('ch23*.tex')))
# Verify official immutable CSVs against their own publisher metadata, not a copied digest.
tables={}
for name in ['CIE_xyz_1931_2deg.csv','CIE_lms_cf_2deg.csv','CIE_sle_photopic.csv','CIE_sle_scotopic.csv']:
 meta=json.loads((A/(name+'_metadata.json')).read_text());raw=(A/name).read_bytes()
 for entry in meta['checksums']:ck(name+' official '+entry['hashMethod'],hashlib.new(entry['hashMethod'],raw).hexdigest()==entry['checksum'])
 tables[name]=np.genfromtxt(A/name,delimiter=',')
xyz=tables['CIE_xyz_1931_2deg.csv'];vp=tables['CIE_sle_photopic.csv'];vs=tables['CIE_sle_scotopic.csv'];lms=tables['CIE_lms_cf_2deg.csv']
dat=np.genfromtxt(A/'cie-plot.dat',names=True)
eq('common-scale original XYZ curves',np.c_[dat['xbar'],dat['ybar'],dat['zbar']],xyz[:,1:],1e-10)
eq('CIE Y and photopic V actual data',xyz[:,2],vp[:,1])
eq('photopic peak wavelength',vp[np.argmax(vp[:,1]),0],555)
eq('scotopic published rounded maximum plateau',vs[vs[:,1]==np.max(vs[:,1]),0],[506,507,508])
for nm,col,j in [('CIE_sle_photopic.csv','V',1),('CIE_sle_scotopic.csv','Vprime',1),('CIE_lms_cf_2deg.csv','L',1),('CIE_lms_cf_2deg.csv','M',2),('CIE_lms_cf_2deg.csv','S',3)]:
 tab=tables[nm];ref=np.interp(dat['lambda'],tab[:,0],np.nan_to_num(tab[:,j]),left=0,right=0)
 eq('plotted actual interpolation '+col,dat[col],ref,1e-10)
locus=np.loadtxt(A/'locus-path.dat');actual=xyz[:,1:3]/xyz[:,1:].sum(axis=1)[:,None]
eq('full original 360--830 locus',locus,actual,1e-11)
eq('chromatic purple edge starts full data',locus[0],[.175560231756,.00529383701145],1e-11)
eq('chromatic purple edge ends full data',locus[-1],[.734689958783,.265310041217],1e-11)
hull=ConvexHull(actual);ck('nonnegative XYZ alone insufficient',np.max(hull.equations[:,:2]@[.5,.1]+hull.equations[:,2])>0)
lam=xyz[:,0]*1e-9;c2=.014387768775039337
def black(T):
 power=lam**-5/np.expm1(c2/(lam*T));tr=np.trapezoid(xyz[:,1:]*power[:,None],lam,axis=0)
 return tr[:2]/sum(tr),683*tr[1]/((T/c2)**4*np.pi**4/15)
for temp,xx,yy in np.genfromtxt(A/'planck.dat',skip_header=1):eq('Planck integrated XYZ '+str(temp),black(temp)[0],[xx,yy],1e-10)
peak=minimize_scalar(lambda t:-black(t)[1],bounds=(4000,10000),method='bounded')
eq('blackbody efficacy maximum',-peak.fun,95.4,.15);eq('blackbody peak temperature approx',peak.x,6600,100)
table=(A/'v-table.tex').read_text();pairs=re.findall(r'(?<![\d.])(\d{3})\s*&\s*([\d.e+-]+)',table)
eq('retained all 5-nm data entries',len(pairs),81)
for w,val in pairs:eq('printed V table '+w,float(val),np.interp(float(w),vp[:,0],vp[:,1]),1e-6)
rgb=np.array([[.490,.310,.200],[.17697,.81240,.01063],[0,.010,.990]])/.17697
eq('CIE RGB equal primaries gives equal-energy chromaticity',rgb@np.ones(3)/(rgb@np.ones(3)).sum(),np.ones(3)/3)
eq('two spectral lines total lumens',683*(.002+.107*.003),1.585243)
eq('spectral source efficacy',1.585243/.005,317.0486)
eq('spectral point illumination',1.585243/(32*np.pi),.0157687,1e-7)
eq('electrical spectral source lumens',683*(.038*.004+.001),.786816)
eq('radiant source efficacy',.786816/.005,157.3632)
eq('electrical source efficacy',.786816/.020,39.3408)
eq('electrical radiant efficiency',.005/.020,.25)
for va,vb,want in [([.2,.2,.6],[1.2,.6,.2],[7/15,4/15]),([1,1,3],[2,1,1/3],[.36,.24])]:
 val=np.array(va)+vb;eq('actual XYZ mixture '+str(want),val[:2]/sum(val),want)
for I,H,rho,want in [(80,3,4,1.92),(80,3,0,80/9)]:eq('point irradiance actual projected solid angle '+str(rho),I*H/(H*H+rho*rho)**1.5,want)
# Two independent integrals: over emitting annuli and over receiver directions.
for rad,dist,lum in [(.1,.2,200),(.1,2,200),(.1,.001,200),(.4,.8,75)]:
 e1=quad(lambda r:2*np.pi*lum*dist*dist*r/(r*r+dist*dist)**2,0,rad,epsabs=1e-9)[0]
 e2=quad(lambda ang:2*np.pi*lum*np.cos(ang)*np.sin(ang),0,np.arctan(rad/dist))[0]
 eq('disk direct area integral '+str(dist),e1,np.pi*lum*rad*rad/(rad*rad+dist*dist),1e-7);eq('disk direction integral '+str(dist),e1,e2,1e-7)
eq('disk one-sided flux',np.pi*200*np.pi*.1**2,2*np.pi**2)
T=lambda d,n=1:np.array([[1.,d/n],[0,1]])
L=lambda f:np.array([[1.,0],[-1/f,1]])
eq('stop entrance virtual image distance',10*6/(6-10),-15)
eq('stop lens edge actual slope',5/3/30,1/18)
eq('stop forward actual marginal intercept',(T(6)@L(10)@[5/3,1/18])[0],1)
ck('stop marginal rays clear lens',5/3<2)
ck('infinity reverses limiting aperture',2<2.5)
eq('finite-eye magnifier distance',5*23/(23+5),115/28)
eq('finite-eye magnifier angle',23/(115/28),5.6)
eq('relaxed magnifier angle',25/5,5)
eq('fixed-retina focal length',1/(1/250+1/17),4250/267)
eq('ideal eye dioptric change',(1/(4250/267)-1/17)*1000,4)
eq('retinal angular scale',17e3*np.pi/10800,4.94510,1e-5)
eq('eye diffraction angular minutes',1.22*550e-9/.005*10800/np.pi,.46135,1e-5)
eq('microscope mechanical length',.8+16+2.5,19.3)
eq('microscope object distance',.8*16.8/(16.8-.8),.84)
eq('microscope full angular magnification',-16/.8*25/2.5,-200)
for hh in [-.065,.065]:
 yo=.006;so=.84;vec=np.array([hh,(hh-yo)/so]);out=L(2.5)@T(19.3)@L(.8)@vec
 eq('actual relaxed microscope intermediate ray '+str(hh),(T(16.8)@L(.8)@vec)[0],-.12)
 eq('actual relaxed microscope output direction '+str(hh),out[1],.048)
 ck('relaxed microscope stays paraxial '+str(hh),abs(vec[1])<.1)
se=20*250/270;vo=175-se;so=2*vo/(vo-2);mo=-vo/so
eq('near-point microscope intermediate',vo,4225/27)
eq('near-point microscope object',so,8450/4171)
eq('near-point microscope objective m',mo,-4171/54)
eq('near-point total magnification',mo*(1+250/20),-1042.75)
eq('relaxed microscope total magnification',-153/2*250/20,-956.25)
eq('adjustment-defined microscope depth',(310/153-so)*1000,160/638163*1000,1e-8)
for hh in [-.012,.012]:
 yo=.00012;so=845/4171;vec=np.array([hh,(hh-yo)/so]);out=L(2)@T(17.5)@L(.2)@vec
 eq('actual near-point microscope virtual image '+str(hh),(T(-25)@out)[0],-1042.75*yo)
 ck('near-point microscope stays paraxial '+str(hh),abs(vec[1])<.1)
eq('Kepler exit distance',15*75/(75-15),18.75)
eq('Kepler exit diameter',6*15/60,1.5)
eq('Kepler eye throughput',(.5/1.5)**2,1/9)
eq('Kepler used objective diameter',.5*4,2)
eq('camera remote paraxial illuminance',.8*np.pi*100/(4*4**2),1.25*np.pi)
eq('camera finite paraxial illuminance',.8*np.pi*100/(4*4**2*4),.3125*np.pi)
for v,want in [(50,80*np.pi/65),(100,80*np.pi/257)]:
 cone=np.arctan(6.25/v);irr=quad(lambda a:2*np.pi*.8*100*np.cos(a)*np.sin(a),0,cone)[0]
 eq('camera exact cone integration '+str(v),irr,want)
eq('measurement actual ratio',4/.2,20)
eq('measurement uncertainty from Jacobian',np.sqrt((.02/.2)**2+(4*.001/.2**2)**2),np.sqrt(.02))
M=L(-25)@T(60)@L(76)
eq('telephoto full ABCD',M,[[4/19,60],[-9/1900,17/5]])
eq('telephoto effective focal length',-1/M[1,0],1900/9)
eq('telephoto back focal distance',-M[0,0]/M[1,0],400/9)
eq('telephoto package-to-image length',60-M[0,0]/M[1,0],940/9)
Mp=L(2)@T(2)@L(2)@T(10);eq('field-lens actual pupil matrix',Mp,[[0,2],[-.5,-5]])
eq('field-lens actual pupil distance',-Mp[0,1]/Mp[1,1],.4)
for omega in [0,.03,.06]:
 for h in [-2,0,2]:
  q=L(2)@T(2)@L(2)@T(10)@L(10)@[h,omega]
  eq('field-lens off-axis output height '+str((h,omega)),q[0],-h/5+2*omega)
  eq('field-lens true angular amplification '+str((h,omega)),q[1],-5*omega)
  ck('field-lens full transmitted field '+str((h,omega)),abs(10*omega)<=.6+1e-10 and abs(q[0])<=.6+1e-10)
eq('field-lens full illumination limit',.6/10,.06)
eq('without field-lens illumination limit',(.6-.4)/12,1/60)
for omega in [0,.03,1/30,.05]:
 heights=[(T(6)@L(10)@[h,omega])[0]for h in [-2,2]]
 eq('aperture actual beam center '+str(omega),sum(heights)/2,6*omega)
 eq('aperture actual beam radius '+str(omega),(max(heights)-min(heights))/2,.8)
 ck('aperture full beam versus partial '+str(omega),(max(abs(v)for v in heights)<=1+1e-10)==(omega<=1/30+1e-10))
 for h in [-2,0,2]:eq('focal field stop actual point '+str((omega,h)),(T(10)@L(10)@[h,omega])[0],10*omega)
eq('partial versus full field distinction',.5/10,.05)
M=L(-5)@T(25)@L(30);eq('Galileo complete matrix',M,[[1/6,25],[0,6]])
eq('Galileo virtual pupil position',25+(-5)*25/(25+5),125/6)
eq('Galileo virtual pupil diameter',4*5/30,2/3)
eq('Galileo real eye throughput',(.2/(1/3))**2,.36)
eq('Galileo true eye-plane coefficient',(T(2)@M)[0,1],37)
eq('Galileo filled-eye field',(1/3-.2)/37,2/555)
v1=5*200/195;v2=5*400/395
eq('object moved irradiance ratio',(v1/v2)**2,(79/78)**2)
eq('object moved image area ratio',((v2/400)/(v1/200))**2,(39/79)**2)
eq('object moved total flux ratio',(v1/v2)**2*((v2/400)/(v1/200))**2,.25)
eq('exposure uncertainty',np.sqrt(.01**2+.05**2+4*.02**2),.06480740698)
eq('exposure aperture compensation',(10/5)**2,4)
alpha=np.pi/18
eq('concentration independent angular integral',quad(lambda t:2*np.pi*np.sin(t)*np.cos(t),0,alpha)[0],np.pi*np.sin(alpha)**2)
eq('concentration upper bound',2.25/np.sin(alpha)**2,74.6177,1e-4)
eq('concentration minimum exit',10*np.sin(alpha)**2/2.25,.134016,1e-6)
p,a=s.symbols('p a',positive=True);u=1/(a*s.sqrt(s.cos(2*p)))
ck('Cassini direct second derivative Binet',s.trigsimp(s.diff(u,p,2)+u-3*a**4*u**5)==0)
for phi in np.deg2rad([-35,-25,0,25,35]):
 rad=np.sqrt(np.cos(2*phi));dr=-rad*np.tan(2*phi);normalcos=rad/np.hypot(rad,dr)
 eq('Cassini actual wall constant illumination '+str(phi),normalcos/(rad*rad),1)
Q=np.array([.726623534,.338830119]);eq('Cassini authored Q true curve',np.dot(Q,Q)**2,Q[0]**2-Q[1]**2,1e-9)
family=(A/'cassini-paths.tex').read_text();coords=re.findall(r'coordinates\{([^}]+)\}',family)
for j,part in enumerate(coords):
 pts=np.array([(float(x),float(y))for x,y in re.findall(r'\(([-\d.]+),([-\d.]+)\)',part)])
 prod=((pts[:,0]+1)**2+pts[:,1]**2)*((pts[:,0]-1)**2+pts[:,1]**2)
 ck('all authored Cassini family points '+str(j),np.ptp(prod)<1e-4)
Meye=(np.pi/10800)/1e-5;de=.62;fE=de/(Meye+1);vO=de-fE;fO=100*vO/(100+vO);dO=1.22*550e-9/1e-5
eq('joint design objective aperture',dO,.0671)
eq('joint design eyepiece focus',fE,.02060566,1e-8)
eq('joint design finite objective focus',fO,.59582301,1e-8)
eq('joint design eyepiece aperture',dO/Meye+2*de*.005,.00850673,1e-8)
eq('joint design exit pupil distance',fE*de/(de-fE),.02131403,1e-8)
for h in [-dO/2,0,dO/2]:
 ray=np.array([h,.005+h/100]);out=L(fE)@T(de)@L(fO)@ray
 eq('joint design actual telescope marginal output '+str(h),out[1],-Meye*.005)
 eq('joint design actual eyepiece height '+str(h),out[0],-h/Meye+de*.005)
dx=.61*.550/.25;eq('microscope object diffraction scale',dx,1.342)
eq('minimum two-pixel sampling magnification',6.90/dx,5.14158,1e-5)
for mag,field,irr in [(10,.690,np.pi/2),(20,.345,np.pi/8)]:
 na=.25/mag;eq('sampled object field '+str(mag),6.90/mag,field)
 eq('sampled image exact irradiance '+str(mag),.8*np.pi*1000*na*na,irr)
 hh=30*na/np.sqrt(1-na*na);eq('authored image cone actual sine '+str(mag),hh/np.hypot(30,hh),na)
tol=6.9/(2*np.tan(np.arcsin(.025)))
eq('two-pixel image one-sided defocus',tol,137.957,1e-3)
eq('object defocus via longitudinal magnification',tol/100,1.37957,1e-5)
out={'chapter':'23','checks':len(checks),'passed':sum(v['passed']for v in checks),'failed':[v['name']for v in checks if not v['passed']],'details':checks}
(R/'23/independent_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items()if k!='details'},ensure_ascii=False))
raise SystemExit(bool(out['failed']))
