from pathlib import Path
import json,hashlib,zipfile,sys
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from build import wrapper
sha=lambda b:hashlib.sha256(b).hexdigest()
items=[x for x in json.loads((B/'book.json').read_text())['advanced_units']if x['id']=='H5']
main=wrapper('H5　光学',items,True).replace(str(B)+'/', '')
training=wrapper('H5　光学训练（无解答）',items,False).replace(str(B)+'/', '').replace(r'\begin{document}',r'\def\rTwoExercisesOnly{}'+'\n'+r'\begin{document}')
files={str(p.relative_to(B)):p.read_bytes()for p in sorted((B/'advanced').glob('h5*.tex'))}
files.update({'style.tex':(B/'style.tex').read_bytes(),'book.json':(B/'book.json').read_bytes(),'main.tex':main.encode(),'training.tex':training.encode(),'README.md':(R/'SOURCE-README.md').read_bytes()})
for name in ['CIE_sle_photopic.csv','CIE_sle_photopic.csv_metadata.json']:
    files['assets/ch23/'+name]=(B/'assets/ch23'/name).read_bytes()
files['CIE-DATA-LICENSE.md']=(R/'CIE-DATA-LICENSE.md').read_bytes()
assert len(files)==43
archive=R/'H5_光学_可编辑TeX与TikZ源码.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    for name,data in sorted(files.items()):
        info=zipfile.ZipInfo(name,(2026,10,24,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,data)
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
record=dict(status='passed',path=archive.name,sha256=sha(archive.read_bytes()),files=len(files),source_manifest={k:sha(v)for k,v in files.items()},source_tex_sha256={p.name:sha(p.read_bytes())for p in sorted((B/'advanced').glob('h5*.tex'))},entry_points=['main.tex','training.tex'])
(R/'package_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Packaged editable chapter:',len(files),'files',flush=True)
