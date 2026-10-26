from pathlib import Path
import fitz,json,hashlib,shutil
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
S=H/'source';S.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def render(path,pages,prefix,dpi=140):
    d=fitz.open(path)
    for i in pages:d[i-1].get_pixmap(dpi=dpi,alpha=False).save(S/f'{prefix}-{i:03d}.png')
    for off in range(0,len(pages),8):
        sheet=Image.new('RGB',(1640,2240),'white')
        for k,i in enumerate(pages[off:off+8]):
            im=Image.open(S/f'{prefix}-{i:03d}.png').convert('RGB');im.thumbnail((795,525))
            x,y=(k%2)*820,(k//2)*560;sheet.paste(im,(x+(820-im.width)//2,y+26))
            ImageDraw.Draw(sheet).text((x+8,y+5),f'{prefix} physical {i}',fill='black')
        sheet.save(S/f'{prefix}-overview-{off//8+1:02d}.jpg',quality=92)
def snapshot():
    paths=[B/'chapter_status.json',B/'README.md',W/'README.md',W/'output/pdf/二轮/审阅样章/README.md',B/'style.tex']
    paths+=list((B/'chapters').glob('ch2[012]*.tex'))
    paths+=[B/'reviews/chapter-20-sample.json',B/'reviews/chapter-21-sample.json']
    old=H/'initial_state.json'
    if old.exists():return
    records={}
    for p in paths:
        target=H/'previous'/p.relative_to(W);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
        records[str(p.relative_to(W))]=sha(p)
    old.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    snapshot()
    render(W/'参考资料/学而思资料/二轮/兴趣二阶寒假班.pdf',list(range(88,108))+list(range(129,140)),'winter')
