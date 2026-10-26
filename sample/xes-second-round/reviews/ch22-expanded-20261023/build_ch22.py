from pathlib import Path
import sys,json,subprocess
H=Path(__file__).resolve().parent;B=H.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import compile_pdf,wrapper
from quality import sha256,fingerprints,write_json
item=next(x for x in json.loads((B/'book.json').read_text())['chapters'] if x['number']==22)
items=[item]
for kind in sys.argv[1:] or ['sample','training-sample']:
    if kind=='sample':
        compile_pdf('chapter-22-sample','第22章　光学成像',items,'高中物理竞赛二轮讲义_第22章_光学成像_含详解.pdf',True)
    else:
        work=B/'build/chapter-22-training-sample';work.mkdir(exist_ok=True)
        source=wrapper('第22章　光学成像训练（无解答）',items,False).replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
        (work/'main.tex').write_text(source);before=fingerprints(items)
        write_json(work/'artifact.json',dict(status='building',items=items,successful_compile_passes=0))
        command=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(work/'main.tex')]
        for p in (1,2):
            with (work/f'compile-pass-{p}.log').open('w') as log:subprocess.run(command,cwd=B,stdout=log,stderr=subprocess.STDOUT,check=True)
        assert before==fingerprints(items)
        subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
        write_json(work/'artifact.json',dict(status='built_not_reviewed',items=items,inputs=before,successful_compile_passes=2,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only'))
    print('Built:',kind,flush=True)
