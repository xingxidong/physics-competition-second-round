"""Package only the reviewed chapter and make its two entry files relocatable."""
from pathlib import Path
import sys,json,zipfile,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
def digest(data):return hashlib.sha256(data).hexdigest()
payload={str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'chapters').glob('ch21*.tex'))}
for name in ['style.tex','book.json']:payload[name]=(B/name).read_bytes()
for tag,name in [('sample','main.tex'),('training-sample','training.tex')]:
    source=(B/'build'/('chapter-21-'+tag)/'main.tex').read_text().replace(str(B)+'/', '')
    assert str(B) not in source and '\\input{chapters/ch21.tex}' in source
    payload[name]=source.encode()
payload['README.md']=(H/'SOURCE-README.md').read_bytes()
manifest={name:digest(data) for name,data in payload.items()}
payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
dest=O/'第21章_可编辑TeX与TikZ源码.zip'
assert not dest.exists(),f'Unexpected existing delivery: {dest}'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in payload.items():z.writestr(name,data)
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    for name,sha in manifest.items():assert digest(z.read(name))==sha
print(dest.name,len(payload),'files',digest(dest.read_bytes()))
