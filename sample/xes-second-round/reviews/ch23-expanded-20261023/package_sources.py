from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda data:hashlib.sha256(data).hexdigest()
payload={str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'chapters').glob('ch23*.tex'))}
payload.update({str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'assets/ch23').iterdir()) if p.is_file()})
for n in ['style.tex','book.json']:payload[n]=(B/n).read_bytes()
for kind,name in [('sample','main.tex'),('training-sample','training.tex')]:
    text=(B/'build'/f'chapter-23-{kind}'/'main.tex').read_text().replace(str(B)+'/', '')
    assert str(B) not in text and r'\input{chapters/ch23.tex}' in text
    payload[name]=text.encode()
payload['README.md']=(H/'SOURCE-README.md').read_bytes()
manifest={k:sha(v) for k,v in payload.items()}
payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
target=H/'第23章_可编辑TeX与TikZ源码.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for n,data in payload.items():z.writestr(n,data)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    for n,digest in manifest.items():assert sha(z.read(n))==digest
(H/'package_checks.json').write_text(json.dumps(dict(status='passed',path=target.name,files=len(payload),sha256=sha(target.read_bytes()),source_manifest=manifest),ensure_ascii=False,indent=2)+'\n')
print('Editable source package:',len(payload),'files; CRC and hashes passed.')
