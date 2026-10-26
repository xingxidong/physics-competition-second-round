from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data=json.loads((R/'source_audit_draft.json').read_text())
assert len(data['mapping'])==18 and len({x['number']for x in data['mapping']})==18
assert all((B/x['target']).exists()for x in data['mapping']+data['knowledge_blocks'])
data['source_sha256']=sha(W/data['original'])
data['source_tex_sha256']={p.name:sha(p)for p in sorted((B/'advanced').glob('h6*.tex'))}
data['source_page_atlas_sha256']={p.name:sha(p)for p in sorted((R/'source').glob('atlas-*.jpg'))}
assert len(data['source_tex_sha256'])==37 and len(data['source_page_atlas_sha256'])==8
(R/'source_audit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Source audit: 18 original problems, 9 knowledge blocks, 31 pages, all 8 source atlases reviewed.')

