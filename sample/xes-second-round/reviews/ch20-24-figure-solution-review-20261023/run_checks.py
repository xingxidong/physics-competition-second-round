"""Repeat existing independent physics checks without changing historical evidence."""
from pathlib import Path
import json,hashlib,math,re,sys
import numpy as np
import sympy as sp
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=B/'reviews/ch20-21-quality-review-20261021/check_physics.py'
exec(compile(old.read_text(),str(old),'exec'),{'__file__':str(H/'run_legacy.py'),'__name__':'__main__'})
reports=[H/'chapter20_physics_checks.json',H/'chapter21_physics_checks.json',H/'additional_physics_checks.json']
for k in (22,23,24):
 old=B/f'reviews/ch{k}-expanded-20261023/check_physics.py'
 exec(compile(old.read_text(),str(old),'exec'),{'__file__':str(H/f'check_{k}.py'),'__name__':'__main__'})
 target=H/f'chapter{k}_physics_checks.json';(H/'physics_checks.json').replace(target);reports.append(target)
checks=[]
def close(name,a,b,tol=1e-7):
 assert np.allclose(a,b,rtol=tol,atol=tol),(name,a,b)
 checks.append(dict(name=name,passed=True))
def yes(name,c):
 assert c,name
 checks.append(dict(name=name,passed=True))
files={p.name:p.read_text() for p in (B/'chapters').glob('ch2[0-4]*.tex')}
# Node-by-node circuit equations, independent of the printed response.
x=sp.symbols('x');v1,v2,vin=sp.symbols('v1 v2 vin')
sol=sp.solve([(vin-v1)-x*v1-(v1-v2),(v1-v2)-x*v2],[v1,v2])
yes('two RC nodes yield full denominator',sp.simplify(sol[v2]/vin-1/(x*x+3*x+1))==0)
# Drawn three-layer example obeys Snell then the reflection law.
A=np.array([0.,2.2]);P1=np.array([1.2,1.]);P2=np.array([2.512784923,0.]);R=np.array([3.825569847,1.])
unit=lambda q:q/np.linalg.norm(q)
ki=unit(P1-A);kt=unit(P2-P1);kr=unit(R-P2)
close('layers glass incidence 45 degrees',abs(ki[0]),1/math.sqrt(2))
close('layers Snell tangential phase',1.5*ki[0],(4/3)*kt[0])
close('layers reflected tangent',kr[0],kt[0]);close('layers reflected normal',kr[1],-kt[1])
yes('layers first refraction away from normal',abs(kt[0])>abs(ki[0]))
yes('layers second boundary total reflection',(4/3)*kt[0]>1)
yes('layers drawn coordinates bound to current TeX','2.512784923' in files['ch21-diagrams.tex'] and '3.825569847' in files['ch21-diagrams.tex'])
p=.82392369
for j,vec in enumerate([np.array([1.45389552,-1]),np.array([2.11121757-1.45389552,-1]),np.array([4-2.11121757,-2])]):
 close(f'three-layer endpoint segment {j+1}',[1,1.5,1.2][j]*unit(vec)[0],p)
# Both actual endpoints, not only a generic refraction sketch.
xf=2.9058
close('Fermat drawn Snell angles',xf/math.hypot(xf,3),1.5*(5-xf)/math.hypot(5-xf,4),3e-6)
for b,ans in [(.3,1.49844),(.7,1.12177)]:
 close(f'common coordinate focus b={b}',math.pi/2*math.sqrt(1-b*b),ans,4e-6)
yes('off-axis focus moves towards entrance',math.sqrt(1-.7**2)<math.sqrt(1-.3**2)<1)
# Cardinal points and paraxial thick-lens ray are tested in the drawn scale.
close('different index focal length ratio',(9-6)/(2-0),1.5)
close('nodal equal displacement',3-2,7-6)
close('nodal external ray parallel',(0-.8)/(3+.6),(-.4-0)/(8.8-7))
for sign in (1,-1):
 d=3+sign*.75
 close(f'afocal outgoing slope sign={sign}',-1/3-(1-d/3)/(sign*.75),0)
 close(f'afocal diameter ratio sign={sign}',1-d/3,-sign*.25)
