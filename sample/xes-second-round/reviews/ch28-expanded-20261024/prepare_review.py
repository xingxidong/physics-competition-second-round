from pathlib import Path
import hashlib,json,subprocess,concurrent.futures
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
R.mkdir(parents=True,exist_ok=True)
S=R/'source';S.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (R/'initial_state.json').exists():
    paths=[W/'README.md',B/'README.md',B/'chapter_status.json',B/'book.json',B/'style.tex',W/'output/pdf/二轮/审阅样章/README.md']
    paths+=sorted((B/'chapters').glob('*.tex'))
    paths+=sorted((B/'reviews').glob('chapter-*-sample.json'))
    hashes={}
    for p in paths:
        target=R/'previous'/p.relative_to(W);target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(p.read_bytes());hashes[str(p.relative_to(W))]=sha(p)
    (R/'initial_state.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2)+'\n')
    outputs={str(p.relative_to(W)):sha(p)for p in (W/'output/pdf/二轮/审阅样章').iterdir()if p.suffix in ['.pdf','.zip']}
    (R/'previous_outputs.json').write_text(json.dumps(outputs,ensure_ascii=False,indent=2)+'\n')
doc=fitz.open(W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf')
pages=[7,142,143,144]+list(range(215,223))
jobs=[]
for n in pages:
    p=S/f'spring-{n:03d}.png'
    if not p.exists():doc[n-1].get_pixmap(dpi=145,alpha=False).save(p)
    if not p.with_suffix('.txt').exists():jobs.append(p)
for j in range(0,len(pages),6):
    canvas=Image.new('RGB',(1800,1770),'white')
    for k,n in enumerate(pages[j:j+6]):
        im=Image.open(S/f'spring-{n:03d}.png').convert('RGB');im.thumbnail((860,535));x,y=k%2*900,k//2*590
        canvas.paste(im,(x+(900-im.width)//2,y+25));ImageDraw.Draw(canvas).text((x+10,y+5),f'Spring physical p{n}',fill='black')
    canvas.save(S/f'spring-overview-{j//6+1:02d}.jpg',quality=94)
def ocr(p):
    subprocess.run(['/opt/homebrew/bin/tesseract',str(p),str(p.with_suffix('')),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:list(pool.map(ocr,jobs))
print('Snapshot and source preview/OCR ready:',len(pages),'pages',flush=True)
