from pathlib import Path
import sys,json,zipfile,hashlib,subprocess,concurrent.futures
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(B/'tools'))
from build_scope import scope
from quality import sha256,write_json
def package(key):
    item=scope[key];prefix='unit-'+key.lower() if key.startswith('H') else 'chapter-'+key
    dest=R/key;meta=json.loads((B/'reviews'/(prefix+'-sample.json')).read_text())
    archive=W/meta['editable_source']['path'];out=dest/archive.name
    with zipfile.ZipFile(archive) as z:files={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
    folder='advanced' if key.startswith('H') else 'chapters';glob=key.lower()+'*.tex' if key.startswith('H') else 'ch'+key+'*.tex'
    for p in sorted((B/folder).glob(glob)):files[str(p.relative_to(B))]=p.read_bytes()
    for n in list(files):
        if n.startswith('assets/') and (B/n).is_file():files[n]=(B/n).read_bytes()
    files['style.tex']=(B/'style.tex').read_bytes();files['book.json']=(B/'book.json').read_bytes()
    for name,mode in [('main','sample'),('training','training-sample')]:
        files[name+'.tex']=(B/'build'/(prefix+'-'+mode)/'main.tex').read_text().replace(str(B)+'/', '').encode()
    files['README.md']=('''# 可编辑竞赛讲义源码

本包对应2026-10-24图文与详解复核版。保留全部题目和分问，题图、解图均为可编辑TikZ；知识讲解补充推导，解答引用图中符号和边界。
main.tex 为含详解讲义入口，training.tex 为无解答训练入口。章节源在 chapters/ 或 advanced/，公共样式在 style.tex；assets/ 中的数据及许可证随包保留。

在本目录运行 XeLaTeX，建议用 latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex；训练版将 main.tex 改为 training.tex。需要完整中文LaTeX环境、ctex、TikZ、pgfplots与unicode-math，以及macOS中文字体（样式中的字体可按本机环境替换）。
源码不依赖原工程的绝对路径。两个入口均已实际解压编译，与交付PDF核对页数和逐页文本。

本包仅对应这一章或单元的审阅样章，不代表全书总册已经出版验收。
''').encode()
    for n,data in files.items():
        if n.endswith('.tex'):assert str(B).encode() not in data,n
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,data in sorted(files.items()):
            info=zipfile.ZipInfo(n,(2026,10,24,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    record=dict(status='passed',path=out.name,sha256=sha256(out),files=len(files),source_manifest={n:hashlib.sha256(v).hexdigest() for n,v in files.items()},entry_points=['main.tex','training.tex'])
    write_json(dest/'package_checks.json',record);print(key,'packaged',len(files),flush=True)
    return record
def compile_bundle(key):
    item=scope[key];prefix='unit-'+key.lower() if key.startswith('H') else 'chapter-'+key
    dest=R/key;record=json.loads((dest/'package_checks.json').read_text());archive=dest/record['path']
    work=dest/'bundle-compile'/record['sha256'][:12];work.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());z.extractall(work)
    plugin=Path('/Users/dongxingxi/.codex/plugins/cache/openai-bundled/latex/0.2.8')
    results={}
    for name,mode in [('main','sample'),('training','training-sample')]:
        cmd=[sys.executable,str(plugin/'scripts/compile_latex.py'),str(work/(name+'.tex')),'--compiler','texlive','--engine','xelatex','--output-directory',str(work/'build'/name),'--json']
        p=subprocess.run(cmd,cwd=plugin,capture_output=True,text=True);(dest/(name+'-bundle-compiler.json')).write_text(p.stdout)
        assert p.returncode==0,(key,name,p.stdout[-1200:],p.stderr[-1200:])
        data=json.loads(p.stdout);pdf=Path(data['pdfPath']);ref=B/'build'/(prefix+'-'+mode)/'main.pdf'
        D=fitz.open(pdf);A=fitz.open(ref)
        assert len(D)==len(A) and [p.get_text() for p in D]==[p.get_text() for p in A],(key,name,'portable mismatch')
        import re
        assert not re.search(r'Warning:|Overfull|Underfull|Missing character|multiply defined',pdf.with_suffix('.log').read_text()),(key,name,'log warnings')
        subprocess.run(['qpdf','--check',str(pdf)],check=True,stdout=subprocess.DEVNULL)
        results[name]=dict(status='passed',pages=len(D),pdf_sha256=sha256(pdf),same_text_as_reviewed=True,project_pdf_sha256=sha256(ref))
        print(key,name,'portable verified',len(D),flush=True)
    write_json(dest/'bundle_compile_checks.json',dict(status='passed',zip_sha256=sha256(archive),entry_points=results))
if __name__=='__main__':
    args=sys.argv[1:];mode=args.pop(0);keys=args or list(scope)
    if mode=='package':
        for k in keys:package(k)
    elif mode=='compile':
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(compile_bundle,keys))
