# Original synthesised sound for the intro (no licensed audio). usage: sound.py out.wav
import numpy as np,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;N=sr*5;t=np.arange(N)/sr;r=np.random.default_rng(4);M=np.zeros((2,N))
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
# spin whooshes: one per half turn, following the picture's easing
ang=450*(1-(1-np.clip(t/2.5,0,1))**3);vel=(1-np.clip(t/2.5,0,1))**2
n=r.standard_normal(N);air=bp(n,250,1400)*.6+bp(n,1400,5000)*.35
pulse=np.abs(np.sin(np.radians(ang)))**3;w=air*(vel**.6)*(.25+.75*pulse)*np.clip(t/.15,0,1)
pan=.5+.4*np.sin(np.radians(ang));M+=np.stack([w*(1-pan),w*pan])*1.1
def ping(at,f0,d,g,p,parts):
    i=int(at*sr);x=np.arange(N-i)/sr;s=sum(a*np.sin(2*np.pi*f0*k*x)*np.exp(-x*d*(1+.35*j)) for j,(k,a) in enumerate(parts))
    s*=np.clip(x/.002,0,1);M[0,i:]+=s*g*(1-p);M[1,i:]+=s*g*p
metal=[(1,1),(2.76,.6),(5.4,.35),(8.93,.18)]
for i,f in enumerate((520,585,660,780,880)):ping(1.62+.13*i,f,9,.10,.2+.15*i,metal)   # letters clink in
# lock-in hit at 2.4s
i=int(2.4*sr);x=np.arange(N-i)/sr
boom=np.sin(2*np.pi*(42*x+ 60*(1-np.exp(-x*18))/18))*np.exp(-x*2.6)*.85+bp(r.standard_normal(N-i),60,900)*np.exp(-x*28)*1.3
M[:,i:]+=boom;ping(2.4,196,1.7,.13,.5,metal)
b=int(1.5*sr);ri=np.clip((t-1.5)/.9,0,1)**3*(t<2.4);M+=bp(r.standard_normal(N),2000,9000)*ri*.16       # riser
# shimmer with the light sweep
s=np.exp(-((t-3.35)/.33)**2);sh=sum(np.sin(2*np.pi*f*t+j)*(.5+.5*np.sin(2*np.pi*(5+j)*t)) for j,f in enumerate((2093,2637,3136,4186)))
pn=np.clip((t-2.7)/1.3,0,1);M+=np.stack([sh*s*(1-pn),sh*s*pn])*.06
ir=r.standard_normal((2,int(1.8*sr)))*np.exp(-np.arange(int(1.8*sr))/sr*3.6);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
M=M+.22*np.stack([fftconvolve(M[c],ir[c])[:N] for c in(0,1)])
M*=np.clip((5-t)/.5,0,1);M=np.tanh(M/np.abs(M).max()*1.5);M*=.84/np.abs(M).max()
wavfile.write(sys.argv[1],sr,(M.T*32767).astype(np.int16))
