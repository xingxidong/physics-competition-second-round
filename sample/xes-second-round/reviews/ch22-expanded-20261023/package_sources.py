from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
def sha(data):return hashlib.sha256(data).hexdigest()
payload={str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'chapters').glob('ch22*.tex'))}
for name in ['style.tex','book.json']:payload[name]=(B/name).read_bytes()
for kind,name in [('sample','main.tex'),('training-sample','training.tex')]:
    source=(B/'build'/f'chapter-22-{kind}'/'main.tex').read_text().replace(str(B)+'/', '')
    assert str(B) not in source and r'\input{chapters/ch22.tex}' in source
    payload[name]=source.encode()
payload['README.md']=(H/'SOURCE-README.md').read_bytes()
manifest={k:sha(v) for k,v in payload.items()}
payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
target=H/'第22章_可编辑TeX与TikZ源码.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    for name,digest in manifest.items():assert sha(z.read(name))==digest
record=dict(status='passed',path=target.name,files=len(payload),sha256=sha(target.read_bytes()),source_manifest=manifest)
(H/'package_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Editable source package:',len(payload),'files, CRC and source hashes verified.')
