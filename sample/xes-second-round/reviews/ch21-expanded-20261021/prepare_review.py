from pathlib import Path
import fitz
from PIL import Image, ImageDraw

B = Path(__file__).resolve().parents[2]
W = B.parents[1]
H = Path(__file__).resolve().parent
S = H / 'source'
S.mkdir(parents=True, exist_ok=True)

def render(path, pages, prefix, dpi=130):
    d = fitz.open(path)
    for i in pages:
        d[i-1].get_pixmap(dpi=dpi, alpha=False).save(S / f'{prefix}-{i:03d}.png')
    for off in range(0, len(pages), 12):
        selected = pages[off:off+12]
        sheet = Image.new('RGB', (1680, 2100), 'white')
        for k, i in enumerate(selected):
            im = Image.open(S / f'{prefix}-{i:03d}.png').convert('RGB')
            im.thumbnail((405, 665))
            x, y = (k % 4)*420, (k//4)*700
            sheet.paste(im, (x, y+22))
            ImageDraw.Draw(sheet).text((x+8, y+4), f'{prefix} physical {i}', fill='black')
        sheet.save(S / f'{prefix}-overview-{off//12+1:02d}.jpg', quality=91)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        render(W / sys.argv[1], list(map(int, sys.argv[3:])), sys.argv[2])
