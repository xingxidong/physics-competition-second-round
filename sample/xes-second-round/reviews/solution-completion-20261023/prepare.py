"""Preserve the pre-revision sources, delivery PDFs and audit census once."""
from pathlib import Path
import hashlib
import json
import shutil

H = Path(__file__).resolve().parent
B = H.parents[1]
W = B.parents[1]
record = H / 'baseline.json'
if record.exists():
    print('Baseline already preserved; no overwrite.')
else:
    files = sorted((B / 'chapters').glob('ch[0-2][0-9]*.tex'))
    files += [B / n for n in ['style.tex', 'book.json', 'chapter_status.json', 'README.md']]
    files += sorted((W / 'output/pdf/二轮/审阅样章').glob('*'))
    files += [W / 'audit/solution-depth-20261023/solution_census.json']
    manifest = {}
    for p in files:
        if not p.is_file():
            continue
        rel = str(p.relative_to(W))
        q = H / 'previous' / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
        manifest[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    record.write_text(json.dumps(dict(files=manifest, scope='completed chapters 1-26'), ensure_ascii=False, indent=2) + '\n')
    print('Preserved', len(manifest), 'files.')
