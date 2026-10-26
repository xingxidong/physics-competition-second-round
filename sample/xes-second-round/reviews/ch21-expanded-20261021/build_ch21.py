from pathlib import Path
import json, sys, subprocess

H=Path(__file__).resolve().parent
B=H.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import compile_pdf, wrapper
from quality import fingerprints, sha256, write_json

item=next(c for c in json.loads((B/'book.json').read_text())['chapters'] if c['number']==21)
items=[item]
compile_pdf('chapter-21-sample','第21章　光波与光线',items,
            '高中物理竞赛二轮讲义_第21章_光波与光线_含详解.pdf',True)
work=B/'build/chapter-21-training-sample'
work.mkdir(exist_ok=True)
src=wrapper('第21章　光波与光线训练（无解答）',items,False)
src=src.replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
(work/'main.tex').write_text(src)
before=fingerprints(items)
write_json(work/'artifact.json',dict(status='building',items=items,successful_compile_passes=0))
cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode',
     '-halt-on-error','-synctex=1',f'-outdir={work}',str(work/'main.tex')]
for p in (1,2):
    with (work/f'compile-pass-{p}.log').open('w') as log:
        subprocess.run(cmd,cwd=B,stdout=log,stderr=subprocess.STDOUT,check=True)
assert before==fingerprints(items)
subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
write_json(work/'artifact.json',dict(status='built_not_reviewed',items=items,inputs=before,
    successful_compile_passes=2,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only'))
print('Chapter 21 both PDFs built; content and visual review still required.')
