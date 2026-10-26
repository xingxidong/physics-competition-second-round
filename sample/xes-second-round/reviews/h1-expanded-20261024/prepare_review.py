from pathlib import Path
import fitz,json,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not(R/'initial_state.json').exists():
    paths=[W/'README.md',B/'README.md',B/'chapter_status.json',B/'book.json',B/'style.tex',W/'output/pdf/二轮/审阅样章/README.md']
    paths+=sorted((B/'chapters').glob('*.tex'))+sorted((B/'reviews').glob('chapter-*-sample.json'))
    (R/'initial_state.json').write_text(json.dumps({str(p.relative_to(W)):sha(p)for p in paths},ensure_ascii=False,indent=2))
    (R/'previous_outputs.json').write_text(json.dumps({str(p.relative_to(W)):sha(p)for p in(W/'output/pdf/二轮/审阅样章').iterdir()if p.suffix in['.pdf','.zip']},ensure_ascii=False,indent=2))
S=R/'source';S.mkdir(exist_ok=True)
p=W/'参考资料/学而思资料/二轮/讲义 .pdf';d=fitz.open(p);texts={}
for n in range(5,67):
    pg=d[n-1];texts[str(n)]=pg.get_text()
    pg.get_pixmap(dpi=110,alpha=False).save(S/f'page-{n:02d}.png')
(S/'native.json').write_text(json.dumps(texts,ensure_ascii=False,indent=2))
for start in range(5,67,6):
    canvas=Image.new('RGB',(1740,1660),'white');draw=ImageDraw.Draw(canvas)
    for j,n in enumerate(range(start,min(start+6,67))):
        im=Image.open(S/f'page-{n:02d}.png');im.thumbnail((560,780));x=(j%3)*580;y=(j//3)*830
        canvas.paste(im,(x+(580-im.width)//2,y+25));draw.text((x+12,y+5),str(n),fill='black')
    canvas.save(S/f'pages-{start:02d}.jpg',quality=88)
(S/'inventory.json').write_text(json.dumps(dict(pdf=str(p),sha256=sha(p),pages=[5,66],page_count=62,native_characters=sum(map(len,texts.values()))),ensure_ascii=False,indent=2))
print('Snapshot and 62 source pages ready.')
