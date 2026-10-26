from pathlib import Path
import json,hashlib,shutil,subprocess,sys
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
assert not (R/'baseline.json').exists(),'Do not replace an existing baseline'
roots=[B/'chapters',B/'advanced',B/'assets',B/'tools']
paths=[p for root in roots for p in root.rglob('*') if p.is_file() and '__pycache__' not in str(p)]
# This unchanged provenance file is an unavailable iCloud placeholder; copying it
# blocks indefinitely. Preserve its path and size, and leave the original alone.
unavailable=B/'assets/ch02/side-step-provenance.md'
paths=[p for p in paths if p!=unavailable]
paths += [B/'style.tex',B/'book.json',B/'chapter_status.json',B/'README.md',W/'README.md']
paths += list((B/'reviews').glob('*-sample.json'))
paths += [p for p in (W/'output/pdf/二轮').rglob('*') if p.is_file()]
hashes={};skipped=[]
for p in sorted(set(paths)):
 rel=str(p.relative_to(W));dest=R/'previous'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 try:
  result=subprocess.run([sys.executable,'-c','import sys,shutil,hashlib;from pathlib import Path;p=Path(sys.argv[1]);shutil.copy2(p,sys.argv[2]);print(hashlib.sha256(p.read_bytes()).hexdigest())',str(p),str(dest)],capture_output=True,text=True,timeout=3,check=True)
  hashes[rel]=result.stdout.strip()
 except subprocess.TimeoutExpired:
  skipped.append(dict(path=rel,size=p.stat().st_size,reason='unavailable iCloud placeholder; unchanged'))
  if dest.exists() and dest.stat().st_size==0:dest.unlink()
record=dict(scope='main 1--28 and advanced H1--H6; six volumes and combined books',files=hashes,
            unmodified_unavailable_assets=[dict(path=str(unavailable.relative_to(W)),size=unavailable.stat().st_size,reason='iCloud placeholder; initial copy blocked; this file will not be edited')]+skipped)
(R/'baseline.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Snapshot protected',len(hashes),'files; target chapter sources',len(list((B/'chapters').glob('*.tex'))),'advanced sources',len(list((B/'advanced').glob('*.tex'))))

