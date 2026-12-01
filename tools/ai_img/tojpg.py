import sys
from PIL import Image
for n in sys.argv[1:]:
    im=Image.open(f'out/{n}.png').convert('RGB');w=1000
    if im.size[0]>w: im=im.resize((w,round(im.size[1]*w/im.size[0])),Image.LANCZOS)
    im.save(f'out/{n}.jpg',quality=76,optimize=True,progressive=True);print(n,im.size)
