from pathlib import Path
import json,hashlib
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
S=H/'source';S.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():
    old=H/'initial_state.json'
    if old.exists():return
    paths=[B/'chapter_status.json',B/'README.md',W/'README.md',W/'output/pdf/二轮/审阅样章/README.md',B/'style.tex']
    paths += [p for p in (B/'chapters').glob('ch*.tex') if 20<=int(p.name[2:4])<24]
    paths += [p for p in (B/'reviews').glob('chapter-*-sample.json') if 20<=int(p.name.split('-')[1])<24]
    records={}
    for p in paths:
        target=H/'previous'/p.relative_to(W);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
        records[str(p.relative_to(W))]=sha(p)
    old.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    outputs={str(p.relative_to(W)):sha(p) for p in (W/'output/pdf/二轮/审阅样章').iterdir() if p.suffix in ['.pdf','.zip'] and any(f'第{i}章' in p.name for i in [20,21,22,23])}
    (H/'previous_outputs.json').write_text(json.dumps(outputs,ensure_ascii=False,indent=2)+'\n')
def render():
    d=fitz.open(W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf')
    pages=list(range(120,133))+list(range(195,225))
    for i in pages:d[i-1].get_pixmap(dpi=140,alpha=False).save(S/f'spring-{i:03d}.png')
    for off in range(0,len(pages),6):
        sheet=Image.new('RGB',(1740,1920),'white')
        for k,i in enumerate(pages[off:off+6]):
            im=Image.open(S/f'spring-{i:03d}.png').convert('RGB');im.thumbnail((835,595))
            x,y=(k%2)*870,(k//2)*640;sheet.paste(im,(x+(870-im.width)//2,y+26))
            ImageDraw.Draw(sheet).text((x+8,y+5),f'spring physical {i}',fill='black')
        sheet.save(S/f'spring-overview-{off//6+1:02d}.jpg',quality=93)
if __name__=='__main__':snapshot();render();print('Initial state saved; spring source previews rendered.')
