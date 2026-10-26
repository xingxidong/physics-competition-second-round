from pathlib import Path
import subprocess,concurrent.futures
H=Path(__file__).resolve().parent
pages=list(range(121,130))+list(range(207,214))
def work(i):
    p=H/'source'/f'spring-{i:03d}'
    subprocess.run(['/opt/homebrew/bin/tesseract',str(p.with_suffix('.png')),str(p),'-l','chi_sim+eng','--psm','3'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(work,pages))
print('OCR complete:',len(pages),'source pages.')
