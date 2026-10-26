from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda data:hashlib.sha256(data).hexdigest()
payload={str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'chapters').glob('ch24*.tex'))}
assert len(payload)==10
for n in ['style.tex','book.json']:payload[n]=(B/n).read_bytes()
for kind,name in [('sample','main.tex'),('training-sample','training.tex')]:
    text=(B/'build'/f'chapter-24-{kind}'/'main.tex').read_text().replace(str(B)+'/', '')
    assert str(B) not in text and r'\input{chapters/ch24.tex}' in text
    payload[name]=text.encode()
payload['README.md']=(H/'SOURCE-README.md').read_bytes()
manifest={k:sha(v) for k,v in payload.items()}
payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
target=H/'第24章_可编辑TeX与TikZ源码.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for n,data in payload.items():
        info=zipfile.ZipInfo(n,date_time=(2026,10,23,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,data)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and len(z.namelist())==16
    for n,digest in manifest.items():assert sha(z.read(n))==digest
(H/'package_checks.json').write_text(json.dumps(dict(status='passed',path=target.name,files=len(payload),sha256=sha(target.read_bytes()),source_manifest=manifest),ensure_ascii=False,indent=2)+'\n')
print('Editable source package: 16 files; CRC and hashes passed.')
