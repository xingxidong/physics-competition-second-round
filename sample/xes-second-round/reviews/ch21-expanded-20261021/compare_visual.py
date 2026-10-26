from pathlib import Path
import json,hashlib,sys
H=Path(__file__).resolve().parent;R=H/'render'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
current={p.name:sha(p) for p in R.glob('*.png') if '-figure-' not in p.name}
dest=H/'visual-before-label-adjustment.json'
if '--baseline' in sys.argv:
    assert not dest.exists()
    dest.write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n')
    print('Saved reviewed full-page raster fingerprints:',len(current))
else:
    old=json.loads(dest.read_text());assert set(current)==set(old)
    changed=[k for k in current if current[k]!=old[k]]
    report=dict(unchanged_pages=len(current)-len(changed),changed_pages=sorted(changed),
        final_raster_sha256=current)
    (H/'visual-page-comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Reinspect changed pages:',sorted(changed))
