import logo,cairosvg,numpy as np
from PIL import Image
O='/home/user/1stTask/jt-james-logo/'
S=logo.shapes();P={k:np.array(logo.flat(v)) for k,v in S.items()}
def bb(ks):a=np.vstack([P[k] for k in ks]);return a.min(0),a.max(0)
mk=['T','J'];nm=[k for k in S if k not in mk];allk=mk+nm
def lay(parts,pad):   # parts: (keys,scale,ox,oy)
    lo=np.full(2,1e9);hi=-lo
    for ks,s,ox,oy in parts:
        a,b=bb(ks);lo=np.minimum(lo,a*s+[ox,oy]);hi=np.maximum(hi,b*s+[ox,oy])
    w,h=hi-lo+2*pad;D=''
    for ks,s,ox,oy in parts:
        for k in ks:D+=logo.d(S[k],lambda x,y:(x*s+ox-lo[0]+pad,y*s+oy-lo[1]+pad),s)
    return w,h,D
a,b=bb(mk);c,e=bb(nm)
hs=(b[1]-a[1])*.40/(e[1]-c[1])
L={'stacked':[(allk,1,0,0)],'icon':[(mk,1,0,0)],'wordmark':[(nm,1,0,0)],
 'horizontal':[(mk,1,0,0),(nm,hs,b[0]+70-c[0]*hs,b[1]-e[1]*hs)]}
for n,p in L.items():
    w,h,D=lay(p,40)
    for col,hx,bgc in(('black','#000','#fff'),('white','#fff','#000')):
        f=lambda bg:f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}"><title>JT James</title>{bg}<path fill="{hx}" d="{D}"/></svg>'
        open(f'{O}vector/jt-james_{n}_{col}.svg','w').write(f(''))
        cairosvg.svg2pdf(bytestring=f('').encode(),write_to=f'{O}vector/jt-james_{n}_{col}.pdf')
        cairosvg.svg2png(bytestring=f('').encode(),write_to=f'{O}flat-png/jt-james_{n}_{col}_transparent.png',output_width=3000)
        if n=='stacked':cairosvg.svg2png(bytestring=f(f'<rect width="100%" height="100%" fill="{bgc}"/>').encode(),write_to=f'{O}flat-png/jt-james_{n}_{col}_on-{"white" if col=="black" else "black"}.png',output_width=3000)
# check sheet
im=Image.new('RGB',(1600,1500),'white')
from PIL import ImageDraw;ImageDraw.Draw(im).rectangle([800,0,1600,1500],fill='black')
y=20
for n in L:
    for i,col in enumerate(('black','white')):
        q=Image.open(f'{O}flat-png/jt-james_{n}_{col}_transparent.png');q.thumbnail((700,560 if n=='stacked' else 300));im.paste(q,(50+800*i,y),q)
    y+=q.height+15
im.save('flat.png')