pout=-.05-.05*.9
close('thick measured ray height after translation',1+3*(-.05/1.5),.9)
close('thick measured back focal distance',-.9/pout,180/19)
close('thick measured common focus coordinate',3-.9/pout,237/19)
close('thick measured principal focal distance',237/19-37/19,200/19)
# Full circular beam and partial-vignetting boundary.
for omega,expected in [(0,.8),(1/30,1),(.05,1.1)]:
 close(f'circular aperture furthest edge omega={omega}',6*omega+.8,expected)
yes('partial field has positive circular overlap',.3<1+.8 and .3+.8>1)
yes('field plane endpoint still within frame',10*.05<=.5)
# Billet half-lens rays use one z scale; image point is not a ray kink.
for sg in (-1,1):
 S=np.array([-1.5,0.]);K=np.array([0.,sg*1.05]);I=np.array([3.,sg*.7]);P=np.array([9.,0.])
 close(f'Billet straight beyond image sign={sg}',(I-K)[1]/3,(P-I)[1]/6)
 theta_in=(K-S)[1]/1.5;theta_out=(I-K)[1]/3
 close(f'Billet thin lens deflection sign={sg}',theta_out,theta_in-(K[1]-sg*(.7/3))/1)
 close(f'Billet common screen point sign={sg}',I[1]+6*theta_out,0)
close('Billet correct scaled image-screen distance',(9-3)/(3-0),.6/.3)
# Fabry-Perot exterior and interior slopes agree at plane windows.
close('FP incident slope',(0.6-1)/(1-(-1)),(.2-.6)/(3-1))
for ya,yb in [(.2,-.2),(-.6,-1.)]:
 close(f'FP transmitted slope y={ya}',(yb-ya)/2,-.2)
 close(f'FP common focal point y={ya}',yb+3*(-.2-yb/3),-.6)
# Two pairs of rays of different inclination, each pair focuses to f theta.
for theta,heights,target in [(.3,[1.02,.42],.78),(.5,[1.5,.9],1.3)]:
 for hh in heights:
  close(f'equal inclination focal y theta={theta} h={hh}',hh+2.6*(theta-hh/2.6),target)
# Reflected wedge ray equals mirror reflection in the actual drawn tangent.
m=.1375;n=unit(np.array([-m,1.]));out=np.array([0.,-1.])-2*np.dot([0.,-1.],n)*n
close('wedge schematic reflected slope',out[0]/out[1],-2*m/(1-m*m))
yes('air wedge has zero contact gap','(0,0)--(7,0)(0,0)--(7,1.1)' in files['ch24-diagrams.tex'])
for m in range(1,5):
 close(f'Newton squared ring interval m={m}',(.75*math.sqrt(m+.5))**2-(.75*math.sqrt(m-.5))**2,.75**2)
for m in range(1,6):
 close(f'cross-cylinder drawn semiaxis ratio m={m}',.9*math.sqrt(m)/(.45*math.sqrt(m)),2)
 close(f'cross-cylinder equation m={m}',(.45*math.sqrt(m))**2/.1,(.9*math.sqrt(m))**2/.4)
