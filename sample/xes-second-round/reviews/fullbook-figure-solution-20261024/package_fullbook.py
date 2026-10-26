"""Create portable editable source packages and compile every extracted entry point."""
from pathlib import Path
import sys,re,json,zipfile,hashlib,subprocess,concurrent.futures,time
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(R));from build_scope import scope,work_for as single_work
from build_aggregates import jobs as aggregate_jobs,work_for as aggregate_work,source_for as aggregate_source
sys.path.insert(0,str(B/'tools'));from quality import input_paths,fingerprints,sha256,write_json
PKG=R/'packages';PKG.mkdir(exist_ok=True)
PLUGIN=Path('/Users/dongxingxi/.codex/plugins/cache/openai-bundled/latex/0.2.8')
def job_for(tag):
 if tag in scope:
  item=scope[tag];name=(tag+'_'+item['title'])if tag.startswith('H')else'第'+tag+'章'
  return {'items':[item],'filename':name+'_可编辑TeX与TikZ源码.zip','entries':{'main.tex':single_work(tag,'lecture'),'training.tex':single_work(tag,'training')}}
 job=aggregate_jobs()[tag]
 return {'items':job['items'],'filename':job['filename'].replace('.pdf','_可编辑TeX与TikZ源码.zip'),'entries':{'main.tex':aggregate_work(tag)}}
