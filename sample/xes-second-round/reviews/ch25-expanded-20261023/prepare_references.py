from pathlib import Path
import fitz,subprocess,concurrent.futures
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;W=H.parents[3];S=H/'source'
sets=[('dati',W/'参考资料/物理学大题典/物理学大题典 3 光学 第二版_14507227.pdf',list(range(149,155))),('cui',W/'参考资料/程书/热学、光学、近代物理学篇（程稼夫系列后续）.pdf',[300,301,302,303,304,305,306,307])]
jobs=[]
for name,path,pages in sets:
    d=fitz.open(path)
    for i in pages:
        p=S/f'{name}-{i:03d}.png';d[i-1].get_pixmap(dpi=135,alpha=False).save(p);jobs.append(p)
    for off in range(0,len(pages),6):
        out=Image.new('RGB',(1740,1920),'white')
        for k,i in enumerate(pages[off:off+6]):
            im=Image.open(S/f'{name}-{i:03d}.png').convert('RGB');im.thumbnail((835,595));x,y=k%2*870,k//2*640
            out.paste(im,(x+(870-im.width)//2,y+26));ImageDraw.Draw(out).text((x+8,y+5),f'{name} physical {i}',fill='black')
        out.save(S/f'{name}-overview-{off//6+1:02d}.jpg',quality=92)
def work(p):subprocess.run(['/opt/homebrew/bin/tesseract',str(p),str(p.with_suffix('')),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(work,jobs))
d=fitz.open(W/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf');p=d[212]
p.get_pixmap(dpi=260,clip=fitz.Rect(p.rect.width*.50,p.rect.height*.73,p.rect.width*.91,p.rect.height*.92),alpha=False).save(S/'spring-213-six-masks.png')
print('Reference candidates and source-mask detail prepared.')
