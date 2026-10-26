from pathlib import Path
import subprocess,concurrent.futures
H=Path(__file__).resolve().parent
def run(p):
    target=p.with_suffix('')
    subprocess.run(['tesseract',str(p),str(target),'-l','chi_sim+eng','--psm','3'],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return p.name
paths=[H/'source'/f'winter-{i:03d}.png' for i in range(78,88)]
paths += [H/'source'/f'wp-{i:03d}.png' for i in range(124,129)]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    print('OCR auxiliary text complete:',len(list(pool.map(run,paths))),'pages')
