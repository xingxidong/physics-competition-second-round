"""Create portable, hash-checked source bundles without reading old build caches."""
from pathlib import Path
import hashlib
import json
import re
import sys
import zipfile

H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from build import wrapper
from quality import input_paths
sha=lambda data:hashlib.sha256(data).hexdigest()
items={x['number']:x for x in json.loads((B/'book.json').read_text())['chapters']}
content=json.loads((H/'content_checks.json').read_text())
for rel,digest in content['current_source_sha256'].items():
    assert sha((W/rel).read_bytes())==digest,rel
targetdir=H/'packages';targetdir.mkdir(exist_ok=True)

def payload_for(numbers,all_chapters=False):
    payload={name:(B/name).read_bytes() for name in ['style.tex','book.json']}
    for n in numbers:
        for p in sorted((B/'chapters').glob(f'ch{n:02d}*.tex')):
            payload[str(p.relative_to(B))]=p.read_bytes()
    for p in input_paths([items[n] for n in numbers]):
        if p.is_relative_to(B/'assets') and p.suffix.lower()!='.md':
            payload[str(p.relative_to(B))]=p.read_bytes()
    for n in numbers:
        item=items[n]
        main=wrapper(f'第{n}章　{item["title"]}',[item],True)
        training=wrapper(f'第{n}章　{item["title"]}训练（无解答）',[item],False)
        macro='rOneExercisesOnly' if n==1 else 'rTwoExercisesOnly'
        training=training.replace(r'\begin{document}','\\def\\'+macro+'{}'+'\n'+r'\begin{document}')
        for stem,text in [('main',main),('training',training)]:
            filename=f'{stem}-ch{n:02d}.tex' if all_chapters else f'{stem}.tex'
            payload[filename]=text.replace(str(B)+'/','').encode()
    payload['README.md']=(H/('SOURCE-README-ALL.md' if all_chapters else 'SOURCE-README-CHAPTER.md')).read_bytes()
    # Every literal TeX input and image path must be inside the portable package.
    for name,raw in payload.items():
        if not name.endswith('.tex'):continue
        text=raw.decode()
        for dep in re.findall(r'\\input\{([^{}]+)\}',text):
            assert not Path(dep).is_absolute(),(name,dep)
            assert dep in payload,(name,dep)
    return payload

def archive(name,payload,numbers):
    manifest={n:sha(d) for n,d in payload.items()}
    payload['source-manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    path=targetdir/name
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,data in payload.items():
            info=zipfile.ZipInfo(n,date_time=(2026,10,23,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n,digest in manifest.items():assert sha(z.read(n))==digest
    return dict(path=str(path.relative_to(H)),name=name,chapters=numbers,files=len(payload),
                sha256=sha(path.read_bytes()),source_manifest=manifest)

packages=[archive('第1—26章_知识讲解修订_TeX与TikZ源码.zip',payload_for(list(range(1,27)),True),list(range(1,27)))]
compat=archive('第1—26章_解答修订_TeX与TikZ源码.zip',payload_for(list(range(1,27)),True),list(range(1,27)))
compat['compatibility_name']=True
packages.append(compat)
for p in sorted(O.glob('*可编辑TeX与TikZ源码.zip')):
    m=re.search(r'第(\d+)章',p.name)
    if m and int(m[1]) in content['changed_chapters']:
        n=int(m[1]);packages.append(archive(p.name,payload_for([n]),[n]))
(H/'package_checks.json').write_text(json.dumps(dict(status='passed',packages=packages,
    current_source_sha256=content['current_source_sha256']),ensure_ascii=False,indent=2)+'\n')
print('Source packages:',len(packages),'full bundle files:',packages[0]['files'])
