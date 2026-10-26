from pathlib import Path
import sys,json,hashlib,zipfile,subprocess
import fitz
H=Path(__file__).resolve().parent;B=H.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import fingerprints,sha256,artifact_errors
info=json.loads((B/'book.json').read_text())['chapters'];records={}
numbers=[int(x) for x in sys.argv[1:]] or list(range(20,25))
for k in numbers:
 item=next(x for x in info if x['number']==k);payload={}
 for kind in ['sample','training-sample']:assert not artifact_errors(B/'build'/f'chapter-{k}-{kind}')
 paths=fingerprints([item])
 for name in paths:
  if name.startswith(('chapters/','assets/')) or name in ['style.tex','book.json']:
   payload[name]=(B/name).read_bytes()
 for kind,name in [('sample','main.tex'),('training-sample','training.tex')]:
  payload[name]=(B/'build'/f'chapter-{k}-{kind}'/'main.tex').read_text().replace(str(B)+'/', '').encode()
 readme=f'# 第{k}章《{item["title"]}》可编辑源码\n\n2026-10-23图文与解答复查修订版。\n\n使用XeLaTeX（或latexmk -xelatex）编译main.tex得到含详解讲义，编译training.tex得到无解答训练。\n\n保留章节TeX及全部TikZ/PGFPlots源码；第23章附带CIE数据和TikZ路径资源。图中辅助虚线须结合图注阅读。\n\n源包采用项目原有字体配置；请在已配置同样中文字体的环境中编译。source-manifest.json记录源文件哈希。全书仍未完成，此包只包含本章。\n'
 payload['README.md']=readme.encode();manifest={n:hashlib.sha256(d).hexdigest() for n,d in payload.items()}
 payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
 archive=H/f'第{k}章_可编辑TeX与TikZ源码.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for n,d in payload.items():
   zi=zipfile.ZipInfo(n,date_time=(2026,10,23,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,d)
 root=H/f'bundle-compile/ch{k}';root.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  for n,d in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==d
  z.extractall(root)
 result={}
 for entry,kind in [('main','sample'),('training','training-sample')]:
  with (root/f'{entry}-compile.log').open('w') as log:
   subprocess.run([str(Path.home()/'.local/bin/latexmk'),'-g','-norc','-xelatex','-interaction=nonstopmode','-halt-on-error',entry+'.tex'],cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
  pdf=root/f'{entry}.pdf';subprocess.run(['qpdf','--check',str(pdf)],stdout=subprocess.DEVNULL,check=True)
  a=fitz.open(pdf);b=fitz.open(B/'build'/f'chapter-{k}-{kind}'/'main.pdf')
  ta='\n'.join(p.get_text() for p in a);tb='\n'.join(p.get_text() for p in b)
  assert len(a)==len(b) and ta==tb,f'Bundle text differs: {k} {entry}'
  result[entry]=dict(status='passed',pages=len(a),same_text_as_reviewed=True,text_sha256=hashlib.sha256(ta.encode()).hexdigest())
 rec=dict(status='passed',path=archive.name,sha256=sha256(archive),files=len(payload),source_manifest=manifest,entry_points=result)
 (H/f'chapter{k}_package_checks.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
 print('Independent editable ZIP compile passed:',k,len(payload),'files',flush=True)
