from pathlib import Path
import json,hashlib,shutil
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (R/'initial_state.json').exists():
    paths=[W/'README.md',B/'README.md',B/'chapter_status.json',B/'book.json',B/'style.tex',W/'output/pdf/二轮/审阅样章/README.md']
    paths+=sorted((B/'chapters').glob('*.tex'))+sorted((B/'reviews').glob('chapter-*-sample.json'))
    hashes={}
    for p in paths:
        target=R/'previous'/p.relative_to(W);target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(p.read_bytes());hashes[str(p.relative_to(W))]=sha(p)
    (R/'initial_state.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2)+'\n')
    O=W/'output/pdf/二轮/审阅样章'
    outputs={str(p.relative_to(W)):sha(p)for p in O.iterdir()if p.suffix in ['.pdf','.zip']}
    (R/'previous_outputs.json').write_text(json.dumps(outputs,ensure_ascii=False,indent=2)+'\n')
    for p in O.iterdir():
        if p.suffix in ['.pdf','.zip'] and '第28章' in p.name:
            target=R/'previous'/p.relative_to(W);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
S=R/'source';S.mkdir(exist_ok=True)
old_list=W/'output/pdf/二轮/审阅样章/第28章交付清单.md'
saved_list=R/'previous'/old_list.relative_to(W)
if old_list.exists()and not saved_list.exists():
    saved_list.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(old_list,saved_list)
p=next((W/'参考资料/物理学大题典').glob('物理学大题典 4*.pdf'))
d=fitz.open(p)
for n in [360,361,554,555]:
    out=S/f'atlas4-physical-{n}.png'
    if not out.exists():d[n-1].get_pixmap(dpi=135,alpha=False).save(out)
print('Snapshot ready; source previews ready.')