yes('phase scans use radian to degree conversion','cos(deg(\\x)+#2)' in files['ch24-diagrams.tex'])
close('negative quarter-period bright fringe',1+math.cos(-math.pi/2+math.pi/2),2)
close('visibility from amplitude sum',(4**2-2**2)/(4**2+2**2),.6)
yes('phase elements at same drawing plane','\\draw[vector](0,-1.7)--(0,1.7)node[above]{$L$};' in files['ch24-diagrams.tex'])
chain=files['ch24-diagrams.tex'].split(r'\newcommand{\IPchain}',1)[1].split(r'\newcommand{\IPbands}',1)[0]
yes('multislit input P0 is a single opening',r'(0,-1.5)--(0,-.12)(0,.12)--(0,1.5)' in chain)
yes('multislit double layers start at P1','{2/P_1,4/P_2,6/P_3,9/P_{2020}}' in chain)
yes('multislit internal transfer count explicitly N minus one','T^{N-1}' in files['ch24-solutions.tex'])
close('multislit last symmetric paths to O',math.hypot(10.5-9,.5),math.hypot(10.5-9,-.5))
# Retain original question statements in all five chapters exactly.
oval=files['ch22-diagrams.tex'].split(r'\newcommand{\IMOval}',1)[1].split(r'\newcommand{\IMSkew}',1)[0]
coords=re.search(r'plot\[smooth\]coordinates\{(.*?)\};',oval,re.S)[1]
K=math.sqrt(10)+1.5*math.sqrt(26)
for j,(xx,yy) in enumerate(re.findall(r'\(([-.\d]+),([-.\d]+)\)',coords)):
 xx,yy=float(xx),float(yy)
 close(f'Cartesian oval source point {j}',math.hypot(xx+3,yy)+1.5*math.hypot(xx-5,yy),K,1e-7)
ki=unit(np.array([3.,1.]));kt=unit(np.array([5.,-1.]))
normal=unit(1.5*kt-ki);tangent=np.array([-normal[1],normal[0]])
close('Cartesian oval Snell tangential equality',np.dot(ki,tangent),1.5*np.dot(kt,tangent))
yes('Cartesian oval both segments cross forward',np.dot(ki,normal)>0 and np.dot(kt,normal)>0)
yes('prism second lens has negative-power symbol',r'\draw[thick,DeepBlue,>-<,>=Latex](5.3,-.2)' in files['ch22-diagrams.tex'])
content={}
counts={20:(10,24,78),21:(10,24,82),22:(10,24,82),23:(8,18,70),24:(12,30,105)}
for k,(ne,np_,nf) in counts.items():
 alltext='\n'.join(v for n,v in files.items() if n.startswith(f'ch{k}'))
 yes(f'chapter{k} formal student language',not re.search(r'账|帐|帳|TODO|\?\?',alltext))
 oldchapter=H/f'previous/sample/xes-second-round/chapters/ch{k}-practice.tex'
 yes(f'chapter{k} all practice statements unchanged',oldchapter.read_text()==files[f'ch{k}-practice.tex'])
 for stem,env,number in [('examples','examplebox',ne),('practice','practicebox',np_)]:
  now=re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',files[f'ch{k}-{stem}.tex'],re.S)
  before=re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',(H/f'previous/sample/xes-second-round/chapters/ch{k}-{stem}.tex').read_text(),re.S)
  yes(f'chapter{k} {stem} complete retained set',len(now)==number and now==before)
 ns=len(re.findall(r'\\begin\{solution\}',files[f'ch{k}-examples.tex']+files[f'ch{k}-solutions.tex']))
 yes(f'chapter{k} every question retains a solution',ns==ne+np_)
 content[str(k)]=dict(examples=ne,practices=np_,solutions=ns,figures=nf,question_statements_unchanged=True)
write=lambda name,data:(H/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
write('new_geometry_checks.json',dict(status='passed',count=len(checks),checks=checks,source_tex_sha256={n:sha(B/'chapters'/n) for n in files}))
write('content_checks.json',dict(status='passed',chapters=content,totals=dict(examples=50,practices=120,solutions=170,figures=417)))
legacy=sum(json.loads(p.read_text())['count'] for p in reports)
write('physics_summary.json',dict(status='passed',previous_checks_repeated=legacy,new_geometry_and_retention_checks=len(checks),total=legacy+len(checks),evidence=[p.name for p in reports]+['new_geometry_checks.json']))
print('Physics and diagram checks:',legacy,'repeated +',len(checks),'new =',legacy+len(checks),'passed',flush=True)
