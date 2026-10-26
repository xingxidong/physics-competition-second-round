"""Build all six volumes, the main syllabus, and the combined full book."""
from pathlib import Path
import sys,json,subprocess,concurrent.futures
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import wrapper,source_for_item,VOLUME_NAMES
from quality import fingerprints,sha256,write_json
book=json.loads((B/'book.json').read_text())
def jobs():
 out={}
 for volume,title in VOLUME_NAMES.items():
  pool=book['advanced_units']if volume=='advanced'else book['chapters']
  out['volume-'+volume]={'title':title.replace('_','　'),'items':[a for a in pool if a['volume']==volume],'filename':'高中物理竞赛二轮讲义_'+title+'.pdf'}
 out['main']={'title':'主线第1—28章','items':book['chapters'],'filename':'高中物理竞赛二轮讲义_主线全册.pdf'}
 out['complete']={'title':'主线与高阶深化','items':book['chapters']+book['advanced_units'],'filename':'高中物理竞赛二轮讲义_主线与高阶深化.pdf'}
 return out
def work_for(tag):return B/'build'/('fullbook-agg-'+tag)
def source_for(job):
 text=wrapper(job['title'],job['items'],True)
 if len(job['items'])>20:
  # The main books exceed 999 pages.  Reserve enough width for all four
  # page-number digits in the TOC, including the chapter entries.
  text=text.replace(r'\begin{document}',r'\makeatletter'+'\n'+r'\renewcommand{\@pnumwidth}{2.8em}'+'\n'+r'\renewcommand{\@tocrmarg}{3.8em}'+'\n'+r'\makeatother'+'\n'+r'\begin{document}')
 # Keep each chapter's local box styles from leaking into later chapters.
 # Flush its final page while its own definitions are still in scope.
 for item in job['items']:
  needle=r'\input{'+source_for_item(item).as_posix()+'}'
  text=text.replace(needle,'\\begingroup\n'+needle+'\n\\clearpage\n\\endgroup')
 return text
def build(tag):
 job=jobs()[tag];work=work_for(tag);work.mkdir(parents=True,exist_ok=True)
 (work/'main.tex').write_text(source_for(job));before=fingerprints(job['items'])
 write_json(work/'artifact.json',dict(status='building',items=job['items'],successful_compile_passes=0))
 cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(work/'main.tex')]
 for n in [1,2]:
  with(work/f'compile-pass-{n}.log').open('w')as out:rc=subprocess.run(cmd,cwd=B,stdout=out,stderr=subprocess.STDOUT).returncode
  if rc:
   text=(work/f'compile-pass-{n}.log').read_text(errors='replace');print(tag,'FAILED',text[-2200:],flush=True);raise RuntimeError(tag+' failed')
  print(tag,'pass',n,'done',flush=True)
 assert before==fingerprints(job['items']),tag+' source changed during build'
 subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
 write_json(work/'artifact.json',dict(status='built_not_reviewed',items=job['items'],successful_compile_passes=2,inputs=before,pdf_sha256=sha256(work/'main.pdf'),chapter_layout_isolated=True,output_name=job['filename']))
 print(tag,'BUILT',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(build,sys.argv[1:]or list(jobs())))
