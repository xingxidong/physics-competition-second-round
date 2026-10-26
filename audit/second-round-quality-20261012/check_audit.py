from pathlib import Path
import contextlib,hashlib,io,json,re,runpy,statistics
from unittest.mock import patch
import fitz
import sympy as sp
from scipy.integrate import quad

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'sample/xes-second-round'
OUT=Path(__file__).resolve().parent
if (OUT/'verification.json').exists():
    historical=json.loads((OUT/'verification.json').read_text())
    for row in historical['chapters']:
        for item in row['pdfs']:
            if hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()!=item['sha256']:
                raise SystemExit('此脚本绑定修改前的质量复查版本，当前PDF已回修。请运行 sample/xes-second-round/reviews/ch11-14-quality-revision-20261012/check_math.py 与 inspect_pdfs.py；本次未覆盖历史证据。')
DATES={9:'20261008',10:'20261008',11:'20261008',12:'20261010',13:'20261011',14:'20261011'}
result={'date':'2026-10-12','scope':'第09—14章；完整阅读117份章末训练解答，理论、例题、原图及版面作重点抽查，未独立重算全部171题。', 'chapters':[],'baseline':[], 'findings_status':'revision_required','limits':'中文长度只描述章末训练解答，不含例题，不作质量分数；既有数值脚本通过不能证明推导与图形信息完整。'}
for n in range(9,15):
    manifest=json.loads((BASE/f'reviews/chapter-{n:02d}-sample.json').read_text())
    row={'chapter':n,'counts_from_manifest':manifest['counts'],'pdfs':[],'chapter_inputs':[]}
    for name,data in manifest['artifacts'].items():
        path=ROOT/data['path']; digest=hashlib.sha256(path.read_bytes()).hexdigest()
        with fitz.open(path) as pdf:
            row['pdfs'].append({'name':name,'path':str(path),'sha256':digest,'manifest_matches':digest==data['sha256'],'pages':len(pdf)})
            if 'training' not in name:
                pages={11:[31],12:[10],13:[12,28,30],14:[7,22,43,46]}.get(n,[])
                for pg in pages:
                    page=pdf[pg-1]
                    page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False).save(OUT/f'ch{n:02d}-pdf-page-{pg:02d}.png')
                    (OUT/f'ch{n:02d}-pdf-page-{pg:02d}.txt').write_text(page.get_text(),encoding='utf-8')
    for rel,digest in manifest['inputs'].items():
        if rel.startswith(f'chapters/ch{n:02d}') or rel=='style.tex':
            path=BASE/rel
            row['chapter_inputs'].append({'path':rel,'manifest_matches':hashlib.sha256(path.read_bytes()).hexdigest()==digest})
    solutions=(BASE/f'chapters/ch{n:02d}-solutions.tex').read_text()
    blocks=re.split(r'\\subsection\*\{练',solutions)[1:]
    lengths=[len(re.findall(r'[\u4e00-\u9fff]',block.split('}',1)[-1])) for block in blocks]
    row['practice_count']=len(re.findall(r'\\begin\{practicebox\}',(BASE/f'chapters/ch{n:02d}-practice.tex').read_text()))
    row['practice_solution_count']=len(blocks)
    row['chinese_chars_per_practice_solution']={'median':statistics.median(lengths),'min':min(lengths),'max':max(lengths),'lengths':lengths}
    directory=BASE/f'reviews/ch{n:02d}-expanded-{DATES[n]}'
    script=directory/'check_physics.py'; dest=OUT/f'ch{n:02d}-checks';dest.mkdir(exist_ok=True)
    original_write=Path.write_text
    def redirect_write(path,data,*args,**kwargs):
        if path.parent != directory or path.name not in ('physics_checks.json','physics_numbers.json'):
            raise RuntimeError(f'Unexpected write: {path}')
        return original_write(dest/path.name,data,*args,**kwargs)
    stdout=io.StringIO()
    with patch.object(Path,'write_text',redirect_write),contextlib.redirect_stdout(stdout):
        runpy.run_path(str(script),run_name='__main__')
    checks=json.loads((dest/'physics_checks.json').read_text())
    row['existing_physics_check_rerun']={'status':checks['status'],'count':checks['count'],'evidence':str(dest/'physics_checks.json'),'stdout':stdout.getvalue().strip()}
    result['chapters'].append(row)
