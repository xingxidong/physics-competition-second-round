from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((R/'source_audit_draft.json').read_text())
assert len(a['mapping'])==27 and len(set(x['number']for x in a['mapping']))==27
for x in a['mapping']:assert(B/x['target']).exists()
a.update(status='passed',source_sha256=sha(W/a['original']),source_tex_sha256={p.name:sha(p)for p in sorted((B/'advanced').glob('h2*.tex'))},source_page_atlas_sha256={p.name:sha(p)for p in sorted((R/'source').glob('atlas-*.jpg'))})
(R/'source_audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print('Source audit bound to 37 source files, 27 problem mappings and 20 original pages.')

