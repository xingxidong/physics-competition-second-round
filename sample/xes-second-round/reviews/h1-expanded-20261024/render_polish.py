from pathlib import Path
import fitz,json,re
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1]
D=fitz.open(B/'build/unit-h1-sample/main.pdf')
ids=[1,7,8,10,23,25,26,41,44,47,51,56,57,67,76,81,91]
rows=json.loads((R/'pdf_checks.json').read_text())['unit-h1-sample']['figures'];outputs=[]
for n in ids:
 row=next(x for x in rows if x['number']==n);p=D[row['page']-1]
 cap=next(ln for b in p.get_text('dict')['blocks']for ln in b.get('lines',[])if re.match(r'图\s*H1\.'+str(n)+'：',''.join(s['text']for s in ln['spans'])))
 y=cap['bbox'][1];out=R/'render'/f'polish-{n:03d}.png'
 p.get_pixmap(dpi=160,clip=fitz.Rect(35,max(45,y-190),p.rect.width-35,min(p.rect.height-40,y+35))).save(out);outputs.append(out)
for first in range(0,len(outputs),6):
 sheet=Image.new('RGB',(1600,1800),'white');dr=ImageDraw.Draw(sheet)
 for j,p in enumerate(outputs[first:first+6]):
  im=Image.open(p);im.thumbnail((780,555));x=j%2*800;y=j//2*600
  sheet.paste(im,(x+10,y+30));dr.text((x+10,y+5),p.name,fill='black')
 sheet.save(R/'render'/f'polish-atlas-{first//6+1:02d}.jpg',quality=94)
print('17 polished diagram crops ready.')
