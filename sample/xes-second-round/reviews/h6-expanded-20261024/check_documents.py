from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
config=json.loads((R/'documentation_changes.json').read_text());errors=[]
for item in config['readmes']:
 p=W/item['path'];now=p.read_text();old=(R/'previous'/item['baseline']).read_text()
 assert now.count(config['prefix'])==1,p
 now=now.replace('\n'+config['prefix']+'\n','',1)
 if item.get('row'):
  assert now.count(item['row'])==1,p
  now=now.replace(item['row']+'\n','',1)
 # Inserting after header adds a blank line before prefix, removed above.
 if now!=old:errors.append('unrelated README edits '+str(p))
metas=[json.loads((B/f'reviews/unit-h{n}-sample.json').read_text())for n in [5,6]]
artifacts=[]
for d in metas:
 for a in list(d['artifacts'].values())+[d['editable_source']]:
  p=W/a['path'];artifacts.append(str(p))
  if sha(p)!=a['sha256']:errors.append('artifact hash '+str(p))
 docs=[W/p for p in config['documents']]
for p in docs:
 for link in re.findall(r'\]\((/[^)]+)\)',p.read_text()):
  if not Path(link).exists():errors.append('missing link '+link)
S=json.loads((B/'chapter_status.json').read_text())
assert all(S['advanced_units'][f'H{n}']['status']=='sample_reviewed'for n in range(1,7))
assert S['release_status']=='not_ready'
report=dict(status='passed'if not errors else'failed',readme_scope='Only new H6 progress paragraph and H6 table rows inserted; prior text exact.',artifact_paths=artifacts,checked_documents=config['documents'],advanced_units_completed=['H1','H2','H3','H4','H5','H6'],errors=errors)
(R/'combined_delivery_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Combined H5/H6:',report['status'],'six artifacts checked; README scope and document links verified.',errors)
assert not errors