for n in (2,3,4):
    files=[BASE/f'chapters/ch{n:02d}-solutions.tex']
    if n==4:files.append(BASE/'chapters/ch04-extra-solutions.tex')
    blocks=[]
    for p in files: blocks.extend(re.split(r'\\subsection\*\{练',p.read_text())[1:])
    lengths=[len(re.findall(r'[\u4e00-\u9fff]',b.split('}',1)[-1])) for b in blocks]
    result['baseline'].append({'chapter':n,'practice_solutions':len(lengths),'median_chinese_chars':statistics.median(lengths),'files':[str(p) for p in files]})
A,w,q,a,t=sp.symbols('A omega q a t',positive=True);n=sp.symbols('n',integer=True)
u=A*sp.cos(q*n*a-w*t)
correct=sp.diff(u,t);printed=-A*w*sp.sin(q*n*a-w*t)
num=quad(lambda x:x**3*__import__('math').exp(-x**3),0,float('inf'))[0]
den=quad(lambda x:__import__('math').exp(-x**3),0,float('inf'))[0]
x=sp.symbols('x',nonnegative=True);Q,R,ke=sp.symbols('Q R k_e',positive=True)
# eps0=1/(4*pi*ke), hence radial field energy is E^2*r^2/(2*ke).
Uin=sp.integrate((ke*Q*x/R**3)**2*x**2/(2*ke),(x,0,R))
Uout=sp.integrate((ke*Q/x**2)**2*x**2/(2*ke),(x,R,sp.oo))
H=sp.Matrix([[-7,-2*sp.sqrt(2)],[-2*sp.sqrt(2),4]])
result['new_targeted_checks']={
    'ch11_pr17_velocity':{'u':str(u),'correct_derivative':str(correct),'printed_velocity':str(printed),'printed_matches_derivative':sp.simplify(correct-printed)==0,'energy_square_matches':sp.simplify(correct**2-printed**2)==0},
    'ch13_pr17_direct_quadrature':{'mean_V_in_kT_units':num/den,'expected':1/3,'matches':abs(num/den-1/3)<1e-11},
    'ch14_pr14_independent_integrals':{'U_in':str(Uin),'U_out':str(Uout),'U_total':str(sp.simplify(Uin+Uout)),'matches':sp.simplify(Uin-ke*Q**2/(10*R))==0 and sp.simplify(Uout-ke*Q**2/(2*R))==0},
    'ch14_pr23_principal_axes':{'dimensionless_eigenvalues':[str(k) for k in H.eigenvals()],'positive_curvature_y_over_x':str(-(11+3*sp.sqrt(17))/(4*sp.sqrt(2))),'negative_curvature_y_over_x':str((-11+3*sp.sqrt(17))/(4*sp.sqrt(2))),'reason':'数学结论正确；正文缺少主轴相对xi、eta方向的说明。'},
}
assert all(p['manifest_matches'] for r in result['chapters'] for p in r['pdfs'])
assert all(p['manifest_matches'] for r in result['chapters'] for p in r['chapter_inputs'])
assert sum(r['practice_count'] for r in result['chapters'])==117
assert sum(r['practice_solution_count'] for r in result['chapters'])==117
assert not result['new_targeted_checks']['ch11_pr17_velocity']['printed_matches_derivative']
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'chapters':len(result['chapters']),'pdfs_matching_current_manifest':12,'existing_checks_passed':sum(r['existing_physics_check_rerun']['count'] for r in result['chapters']),'practice_solutions':117,'new_confirmed_sign_error':'练11.17','baseline':result['baseline']},ensure_ascii=False))
