# Puts rendered frames on black with the back-glow, writes 16:9 + 9:16 mp4 and transparent ProRes. usage: comp.py <frames> <outdir>
import sys,subprocess,numpy as np
from PIL import Image
F,O=sys.argv[1:3];mix=__file__.rsplit('/',1)[0]+'/mix.wav'
rng=np.random.default_rng(1);G=rng.normal(0,.8,(1920,1920,1))
def enc(n,w,h,al=0):
    c=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba' if al else 'rgb24','-s',f'{w}x{h}','-r','30','-i','-','-i',mix]
    c+=['-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le','-c:a','pcm_s16le'] if al else ['-vf','scale=out_color_matrix=bt709','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart']
    return subprocess.Popen(c+['-shortest',f'{O}/{n}'],stdin=subprocess.PIPE)
S=[('01-jt-james-chrome-intro-v1-16x9.mp4',1920,1080,1.0),('02-jt-james-chrome-intro-v1-9x16.mp4',1080,1920,.94)]
P=[enc(n,w,h) for n,w,h,_ in S];PA=enc('03-jt-james-chrome-intro-v1-transparent.mov',1080,1080,1)
gl=[]
for n,w,h,s in S:
    y,x=np.mgrid[:h,:w];gl.append(np.exp(-(((x-w/2)/(430*s))**2+((y-h/2+45)/(330*s))**2)*1.1)[...,None])
for f in range(150):
    t=f/30;im=Image.open(f'{F}/{f:04d}.png').convert('RGBA')
    fade=min(1,t/.3)*min(1,max(0,(149-f)/9))
    a=np.asarray(im).copy();a[...,3]=(a[...,3]*fade).astype(np.uint8);PA.stdin.write(a.tobytes())
    g=.10+.28*min(1,t/2.4)**2+(.38*np.exp(-(t-2.4)*3.2) if t>=2.4 else 0)
    for (n,w,h,s),p,gg in zip(S,P,gl):
        k=round(1080*s);q=np.asarray(im.resize((k,k),Image.LANCZOS) if k!=1080 else im).astype(float);B=gg*g*255
        B=np.repeat(B,3,2);x0,y0=(w-k)//2,(h-k)//2;al=q[...,3:]/255
        B[y0:y0+k,x0:x0+k]=q[...,:3]*al+B[y0:y0+k,x0:x0+k]*(1-al)
        p.stdin.write(np.clip(B*fade+np.roll(G,f*131,0)[:h,:w]*fade,0,255).astype(np.uint8).tobytes())
for p in P+[PA]:p.stdin.close();p.wait()
