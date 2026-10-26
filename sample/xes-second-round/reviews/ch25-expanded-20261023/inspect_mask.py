from pathlib import Path
from PIL import Image
H=Path(__file__).resolve().parent
im=Image.open(H/'source/spring-213-six-masks.png')
w,h=im.size
im.crop((w*.58,h*.53,w*.85,h*.99)).resize((1200,1100)).save(H/'source/spring-213-mask-F-detail.png')
