# Clean geometry for the JT James logo. y down, baseline = 0.
import numpy as np, json
from math import cos,sin,pi,atan2,hypot
CX=-76.6; G=9.6; W=90.5          # mirror axis, half gap, stem width
XR=328.6                          # half width of arms
TOP,BAR=-592.,-502.4; AT,AB=-227.,-137.
JTOP=-486.
YS=.843   # true height ratio, recovered from the original's camera
def load():
    try: return json.load(open('/tmp/claude-0/s/808947065104/scratchpad/curves.json'))
    except Exception: return dict(o=[-300,.6,170,.6],i=[-310,.6,75,.6])
def arm(s,cur,top_pts):
    """s=+1 T side, -1 J side. returns segs"""
    X=lambda d:CX+s*d
    oy,ok1,ox,ok2=cur['o']; iy,ik1,ix,ik2=cur['i']
    a,b=G,G+W
    return [('L',X(a),oy),('C',X(a),oy+ok1*(AB-oy),X(a+ox)-s*ok2*ox,AB,X(a+ox),AB),
            ('L',X(XR),AB),('L',X(XR),AT),('L',X(b+ix),AT),
            ('C',X(b+ix)-s*ik2*ix,AT,X(b),iy+ik1*(AT-iy),X(b),iy)]
def shapes():
    c=load(); S={}
    S['T']=[[('M',-183,TOP),('L',173.6,TOP),('L',114.2,BAR),('L',CX+G+W,BAR)]+
        [None]]
    t=arm(1,c,None)
    S['T']=[('M',-183,TOP),('L',-242,BAR),('L',CX+G,BAR)]+t+[('L',CX+G+W,BAR),('L',114.6,BAR),('L',173.6,TOP),('Z',)]
    S['J']=[('M',CX-G-W,JTOP),('L',CX-G,JTOP)]+arm(-1,c,None)+[('Z',)]
    h=8.1; yt,ym,yb=-105.1,-56.6,-8.1
    A=lambda x,y,r,sw,lg=0:('A',r,lg,sw,x,y)
    # J
    x0,cx,cy,r=-300.9,-354.9,-63.5,54.; th=pi-0.30
    e=lambda rr:(cx+rr*cos(th),cy+rr*sin(th))
    S['j']=[('M',x0-h,yt),A(x0+h,yt,h,1),('L',x0+h,cy),A(*e(r+h),r+h,1),A(*e(r-h),h,1),A(x0-h,cy,r-h,0),('Z',)]
    # A
    ax,ay=-180.9,yt; bx,by=-287.6,yb-1.6
    d=hypot(ax-bx,ay-by);ux,uy=(ax-bx)/d,(ay-by)/d; nx,ny=uy,-ux   # n = upper-left normal
    t=((ax-h)-(bx-nx*h))/ux; iy=by-ny*h+t*uy
    S['a']=[('M',bx+nx*h,by+ny*h),('L',ax+nx*h,ay+ny*h),A(ax+h,ay,h,1),('L',ax+h,yb),A(ax-h,yb,h,1),('L',ax-h,iy),('L',bx-nx*h,by-ny*h),A(bx+nx*h,by+ny*h,h,1),('Z',)]
    # M
    l,rr,mx,my=-142.4,-35.4,-88.9,-58.2; hh=h+.4
    d=hypot(mx-l,my-yt);ux,uy=(mx-l)/d,(my-yt)/d; k=hh/ux   # vertical half thickness
    px,py=uy,-ux
    iy=yt+k+h*uy/ux
    S['m']=[('M',l-h,yb),('L',l-h,yt),A(l+px*hh,yt+py*hh,h,1),('L',mx,my-k),('L',rr-px*hh,yt+py*hh),A(rr+h,yt,h,1),('L',rr+h,yb),A(rr-h,yb,h,1),('L',rr-h,iy),('L',mx,my+k),('L',l+h,iy),('L',l+h,yb),A(l-h,yb,h,1),('Z',)]
    for n,y in zip('123',(yt,ym,yb)):
        a,b=-.8,107.3
        S['e'+n]=[('M',a,y-h),('L',b,y-h),A(b,y+h,h,1),('L',a,y+h),A(a,y-h,h,1),('Z',)]
    q=(ym-yt)/2; L,R=165.9,225.9; a,b=250.2,141.2
    S['s']=[('M',a,yt-h),A(a,yt+h,h,1),('L',L,yt+h),A(L,ym-h,q-h,0),('L',R,ym-h),A(R,yb+h,q+h,1),('L',b,yb+h),A(b,yb-h,h,1),('L',R,yb-h),A(R,ym+h,q-h,0),('L',L,ym+h),A(L,yt-h,q+h,1),('Z',)]
    return S
def flat(segs,n=40):
    P=[]
    for s in segs:
        if s[0] in'ML':P.append((s[1],s[2]))
        elif s[0]=='C':
            p0=np.array(P[-1]);c1,c2,p3=[np.array(s[i:i+2]) for i in(1,3,5)]
            for t in np.linspace(0,1,n+1)[1:]:P.append(tuple((1-t)**3*p0+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*p3))
        elif s[0]=='A':
            _,r,lg,sw,x,y=s;x0,y0=P[-1];dx,dy=x-x0,y-y0;d=hypot(dx,dy);r=max(r,d/2)
            hh=(max(0,r*r-d*d/4))**.5*(1 if lg!=sw else -1)
            cx,cy=(x0+x)/2-dy/d*hh,(y0+y)/2+dx/d*hh
            a0,a1=atan2(y0-cy,x0-cx),atan2(y-cy,x-cx)
            if sw and a1<a0-1e-9:a1+=2*pi
            if not sw and a1>a0+1e-9:a1-=2*pi
            m=max(8,int(abs(a1-a0)/pi*n))
            for t in np.linspace(0,1,m+1)[1:]:P.append((cx+r*cos(a0+t*(a1-a0)),cy+r*sin(a0+t*(a1-a0))))
    out=[P[0]]
    for p in P[1:]:
        if hypot(p[0]-out[-1][0],p[1]-out[-1][1])>1e-3:out.append(p)
    if hypot(out[0][0]-out[-1][0],out[0][1]-out[-1][1])<1e-3:out.pop()
    return [(x,y*YS) for x,y in out]
def d(segs,f=lambda x,y:(x,y),k=1):
    o=[]
    g=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
    for s in segs:
        if s[0]=='Z':o.append('Z')
        elif s[0]=='A':x,y=f(s[4],s[5]*YS);o.append(f'A{g(s[1]*k)} {g(s[1]*k*YS)} 0 {s[2]} {s[3]} {g(x)} {g(y)}')
        else:o.append(s[0]+' '.join(g(v) for i in range(1,len(s),2) for v in f(s[i],s[i+1]*YS)))
    return ''.join(o)
