from pathlib import Path
import hashlib,json,subprocess,concurrent.futures
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];S=H/'source';S.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (H/'initial_state.json').exists():
    paths=[W/'README.md',B/'README.md',B/'chapter_status.json',B/'book.json',B/'style.tex',W/'output/pdf/二轮/审阅样章/README.md']
    paths += [p for p in (B/'chapters').glob('ch2[0-5]*.tex')]
    paths += [B/f'reviews/chapter-{k}-sample.json' for k in range(20,26)]
    records={}
    for p in paths:
        t=H/'previous'/p.relative_to(W);t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(p.read_bytes());records[str(p.relative_to(W))]=sha(p)
    (H/'initial_state.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    outputs={str(p.relative_to(W)):sha(p) for p in (W/'output/pdf/二轮/审阅样章').iterdir() if p.suffix in ['.pdf','.zip'] and any(f'第{k}章' in p.name for k in range(20,26))}
    (H/'previous_outputs.json').write_text(json.dumps(outputs,ensure_ascii=False,indent=2)+'\n')
doc=fitz.open(W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf');pages=list(range(132,144))+[213,214,215,216,217]
for i in pages:
    target=S/f'spring-{i:03d}.png';old=B/f'reviews/ch25-expanded-20261023/source/spring-{i:03d}.png'
    if not target.exists():
        if old.exists():target.write_bytes(old.read_bytes())
        else:doc[i-1].get_pixmap(dpi=140,alpha=False).save(target)
    oldtxt=old.with_suffix('.txt')
    if oldtxt.exists() and not target.with_suffix('.txt').exists():target.with_suffix('.txt').write_bytes(oldtxt.read_bytes())
for j in range(0,len(pages),6):
    sheet=Image.new('RGB',(1740,1920),'white')
    for k,i in enumerate(pages[j:j+6]):
        im=Image.open(S/f'spring-{i:03d}.png').convert('RGB');im.thumbnail((835,595));x,y=k%2*870,k//2*640
        sheet.paste(im,(x+(870-im.width)//2,y+26));ImageDraw.Draw(sheet).text((x+8,y+5),f'Spring physical page {i}',fill='black')
    sheet.save(S/f'spring-overview-{j//6+1:02d}.jpg',quality=92)
print('Snapshot saved; 10 theory pages, 2 practice pages and boundaries prepared.')
