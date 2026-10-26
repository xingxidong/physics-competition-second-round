"""Build the reviewed sample and questions-only companion from identical sources."""
from pathlib import Path
import sys,subprocess
HERE=Path(__file__).resolve().parent
BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from build import compile_pdf,wrapper
from quality import fingerprints,sha256,write_json
items=[{'number':1,'title':'运动学：坐标、参考系与约束','volume':'mechanics'}]
print(compile_pdf('chapter-01-sample','第01章　运动学：坐标、参考系与约束',items,'高中物理竞赛二轮讲义_第01章_运动学_审阅样章.pdf',True))
work=BOOK/'build/chapter-01-training-sample';work.mkdir(exist_ok=True)
tex=work/'main.tex'
src=wrapper('第01章　运动学分层训练（无解答）',items,False)
src=src.replace(r'\begin{document}',r'\def\rOneExercisesOnly{}'+'\n'+r'\begin{document}')
tex.write_text(src)
record=work/'artifact.json';write_json(record,dict(status='building',items=items,successful_compile_passes=0))
before=fingerprints(items)
command=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(tex)]
for n in (1,2):
    with (work/f'compile-pass-{n}.log').open('w') as log:subprocess.run(command,cwd=BOOK,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(f'training: pass {n}/2',flush=True)
assert before==fingerprints(items)
subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True)
write_json(record,dict(status='built_not_reviewed',items=items,mode='questions_only',inputs=before,successful_compile_passes=2,pdf_sha256=sha256(work/'main.pdf'),output_name='高中物理竞赛二轮训练_第01章_运动学_无解答.pdf'))
