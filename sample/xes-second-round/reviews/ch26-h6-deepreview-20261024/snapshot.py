from pathlib import Path
import hashlib,json,shutil,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (R/'baseline.json').exists(),'refuse to replace initial snapshot'
alltex=list((B/'chapters').glob('*.tex'))+list((B/'advanced').glob('*.tex'))+[B/'book.json',B/'style.tex',B/'tools/build.py']
targets=[p for p in (B/'advanced').glob('*.tex')if re.match(r'h[3-6](?:-|\.tex)',p.name)]
outputs=[p for p in (W/'output/pdf/二轮').rglob('*')if p.suffix.lower()in{'.pdf','.zip'}]
updated=[p for p in outputs if p.parent==O and re.search(r'(?:_H[3-6]_|^H[3-6]_)',p.name)]
meta=[B/'chapter_status.json',W/'README.md',B/'README.md',O/'README.md',O/'H5—H6交付清单.md']
meta += [p for n in range(3,7)for p in [B/f'reviews/unit-h{n}-sample.json',O/f'H{n}交付清单.md']]
before=dict(sources={str(p.relative_to(W)):sha(p)for p in alltex},
 outputs={str(p.relative_to(W)):sha(p)for p in outputs},
 metadata={str(p.relative_to(W)):sha(p)for p in meta if p.exists()},
 target_sources=[str(p.relative_to(W))for p in targets],target_outputs=[str(p.relative_to(W))for p in updated])
for p in targets+updated+meta:
 if not p.exists():continue
 dest=R/'previous'/p.relative_to(W);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(R/'baseline.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n')
print('Snapshot:',len(targets),'editable chapter sources;',len(updated),'current PDF/ZIP files archived; all other source and output hashes protected.')

