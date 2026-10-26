from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((R/'source_audit_draft.json').read_text())
assert len(a['mapping'])==23 and len(set(x['number']for x in a['mapping']))==23
for x in a['mapping']+a['knowledge_blocks']:assert(B/x['target']).exists()
assert set(range(87,131))==set(p for b in a['knowledge_blocks']for p in b['pages'])
a.update(status='passed',source_sha256=sha(W/a['original']),source_tex_sha256={p.name:sha(p)for p in sorted((B/'advanced').glob('h3*.tex'))},source_page_atlas_sha256={p.name:sha(p)for p in sorted((R/'source').glob('atlas-*.jpg'))})
(R/'source_audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print('Source audit: all 44 pages and 23 numbered problems mapped.')

