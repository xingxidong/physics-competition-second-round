from pathlib import Path
import sys,subprocess
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from build import compile_pdf,wrapper
from quality import fingerprints,sha256,write_json
items=[{'number':19,'title':'麦克斯韦方程与电磁波','volume':'electromagnetism'}]
print(compile_pdf('chapter-19-sample','第19章　麦克斯韦方程与电磁波',items,'高中物理竞赛二轮讲义_第19章_麦克斯韦方程与电磁波_含详解.pdf',True))
work=BOOK/'build/chapter-19-training-sample';work.mkdir(exist_ok=True)
tex=work/'main.tex';src=wrapper('第19章　麦克斯韦方程与电磁波训练（无解答）',items,False)
src=src.replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
tex.write_text(src);before=fingerprints(items)
write_json(work/'artifact.json',dict(status='building',items=items,successful_compile_passes=0))
cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(tex)]
for n in (1,2):
 with (work/f'compile-pass-{n}.log').open('w') as log:subprocess.run(cmd,cwd=BOOK,stdout=log,stderr=subprocess.STDOUT,check=True)
 print(f'training pass {n}/2',flush=True)
assert before==fingerprints(items)
subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True)
write_json(work/'artifact.json',dict(status='built_not_reviewed',items=items,inputs=before,successful_compile_passes=2,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only'))
