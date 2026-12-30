import os,glob
import numpy as np
from PIL import Image
O='/home/claude/g/o/';A='/home/claude/app/';tot=0
def save(im,n,q=84):
    global tot;im.save(A+n,quality=q,method=6);tot+=os.path.getsize(A+n)
def tile(im,pad=.10,W=480,H=600):
    im=im.crop(im.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox());k=min(W*(1-2*pad)/im.width,H*(1-2*pad)/im.height);return im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
def bg(W=480,H=600):
    x,y=np.meshgrid(np.linspace(0,1,W),np.linspace(0,1,H));v=(240-16*(x*.6+y*.7)).clip(0,255);return Image.fromarray(np.stack([v]*3,-1).astype(np.uint8)).convert('RGBA')
SMALL={10,11,29,30,31,32,13}
for n in list(range(1,14))+list(range(21,33)):
    p=Image.open(O+f'p-{n}.png').convert('RGBA');b=bg()
    if n in SMALL:q=p.resize((480,600),Image.LANCZOS);b.alpha_composite(q)
    else:
        q=tile(p);x,y=(480-q.width)//2,(600-q.height)//2;s=Image.new('RGBA',b.size,(0,0,0,0));a=q.getchannel('A');sh=Image.new('RGBA',q.size,(0,0,0,70));sh.putalpha(a.point(lambda v:v*60//255));s.paste(sh,(x+9,y+9),sh)
        from PIL import ImageFilter;b.alpha_composite(s.filter(ImageFilter.GaussianBlur(9)));b.alpha_composite(q,(x,y))
    save(b.convert('RGB'),f'g{n}.webp');save(Image.open(O+f'w-{n}.png').convert('RGBA').resize((480,960),Image.LANCZOS),f'w{n}.webp',82)
for w in 'ab':save(Image.open(O+f'body-{w}.png').convert('RGBA').resize((480,960),Image.LANCZOS),f'body-{w}.webp')
for k,n in dict(shirt=4,knit=25,top=24,jacket=2,coat=3,suit=1,dress=21,trousers=7,jeans=27,skirt=28,shoes=10,bag=31,belt=13,tie=12,hoops=32).items():
    q=tile(Image.open(O+f'p-{n}.png').convert('RGBA'),.02,360,450) if n not in SMALL else None
    if q is None:
        q=Image.open(O+f'p-{n}.png').convert('RGBA');q.putalpha(q.getchannel('A').point(lambda v:0 if v<215 else 255));q=tile(q,.02,360,450)
    a=np.array(q).astype(float);g=a[...,:3]@[.3,.59,.11];m=a[...,3]>200;hi=np.percentile(g[m],92);lo=np.percentile(g[m],2);g=(95+160*((g-lo)/(hi-lo+1)).clip(0,1)**.7);save(Image.fromarray(np.dstack([g]*3+[a[...,3]]).clip(0,255).astype(np.uint8)),f'm-{k}.webp',82)
print(tot//1024,'KB')
