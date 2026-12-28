import numpy as np,json,os,sys
from PIL import Image,ImageFilter
O='/home/user/1stTask/jt-james-logo/metal/'
V={'hero':('01_satin-steel_original-angle','k'),'chrome_hero':('02_chrome_original-angle','k'),'front':('03_chrome_straight-on','k'),'brushed':('04_brushed-steel_straight-on','k'),
'left':('05_chrome_opposite-angle','k'),'low':('06_chrome_low-hero-angle','k'),'floor':('07_chrome_reflective-floor','n'),'black':('08_black-metal_on-white','w')}
rng=np.random.default_rng(1);th=[]
for n,(o,bg) in V.items():
    im=Image.open(f'r/{n}.png').convert('RGBA');a=np.asarray(im).astype(float)/255;h,w=a.shape[:2]
    if bg!='n':im.save(f'{O}{o}_transparent.png',optimize=True)
    al=a[...,3:];y,x=np.mgrid[:h,:w]
    if bg=='n':B=np.zeros((h,w,1));C=a[...,:3]
    else:
        ys,xs=np.where(a[...,3]>.5);cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;W=(xs.max()-xs.min())/2;H=(ys.max()-ys.min())/2
        d=np.hypot((x-cx)/(W*1.15),(y-cy)/(H*1.0));
        sh=Image.fromarray((a[...,3]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w/90));sh=np.asarray(sh.transform(sh.size,Image.AFFINE,(1,0,-w/160,0,1,-w/160)))/255.
        if bg=='k':B=.52*np.exp(-(d/.55)**2*1.15);B=B*(1-.75*sh)
        else:B=1-.10*np.clip(d-.3,0,1.2)/1.2-.30*sh
        B=B[...,None];C=a[...,:3]*al+B*(1-al)
    C=np.clip(C*255+rng.normal(0,.7,(h,w,1)),0,255).astype(np.uint8)
    f=Image.fromarray(np.broadcast_to(C,(h,w,3)));f.save(f'{O}{o}.jpg',quality=95,subsampling=0);t=f.copy();t.thumbnail((780,620));th.append(t)
S=Image.new('RGB',(1600,4*640),(60,60,60))
for i,t in enumerate(th):S.paste(t,((i%2)*800+(800-t.width)//2,(i//2)*640+(640-t.height)//2))
S.save('final.png')
