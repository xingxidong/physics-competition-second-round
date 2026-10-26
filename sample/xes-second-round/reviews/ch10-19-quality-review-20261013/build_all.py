from pathlib import Path
import sys,subprocess,json,concurrent.futures
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];sys.path.insert(0,str(BOOK/'tools'))
from build import compile_pdf,wrapper
from quality import fingerprints,sha256,write_json
book=json.loads((BOOK/'book.json').read_text());items={x['number']:x for x in book['chapters']}
def run(n):
 item=items[n];ls=[item];title=item['title']
 compile_pdf(f'chapter-{n:02d}-sample',f'第{n}章　{title}',ls,f'高中物理竞赛二轮讲义_第{n:02d}章_{title}_含详解.pdf',True)
 work=BOOK/f'build/chapter-{n:02d}-training-sample';work.mkdir(exist_ok=True)
 src=wrapper(f'第{n}章　{title}训练（无解答）',ls,False).replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
 tex=work/'main.tex';tex.write_text(src);before=fingerprints(ls)
 write_json(work/'artifact.json',dict(status='building',items=ls,successful_compile_passes=0))
 cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(tex)]
 for p in (1,2):
  with (work/f'compile-pass-{p}.log').open('w') as log:subprocess.run(cmd,cwd=BOOK,stdout=log,stderr=subprocess.STDOUT,check=True)
 assert before==fingerprints(ls)
 subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
 write_json(work/'artifact.json',dict(status='built_not_reviewed',items=ls,inputs=before,successful_compile_passes=2,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only'))
 print(f'CHAPTER {n} BOTH BUILT',flush=True)
 return n
requested=list(map(int,sys.argv[1:])) or list(range(10,20))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 futures={pool.submit(run,n):n for n in requested}
 for future in concurrent.futures.as_completed(futures):
  try:future.result()
  except Exception as e:print('FAILED',futures[future],e,flush=True);raise
