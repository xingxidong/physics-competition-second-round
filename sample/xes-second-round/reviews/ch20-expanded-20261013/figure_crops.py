from pathlib import Path
import fitz,re
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];d=fitz.open(B/'build/chapter-20-sample/main.pdf')
heights={1:105,2:135,3:125,4:105,5:140,6:145,7:165,8:135,9:130,10:130,11:150,12:135,13:120,14:130,15:160,16:185,17:135,18:140,19:205,20:220}
imgs=[]
for p in d:
 for block in p.get_text('dict')['blocks']:
  for ln in block.get('lines',[]):
   text=''.join(s['text'] for s in ln['spans']);m=re.match(r'图\s*20\.(\d+)：',text)
   if not m:continue
   n=int(m[1]);y=ln['bbox'][1];path=H/'render'/f'final-figure-{n:02d}.png';p.get_pixmap(dpi=175,clip=fitz.Rect(50,max(40,y-heights[n]),p.rect.width-50,min(y+43,p.rect.height-30))).save(path);imgs.append(path)
for k in range(0,len(imgs),4):
 tiles=[]
 for path in imgs[k:k+4]:
  im=Image.open(path).convert('RGB');im.thumbnail((1200,550));canvas=Image.new('RGB',(1220,im.height+32),'white');canvas.paste(im,(10,28));ImageDraw.Draw(canvas).text((12,8),path.name,fill='black');tiles.append(canvas)
 sheet=Image.new('RGB',(1220,sum(i.height for i in tiles)),'white');y=0
 for im in tiles:sheet.paste(im,(0,y));y+=im.height
 sheet.save(H/'render'/f'figures-final-{k//4+1:02d}.jpg',quality=94)
