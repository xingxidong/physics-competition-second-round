from pathlib import Path
import sys,subprocess,concurrent.futures
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from build import compile_pdf,wrapper
from quality import fingerprints,sha256,write_json
names=['运动学','动力学','静力学','简谐振动']
def build(n):
 name=names[n-1];items=[{'number':n,'title':name,'volume':'mechanics'}]
 compile_pdf(f'chapter-{n:02}-sample',f'第{n:02}章　{name}',items,f'高中物理竞赛二轮讲义_第{n:02}章_{name}_含详解.pdf',True)
 w=BOOK/f'build/chapter-{n:02}-training-sample';w.mkdir(exist_ok=True)
 macro='rOneExercisesOnly' if n==1 else 'rTwoExercisesOnly'
 src=wrapper(f'第{n:02}章　{name}训练（无解答）',items,False).replace(r'\begin{document}',f'\\def\\{macro}{{}}\n'+r'\begin{document}')
 (w/'main.tex').write_text(src);before=fingerprints(items)
 write_json(w/'artifact.json',dict(status='building',items=items,successful_compile_passes=0))
 cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={w}',str(w/'main.tex')]
 for j in (1,2):
  with (w/f'compile-pass-{j}.log').open('w') as log:subprocess.run(cmd,cwd=BOOK,stdout=log,stderr=subprocess.STDOUT,check=True)
 assert before==fingerprints(items)
 subprocess.run(['qpdf','--check',str(w/'main.pdf')],check=True)
 write_json(w/'artifact.json',dict(status='built_not_reviewed',items=items,inputs=before,successful_compile_passes=2,pdf_sha256=sha256(w/'main.pdf'),mode='questions_only'))
 print(f'chapter {n} both built',flush=True)
if __name__=='__main__':
 selected=list(map(int,sys.argv[1:])) or list(range(1,5))
 with concurrent.futures.ThreadPoolExecutor(max_workers=min(4,len(selected))) as pool:list(pool.map(build,selected))
