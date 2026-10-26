from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1];D=H/'packages';D.mkdir(exist_ok=True)
def sha(data):return hashlib.sha256(data).hexdigest()
records={}
for n,title in [(20,'交流电'),(21,'光波与光线')]:
    payload={str(p.relative_to(B)):p.read_bytes() for p in sorted((B/'chapters').glob(f'ch{n}*.tex'))}
    for name in ['style.tex','book.json']:payload[name]=(B/name).read_bytes()
    for kind,name in [('sample','main.tex'),('training-sample','training.tex')]:
        source=(B/'build'/f'chapter-{n}-{kind}'/'main.tex').read_text().replace(str(B)+'/', '')
        assert str(B) not in source and f'\\input{{chapters/ch{n}.tex}}' in source
        payload[name]=source.encode()
    note=(H/'SOURCE-README.md').read_text().replace('CHAPTER_NUMBER',str(n)).replace('CHAPTER_TITLE',title)
    payload['README.md']=note.encode();manifest={k:sha(v) for k,v in payload.items()}
    payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    target=D/f'第{n}章_可编辑TeX与TikZ源码.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in payload.items():z.writestr(name,data)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for name,digest in manifest.items():assert sha(z.read(name))==digest
    records[str(n)]=dict(path=str(target.relative_to(H)),files=len(payload),sha256=sha(target.read_bytes()),source_manifest=manifest)
(H/'package_checks.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print('Editable packages verified:',[(n,x['files']) for n,x in records.items()])
