from pathlib import Path
import subprocess,concurrent.futures
H=Path(__file__).resolve().parent
def run(p):
    subprocess.run(['tesseract',str(p),str(p.with_suffix('')),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return p.name
paths=[H/'source'/f'winter-{i:03d}.png' for i in list(range(88,100))+list(range(129,135))]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    print('OCR auxiliary text complete:',len(list(pool.map(run,paths))),'pages')
