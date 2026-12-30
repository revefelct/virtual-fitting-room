import os
from PIL import Image,ImageOps
S='/home/claude/r/s/';A='/home/claude/app/'
def fall(w,i):return S+f'K{w}0.png'
for w in(0,1):
    for i in range(28):
        p=S+f'f{w}_{i:02d}.png';p=p if os.path.exists(p) else fall(w,i);im=Image.open(p).convert('RGB');im.thumbnail((1120,1085));im.save(A+f'f{w}-{i}.webp',quality=74,method=5)
    for k in range(4):
        p=S+f'K{w}{k}.png';Image.open(p if os.path.exists(p) else fall(w,k)).convert('RGB').save(A+f'k{w}-{k}.webp',quality=84,method=6)
im=Image.open(S+'K10.png').convert('RGB');im.resize((1200,713)).save(A+'poster-wide.webp',quality=80)
g=ImageOps.autocontrast(Image.open(S+'swatch.png').convert('L'),cutoff=1)
g.point(lambda v:int(70+185*(v/255)**.8)).save(A+'cloth.webp',quality=80);g.point(lambda v:int(20*(v/255)**4)).save(A+'cloth-hi.webp',quality=80)
print(sum(os.path.getsize(A+f) for f in os.listdir(A))//1024,'KB')
