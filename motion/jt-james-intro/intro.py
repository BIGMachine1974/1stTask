# JT James chrome intro. usage: intro.py <outdir> <res> <samples> <threads> <frame,frame,... | start:stop:step>
import sys,json,os,time
D='/tmp/claude-0/s/808947065104/scratchpad/'   # holds render.py/logo.py from jt-james-logo/source
out,RES,SPP,TH,FR=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
FPS=30;N=150
cfg=dict(name='x',cam=[0,0,20.4],lens=92,target=[-.77,.2,2.5],res=[RES,RES],face='chrome',side='chrome',bevel=8,lbev=3.2,noself=1,amb=.012,
 fcard=dict(ang=90,stops=[[0,.8],[.2,.35],[.42,.012],[.45,1.0],[.7,.4],[1,.09]]),
 env=[[0,55,150,14,1.7,2],[0,-50,150,10,.6,3],[-60,0,8,60,1.4,2],[65,0,8,60,.9,2],[-32,0,4,60,.7,1.5],[34,0,9,60,.35,4],[105,0,14,60,1.1,3],[-105,0,12,60,1.0,3],[150,0,7,60,1.5,2],[-145,0,16,60,.6,4],[180,0,5,60,1.2,2]])
src=open(D+'render.py').read();src=src[:src.index("if a.get('threads')")]
sys.argv=['x',json.dumps(cfg)];exec(src)
sc.cycles.samples=SPP;r.threads_mode='FIXED';r.threads=TH;r.use_persistent_data=True;r.fps=FPS
r.use_motion_blur=True;r.motion_blur_shutter=.5
sc.cycles.adaptive_threshold=.05;r.image_settings.color_depth='8'
c01=lambda x:min(1,max(0,x));out3=lambda p:1-(1-c01(p))**3
def out_back(p,s=1.1):p=c01(p)-1;return p*p*((s+1)*p+s)+1
groups={'mark':['T','J'],'j':['j'],'a':['a'],'m':['m'],'e':['e1','e2','e3'],'s':['s']}
piv={}
for g,ks in groups.items():
    xs=[p[0] for k in ks for p in logo.flat(logo.shapes()[k])];ys=[-p[1] for k in ks for p in logo.flat(logo.shapes()[k])]
    cx=-.766 if g=='mark' else (min(xs)+max(xs))/2*S;cz=0 if g=='mark' else (min(ys)+max(ys))/2*S
    e=bpy.data.objects.new('p_'+g,None);sc.collection.objects.link(e);e.location=(cx,dep/2,cz);piv[g]=e
    for k in ks:o=bpy.data.objects[k];o.parent=e;o.location=(-cx,0,-cz)
from math import radians as rad
for f in range(-1,N+2):
    t=f/FPS
    e=piv['mark'];e.rotation_euler=(0,0,rad(-450*(1-out3(t/2.5))));e.keyframe_insert('rotation_euler',frame=f)
    for i,g in enumerate('james'):
        p=(t-1.25-.13*i)/.95;e=piv[g]
        e.rotation_euler=(0,0,rad(270*(1-out_back(p,.9))));s=max(1e-4,out3(p*1.6));e.scale=(s,s,s)
        e.keyframe_insert('rotation_euler',frame=f);e.keyframe_insert('scale',frame=f)
    co.location.y=.2-(22.6-2.2*out3(t/2.6)-.9*c01((t-2.2)/2.8));co.keyframe_insert('location',frame=f)
for act in bpy.data.actions:
    for l in act.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
t_node=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT');base=E.copy();last=None
def sweep(f):
    global last
    t=f/FPS;p=(t-2.7)/1.35
    if 0<p<1.26:
        c=-15+30*p;d=u-(c+ .55*v);d=(d+180)%360-180
        Z=base+ (2.6*np.exp(-(d/1.5)**2)+.5*np.exp(-((d+4.5)/.7)**2))*(abs(v)<25)
        key=f
    else:Z=base;key=-1
    if key!=last:
        px[...,:3]=Z[...,None];old=t_node.image   # a fresh image forces Cycles to reload the lighting
        ni=bpy.data.images.new(f'env{f}',Wd,H,float_buffer=True);ni.colorspace_settings.name='Non-Color';ni.pixels.foreach_set(px.ravel());ni.pack()
        t_node.image=ni;bpy.data.images.remove(old);last=key
fr=[int(x) for x in FR.split(',')] if ':' not in FR else list(range(*map(int,FR.split(':'))))
for f in fr:
    fn=f'{out}/{f:04d}.png'
    if os.path.exists(fn):continue
    t0=time.time();sweep(f);sc.frame_set(f);r.filepath=fn[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(r.filepath,fn);print('F',f,round(time.time()-t0,1),flush=True)
