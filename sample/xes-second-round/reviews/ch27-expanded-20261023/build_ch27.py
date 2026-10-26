from pathlib import Path
import sys,json,subprocess
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import compile_pdf,wrapper
from quality import fingerprints,sha256,write_json
items=[x for x in json.loads((B/'book.json').read_text())['chapters']if x['number']==27]
for kind in sys.argv[1:]or['sample','training-sample']:
    tag='chapter-27-'+kind
    if kind=='sample':compile_pdf(tag,'第27章　相对论',items,'高中物理竞赛二轮讲义_第27章_相对论_含详解.pdf',True)
    else:
        work=B/'build'/tag;work.mkdir(exist_ok=True)
        source=wrapper('第27章　相对论训练（无解答）',items,False).replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
        (work/'main.tex').write_text(source);before=fingerprints(items)
        write_json(work/'artifact.json',dict(status='building',items=items,successful_compile_passes=0))
        cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(work/'main.tex')]
        for n in [1,2]:
            with(work/f'compile-pass-{n}.log').open('w')as out:subprocess.run(cmd,cwd=B,stdout=out,stderr=subprocess.STDOUT,check=True)
        assert before==fingerprints(items)
        subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
        write_json(work/'artifact.json',dict(status='built_not_reviewed',items=items,successful_compile_passes=2,inputs=before,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only'))
    print('Built',kind,flush=True)
