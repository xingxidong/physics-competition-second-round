from pathlib import Path
import json,hashlib,zipfile,subprocess,sys,re
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
z=json.loads((R/'package_checks.json').read_text());archive=R/z['path'];assert sha(archive)==z['sha256']
work=R/'bundle-compile'/z['sha256'][:12];work.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive)as f:
    for n in f.namelist():assert not Path(n).is_absolute()and'..'not in Path(n).parts
    f.extractall(work)
plugin=Path('/Users/dongxingxi/.codex/plugins/cache/openai-bundled/latex/0.2.8')
results={}
for name,tag in [('main','chapter-27-sample'),('training','chapter-27-training-sample')]:
    out=work/'build'/name
    command=[sys.executable,str(plugin/'scripts/compile_latex.py'),str(work/(name+'.tex')),'--compiler','texlive','--engine','xelatex','--output-directory',str(out),'--json']
    p=subprocess.run(command,cwd=plugin,capture_output=True,text=True)
    (R/(name+'-bundle-compiler.json')).write_text(p.stdout)
    assert not p.returncode,(name,p.stderr[-1000:],p.stdout[-1000:])
    data=json.loads(p.stdout);pdf=Path(data['pdfPath']);assert pdf.exists()
    log=pdf.with_suffix('.log').read_text();assert not re.search(r'Warning:|Overfull|Underfull|Missing character|multiply defined',log)
    actual=fitz.open(pdf);reference=fitz.open(B/'build'/tag/'main.pdf')
    text='\n'.join(p.get_text()for p in actual);expected='\n'.join(p.get_text()for p in reference)
    assert len(actual)==len(reference)and text==expected,'Portable source output differs'
    subprocess.run(['qpdf','--check',str(pdf)],check=True,stdout=subprocess.DEVNULL)
    results[name]=dict(status='passed',pages=len(actual),pdf_sha256=sha(pdf),same_text_as_reviewed=True,project_pdf_sha256=sha(B/'build'/tag/'main.pdf'))
    print('Portable ZIP passed:',name,len(actual),'pages',flush=True)
(R/'bundle_compile_checks.json').write_text(json.dumps(dict(status='passed',zip_sha256=sha(archive),entry_points=results),ensure_ascii=False,indent=2)+'\n')
