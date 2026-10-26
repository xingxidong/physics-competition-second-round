from pathlib import Path
import hashlib,json,fitz,re
from PIL import Image,ImageOps,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R.mkdir(exist_ok=True);(R/'source').mkdir(exist_ok=True)
if not (R/'initial_state.json').exists():
    protected=list((B/'chapters').glob('*.tex'))+list((B/'advanced').glob('*.tex'))+[B/'style.tex',B/'book.json',B/'tools/build.py']
    outputs=[p for p in (W/'output/pdf/二轮').rglob('*')if p.suffix in {'.pdf','.zip'}]
    (R/'initial_state.json').write_text(json.dumps(dict(protected={str(p.relative_to(W)):sha(p)for p in protected},outputs={str(p.relative_to(W)):sha(p)for p in outputs}),ensure_ascii=False,indent=2))
D=fitz.open(W/'参考资料/学而思资料/二轮/讲义 .pdf')
native=[]
for n in range(131,161):
    p=D[n-1];native.append(dict(page=n,text=p.get_text()))
    p.get_pixmap(matrix=fitz.Matrix(1.4,1.4),alpha=False).save(R/'source'/f'page-{n:03}.png')
(R/'source/native.json').write_text(json.dumps(native,ensure_ascii=False,indent=2))
for start in range(0,30,4):
    im=Image.new('RGB',(1400,1920),'#ddd')
    for j in range(4):
        n=131+start+j
        if n>160:break
        tile=Image.open(R/'source'/f'page-{n:03}.png')
        tile.thumbnail((690,920));x=(j%2)*700;y=(j//2)*960+32
        im.paste(tile,(x,y));ImageDraw.Draw(im).text((x+12,y-25),f'PDF {n}',fill='black')
    im.save(R/'source'/f'atlas-{start//4+1:02}.jpg',quality=88)
print('Prepared H4: physical pages 131–160, 30 pages, protected files and previous outputs fingerprinted.')


