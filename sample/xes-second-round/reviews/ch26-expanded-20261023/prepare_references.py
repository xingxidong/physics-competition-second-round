from pathlib import Path
import fitz,subprocess,concurrent.futures
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;W=H.parents[3];S=H/'source'
# Contents first; the scanned secondary books do not contain searchable text.
sets=[('dati-toc',W/'参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf',[8,9,10,11,12]),('cui-toc',W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',[6,7,8,9,10]),('dati-matter',W/'参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf',list(range(140,149))),('cui-matter',W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',[272,273,274,275])]
jobs=[]
for name,path,pages in sets:
 d=fitz.open(path)
 for i in pages:
  p=S/f'{name}-{i:03d}.png'
  if not p.exists():d[i-1].get_pixmap(dpi=135,alpha=False).save(p)
  if not p.with_suffix('.txt').exists():jobs.append(p)
 canvas=Image.new('RGB',(1800,660*((len(pages)+1)//2)),'white')
 for k,i in enumerate(pages):
  im=Image.open(S/f'{name}-{i:03d}.png').convert('RGB');im.thumbnail((850,610));x,y=k%2*900,k//2*660
  canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+5),f'{name} {i}',fill='black')
 canvas.save(S/f'{name}-overview.jpg',quality=92)
def work(p):subprocess.run(['/opt/homebrew/bin/tesseract',str(p),str(p.with_suffix('')),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(work,jobs))
print('Two secondary reference contents prepared.')
