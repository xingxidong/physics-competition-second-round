"""Compile portable source entry points with the LaTeX skill runtime."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import zipfile
import fitz

H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
package=json.loads((H/'package_checks.json').read_text())['packages'][0]
archive=H/package['path'];assert sha(archive)==package['sha256']
root=H/'bundle-compile'/package['sha256'][:12]
root.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
    z.extractall(root)
plugin=Path('/Users/dongxingxi/.codex/plugins/cache/openai-bundled/latex/0.2.8')
results={}
normalize=lambda t:re.sub(r'\s+','',t)
for n,training in [(1,True),(3,False),(6,True),(18,False),(25,False),(26,False)]:
    stem='training' if training else 'main'
    entry=f'{stem}-ch{n:02d}'
    out=root/'build'/entry
    cmd=[sys.executable,str(plugin/'scripts/compile_latex.py'),str(root/f'{entry}.tex'),
         '--compiler','texlive','--engine','xelatex','--output-directory',str(out),'--json']
    p=subprocess.run(cmd,cwd=plugin,capture_output=True,text=True)
    (H/f'{entry}-bundle-compiler.json').write_text(p.stdout)
    if p.returncode:
        print('Bundle compile failed',entry, p.stderr[-1200:])
        raise SystemExit(p.returncode)
    data=json.loads(p.stdout);pdf=Path(data['pdfPath']);assert pdf.is_file()
    tag=f'chapter-{n:02d}-'+('training-sample' if training else 'sample')
    reviewed=B/'build/knowledge-pedagogy-20261023'/tag/'main.pdf'
    left=fitz.open(pdf);right=fitz.open(reviewed)
    same=normalize(''.join(p.get_text() for p in left))==normalize(''.join(p.get_text() for p in right))
    assert same,(entry,'PDF text differs from checked project build')
    results[entry]=dict(status='passed',pages=len(left),same_text_as_checked_pdf=True,
                        pdf_sha256=sha(pdf),project_pdf_sha256=sha(reviewed))
    print('Portable bundle passed:',entry,len(left),'pages',flush=True)
(H/'bundle_checks.json').write_text(json.dumps(dict(status='passed',zip_sha256=sha(archive),
    extracted_source_root=str(root),entry_points=results),ensure_ascii=False,indent=2)+'\n')
