from pathlib import Path
import sys,json,subprocess,concurrent.futures
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import wrapper
from quality import fingerprints,sha256,write_json
book=json.loads((B/'book.json').read_text())
scope={str(x['number']):x for x in book['chapters'] if x['number'] in (26,27,28)}
scope.update({x['id']:x for x in book['advanced_units'] if x['id'] in ('H1','H2','H3','H4','H5','H6')})
def build(key):
    item=scope[key];prefix='unit-'+key.lower() if key.startswith('H') else 'chapter-'+key
    title=(key+'　' if key.startswith('H') else '第'+key+'章　')+item['title']
    for mode in ('sample','training-sample'):
        work=B/'build'/(prefix+'-'+mode);work.mkdir(parents=True,exist_ok=True)
        source=wrapper(title+('训练（无解答）' if mode=='training-sample' else ''),[item],mode=='sample')
        if mode=='training-sample':source=source.replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
        (work/'main.tex').write_text(source)
        before=fingerprints([item]);write_json(work/'artifact.json',dict(status='building',items=[item],successful_compile_passes=0))
        cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error','-synctex=1',f'-outdir={work}',str(work/'main.tex')]
        for n in (1,2):
            with (work/f'compile-pass-{n}.log').open('w') as out:
                rc=subprocess.run(cmd,cwd=B,stdout=out,stderr=subprocess.STDOUT).returncode
            if rc:
                log=(work/f'compile-pass-{n}.log').read_text(errors='replace')
                print(key,mode,'FAILED',log[-2500:],flush=True);raise RuntimeError(key+' compile failed')
        assert before==fingerprints([item]),key+' source changed during build'
        subprocess.run(['qpdf','--check',str(work/'main.pdf')],check=True,stdout=subprocess.DEVNULL)
        write_json(work/'artifact.json',dict(status='built_not_reviewed',items=[item],successful_compile_passes=2,inputs=before,pdf_sha256=sha256(work/'main.pdf'),mode='questions_only' if mode=='training-sample' else 'lecture'))
        print(key,mode,'BUILT',flush=True)
if __name__=='__main__':
    keys=sys.argv[1:] or list(scope)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(build,keys):pass
