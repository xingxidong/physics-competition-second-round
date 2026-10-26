from pathlib import Path
import json,hashlib
import sympy as s
import mpmath as mp
H=Path(__file__).resolve().parent;B=H.parents[1]
for n,folder in [(20,'ch20-expanded-20261013'),(21,'ch21-expanded-20261021')]:
    original=B/'reviews'/folder/'check_physics.py';code=original.read_text()
    if n==20:
        code=code.replace('HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]',f'HERE=Path({str(H)!r});BOOK=Path({str(B)!r})').replace("HERE/'physics_checks.json'",f"HERE/'chapter{n}_physics_checks.json'")
    else:
        code=code.replace('H=Path(__file__).resolve().parent;B=H.parents[1]',f'H=Path({str(H)!r});B=Path({str(B)!r})').replace("H/'physics_checks.json'",f"H/'chapter{n}_physics_checks.json'")
    exec(compile(code,str(original),'exec'),{'__file__':str(original),'__name__':'__main__'})

z,a=s.symbols('z a',real=True);checks=[]
expr=s.sqrt((1-a*a*s.sin(z)**2)*(1+a*a*s.cos(z)**2))
series=s.series(expr,a,0,6).removeO().expand()
for power,expected in [(2,0),(4,-s.pi/8)]:
    value=s.integrate(series.coeff(a,power),(z,0,s.pi));assert s.simplify(value-expected)==0
    checks.append(dict(name=f'critical Fermat integrated coefficient epsilon^{power}',passed=True))
mp.mp.dps=65
for eps in map(mp.mpf,['.04','.02','.01']):
    delta=mp.quad(lambda t:mp.sqrt((1-eps**2*mp.sin(t)**2)*(1+eps**2*mp.cos(t)**2))-1,[0,mp.pi])
    ratio=delta/(-mp.pi*eps**4/8);assert abs(ratio-1)<mp.mpf('.000002')
    assert delta<0
    checks.append(dict(name=f'critical Fermat direct optical length epsilon={eps}',passed=True,relative_quartic_error=float(ratio-1)))
for j in [2,3,7]:
    coefficient=(j*j-1)*s.pi/4;assert coefficient>0
    checks.append(dict(name=f'critical Fermat positive transverse mode j={j}',passed=True))
R,L,C,w=s.symbols('R L C w',positive=True)
Z=R+s.I*(w*L-1/(w*C));assert s.simplify(Z.subs(w,1/s.sqrt(L*C))-R)==0
checks.append(dict(name='non-resistor RLC network has P=UI at resonance',passed=True))
for check in checks:check['chapter']=20 if check['name'].startswith('non-resistor') else 21
result=dict(status='passed',count=len(checks),checks=checks,source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for n in (20,21) for p in (B/'chapters').glob(f'ch{n}*.tex')})
(H/'additional_physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Additional independent checks:',len(checks))
