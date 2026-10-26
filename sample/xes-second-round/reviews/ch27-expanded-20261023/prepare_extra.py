from pathlib import Path
import fitz,subprocess,concurrent.futures
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;W=R.parents[3];S=R/'source'
sets=[('practice-scan',W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf',list(range(193,207))),('dati-rel-toc',W/'参考资料/物理学大题典/物理学大题典 6 相对论物理学 第二版_14511778.pdf',[19,20,21]),('cui-rel-toc',W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',[10]),('cui-rel',W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',[326,327,332,333]),('dati-rel',W/'参考资料/物理学大题典/物理学大题典 6 相对论物理学 第二版_14511778.pdf',[94,95,96])]
jobs=[]
for name,path,pages in sets:
    doc=fitz.open(path)
    for n in pages:
        p=S/f'{name}-{n:03d}.png'
        if not p.exists():doc[n-1].get_pixmap(dpi=145,alpha=False).save(p)
        if not p.with_suffix('.txt').exists():jobs.append(p)
    for j in range(0,len(pages),6):
        sheet=Image.new('RGB',(1800,1770),'white')
        for k,n in enumerate(pages[j:j+6]):
            im=Image.open(S/f'{name}-{n:03d}.png').convert('RGB');im.thumbnail((860,535));x,y=k%2*900,k//2*590
            sheet.paste(im,(x+(900-im.width)//2,y+25));ImageDraw.Draw(sheet).text((x+10,y+5),f'{name} physical p{n}',fill='black')
        sheet.save(S/f'{name}-overview-{j//6+1:02d}.jpg',quality=94)
def ocr(p):subprocess.run(['/opt/homebrew/bin/tesseract',str(p),str(p.with_suffix('')),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:list(pool.map(ocr,jobs))
print('Secondary TOC and practice boundaries ready',flush=True)