def package(tag):
 job=job_for(tag);files={}
 for p in input_paths(job['items']):
  if p.suffix=='.py':continue
  files[str(p.relative_to(B))]=p.read_bytes()
 owners={a['id'].lower()if a.get('kind')=='advanced'else f"ch{a['number']:02}"for a in job['items']}
 # Retain attribution and all data next to any explicitly reused shared table.
 owners.update(p.relative_to(B/'assets').parts[0]for p in input_paths(job['items'])if p.is_relative_to(B/'assets'))
 for owner in owners:
  for p in (B/'assets'/owner).rglob('*'):
   if not p.is_file()or p.name=='side-step-provenance.md':continue
   files[str(p.relative_to(B))]=p.read_bytes()
 for entry,work in job['entries'].items():
  artifact=json.loads((work/'artifact.json').read_text())
  if artifact['status']=='building':
   # Source packaging can overlap a long aggregate build.  The exact wrapper
   # and every input are frozen here; verification still waits for the final
   # successful project artifact and compares the clean extracted compilation.
   assert tag in aggregate_jobs(),tag
   assert (work/'main.tex').read_text()==aggregate_source(aggregate_jobs()[tag]),tag
  else:
   assert artifact['inputs']==fingerprints(job['items']),tag
  files[entry]=(work/'main.tex').read_text().replace(str(B)+'/', '').encode()
 files['README.md']=('''# 高中物理竞赛二轮讲义：可编辑源码

本包保留题干、完整解答及可编辑的TikZ图源。main.tex为含详解讲义入口；若同时提供training.tex，它是无解答训练入口。章节源在chapters/或advanced/，公共版式在style.tex，绘图数据及资源说明在assets/。

请从本目录编译入口文件，使用XeLaTeX及完整的ctex、TikZ、pgfplots、unicode-math环境。可运行latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex；训练入口将文件名改为training.tex。中文字体在style.tex中设置，可按本机已安装字体替换。

源码使用包内相对路径。每个交付入口均须在本包实际解压后编译，并与对应讲义的页数、逐页文字及页面图像核对；核验完成记录保存在随书交付清单。
''').encode()
 for name,value in list(files.items()):
  if name.endswith('.tex'):
   value=value.replace((str(B)+'/').encode(),b'');files[name]=value
   assert str(B).encode()not in value,(tag,name)
 archive=PKG/job['filename']
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,value in sorted(files.items()):
   info=zipfile.ZipInfo(name,(2026,10,26,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,value)
 with zipfile.ZipFile(archive)as z:assert z.testzip()is None
 record={'status':'packaged_not_verified','tag':tag,'filename':archive.name,'sha256':sha256(archive),'inputs':fingerprints(job['items']),'source_manifest':{n:hashlib.sha256(v).hexdigest()for n,v in files.items()},'entry_points':list(job['entries'])}
 write_json(PKG/(tag+'-package.json'),record);print(tag,'PACKAGED',len(files),flush=True)
def compile_package(tag):
 job=job_for(tag);record=json.loads((PKG/(tag+'-package.json')).read_text());archive=PKG/record['filename']
 assert sha256(archive)==record['sha256']and record['inputs']==fingerprints(job['items'])
 for entry,project_work in job['entries'].items():
  portable=(project_work/'main.tex').read_text().replace(str(B)+'/', '').encode()
  assert hashlib.sha256(portable).hexdigest()==record['source_manifest'][entry],(tag,entry,'wrapper changed after packaging')
 work=R/'bundle-compiles'/tag/record['sha256'][:12];work.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(archive)as z:
  assert all(not Path(n).is_absolute()and'..'not in Path(n).parts for n in z.namelist());z.extractall(work)
 rows={}
 for entry,project_work in job['entries'].items():
  name=Path(entry).stem;out=work/'build'/name;receipt=PKG/(tag+'-'+record['sha256'][:12]+'-'+name+'-compiler.json')
  cmd=[sys.executable,str(PLUGIN/'scripts/compile_latex.py'),str(work/entry),'--compiler','texlive','--engine','xelatex','--output-directory',str(out),'--json']
  result=subprocess.run(cmd,cwd=PLUGIN,capture_output=True,text=True);receipt.write_text(result.stdout)
  assert result.returncode==0,(tag,entry,result.stdout[-1800:],result.stderr[-1200:])
  data=json.loads(result.stdout);pdf=Path(data['pdfPath']);reference=project_work/'main.pdf'
  waiting=False
  while True:
   try: project_artifact=json.loads((project_work/'artifact.json').read_text())
   except json.JSONDecodeError:time.sleep(1);continue
   if project_artifact['status']!='building':break
   if not waiting:print(tag,entry,'CLEAN COMPILE COMPLETE; WAITING FOR PROJECT BUILD',flush=True);waiting=True
   time.sleep(2)
  assert project_artifact['inputs']==record['inputs']==fingerprints(job['items']),tag
  assert project_artifact['successful_compile_passes']>=2 and project_artifact['pdf_sha256']==sha256(reference),tag
  portable=(project_work/'main.tex').read_text().replace(str(B)+'/', '').encode()
  assert hashlib.sha256(portable).hexdigest()==record['source_manifest'][entry],(tag,entry,'wrapper changed during compilation')
  d=fitz.open(pdf);ref=fitz.open(reference);assert len(d)==len(ref),(tag,entry,'page mismatch')
  assert [p.get_text()for p in d]==[p.get_text()for p in ref],(tag,entry,'text mismatch')
  log=pdf.with_suffix('.log').read_text(errors='replace')
  assert not re.search(r'Warning:|Overfull|Underfull|Missing character|multiply defined',log),(tag,entry,'warnings')
  mismatch=[]
  for i,(p,q)in enumerate(zip(d,ref),1):
   a=p.get_pixmap(dpi=96,alpha=False);b=q.get_pixmap(dpi=96,alpha=False)
   if a.width!=b.width or a.height!=b.height or a.samples!=b.samples:mismatch.append(i)
  assert not mismatch,(tag,entry,'pixel mismatch',mismatch)
  subprocess.run(['qpdf','--check',str(pdf)],check=True,stdout=subprocess.DEVNULL)
  rows[entry]={'status':'passed','pages':len(d),'pdf_sha256':sha256(pdf),'project_pdf_sha256':sha256(reference),'same_text':True,'identical_rendered_pages':len(d),'compiler_receipt':receipt.name,'compiler_receipt_sha256':sha256(receipt)}
  print(tag,entry,'EXTRACTED COMPILE VERIFIED',len(d),flush=True)
 record['status']='passed';record['compile_checks']=rows;write_json(PKG/(tag+'-package.json'),record)
def seal_receipts(tag):
 record=__import__('json').loads((PKG/(tag+'-package.json')).read_text())
 assert record['status']=='passed',tag
 work=R/'bundle-compiles'/tag/record['sha256'][:12]
 for entry,row in record['compile_checks'].items():
  name=Path(entry).stem;receipt=PKG/(tag+'-'+record['sha256'][:12]+'-'+name+'-compiler.json')
  old=PKG/(tag+'-'+name+'-compiler.json')
  data=None
  for candidate in [receipt,old]:
   if not candidate.exists():continue
   trial=json.loads(candidate.read_text())
   if trial.get('exitCode')==0 and str(work)in trial.get('rootFile',''):
    data=trial;break
  if data is None:
   # An older, concurrently retiring attempt may have overwritten its legacy
   # receipt name. Recover the successful run from this exact package's cache;
   # do not reuse a receipt from another archive revision.
   out=work/'build'/name
   result=subprocess.run([sys.executable,str(PLUGIN/'scripts/compile_latex.py'),str(work/entry),'--compiler','texlive','--engine','xelatex','--output-directory',str(out),'--json'],cwd=PLUGIN,capture_output=True,text=True)
   assert result.returncode==0,(tag,entry,result.stderr)
   data=json.loads(result.stdout)
  assert data['exitCode']==0 and str(work)in data['rootFile'],(tag,entry)
  assert sha256(Path(data['pdfPath']))==row['pdf_sha256'],(tag,entry,'receipt PDF mismatch')
  write_json(receipt,data)
  row['compiler_receipt']=receipt.name;row['compiler_receipt_sha256']=sha256(receipt)
 write_json(PKG/(tag+'-package.json'),record);print(tag,'RECEIPTS SEALED',flush=True)
if __name__=='__main__':
 mode=sys.argv[1];tags=sys.argv[2:]or list(scope)+list(aggregate_jobs())
 if mode=='package':
  for tag in tags:package(tag)
 elif mode=='compile':
  with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(compile_package,tags))
 elif mode=='seal-receipts':
  for tag in tags:seal_receipts(tag)
