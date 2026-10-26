from pathlib import Path
import hashlib,json,zipfile,subprocess,re
import fitz
H=Path(__file__).resolve().parent;B=H.parents[1];work=H/'bundle-compile';work.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=json.loads((H/'package_checks.json').read_text());archive=H/record['path'];assert sha(archive)==record['sha256']
with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        p=Path(name);assert not p.is_absolute() and '..' not in p.parts
    z.extractall(work)
results={}
for entry,tag in [('main','chapter-26-sample'),('training','chapter-26-training-sample')]:
    cmd=[str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error',entry+'.tex']
    with (work/(entry+'-compile.log')).open('w') as out:subprocess.run(cmd,cwd=work,stdout=out,stderr=subprocess.STDOUT,check=True)
    pdf=work/(entry+'.pdf');subprocess.run(['qpdf','--check',str(pdf)],stdout=subprocess.DEVNULL,check=True)
    log=(work/(entry+'.log')).read_text()
    assert not re.findall(r'Warning:|Overfull|Underfull|Missing character|multiply defined',log)
    actual=fitz.open(pdf);expected=fitz.open(B/'build'/tag/'main.pdf')
    text='\n'.join(p.get_text() for p in actual);reference='\n'.join(p.get_text() for p in expected)
    assert len(actual)==len(expected) and text==reference,'Standalone source differs from reviewed output'
    results[entry]=dict(status='passed',pages=len(actual),pdf_sha256=sha(pdf),same_text_as_reviewed=True,
        text_sha256=hashlib.sha256(text.encode()).hexdigest())
(H/'bundle_compile_checks.json').write_text(json.dumps(dict(status='passed',zip_sha256=sha(archive),entry_points=results),ensure_ascii=False,indent=2)+'\n')
print('Both actual ZIP entry points compiled independently; page counts and extracted text match reviewed PDFs.')

