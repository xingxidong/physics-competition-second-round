from pathlib import Path
import hashlib,json,shutil,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (R/'baseline_extended.json').exists(),'refuse baseline overwrite'
targets=list((B/'advanced').glob('h[1-6]*.tex'))+[p for p in (B/'chapters').glob('ch*.tex')if re.match(r'ch(?:26|27|28)(?:-|\.tex)',p.name)]
alltex=list((B/'chapters').glob('*.tex'))+list((B/'advanced').glob('*.tex'))+[B/'book.json',B/'style.tex',B/'tools/build.py']
outputs=[p for p in (W/'output/pdf/二轮').rglob('*')if p.suffix.lower()in{'.pdf','.zip'}]
updated=[p for p in outputs if p.parent==O and re.search(r'(?:_H[1-6]_|^H[1-6]_|第(?:26|27|28)章)',p.name)]
meta=[B/'chapter_status.json',W/'README.md',B/'README.md',O/'README.md',O/'H5—H6交付清单.md']
meta += [p for n in range(1,7)for p in [B/f'reviews/unit-h{n}-sample.json',O/f'H{n}交付清单.md']]
meta += [p for n in range(26,29)for p in [B/f'reviews/chapter-{n:02d}-sample.json',O/f'第{n}章交付清单.md']]
data=dict(scope=['26','27','28','H1','H2','H3','H4','H5','H6'],
 sources={str(p.relative_to(W)):sha(p)for p in alltex},outputs={str(p.relative_to(W)):sha(p)for p in outputs},
 metadata={str(p.relative_to(W)):sha(p)for p in meta if p.exists()},target_sources=[str(p.relative_to(W))for p in targets],target_outputs=[str(p.relative_to(W))for p in updated])
for p in targets+updated+meta:
 if not p.exists():continue
 dest=R/'previous'/p.relative_to(W)
 if dest.exists():assert sha(dest)==sha(p)
 else:dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(R/'baseline_extended.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Extended scope:',len(targets),'sources,',len(updated),'PDF/ZIP baselines archived.')

