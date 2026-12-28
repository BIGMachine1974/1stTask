import bpy,sys,json,numpy as np,time
from mathutils import Matrix,Vector
sys.path.insert(0,'/tmp/claude-0/s/808947065104/scratchpad')
import logo
a=json.loads(sys.argv[1]);D='/tmp/claude-0/s/808947065104/scratchpad/'
S=.01
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,col,rough,metal=1,coat=0,aniso=0,grain=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*[col]*3,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.05
    if grain:
        tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');n=nt.nodes.new('ShaderNodeTexNoise');bp=nt.nodes.new('ShaderNodeBump')
        mp.inputs['Scale'].default_value=(.35,60,60) if grain>0 else (60,)*3;n.inputs['Scale'].default_value=2.;n.inputs['Detail'].default_value=6
        bp.inputs['Strength'].default_value=abs(grain);bp.inputs['Distance'].default_value=.02
        nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
M=dict(chrome=dict(col=.93,rough=.045),satin=dict(col=.8,rough=.3),brushed=dict(col=.82,rough=.16,grain=.1),black=dict(col=.035,rough=.16,coat=1),gun=dict(col=.16,rough=.2,coat=.4))
face=mat('face',**M[a.get('face','chrome')]);side=mat('side',**M[a.get('side',a.get('face','chrome'))])
dep=a.get('depth',48)*S;bev=a.get('bevel',2.2)*S
for n,s in logo.shapes().items():
    P=logo.flat(s,48);cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
    sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
    for q,(x,y) in zip(sp.points,P):q.co=(x*S,-y*S,0,1)
    B=bev if n in 'TJ' else min(bev,a.get('lbev',2)*S)
    sp.use_cyclic_u=True;cu.extrude=dep/2-B;cu.bevel_depth=B;cu.bevel_resolution=5;cu.offset=-B
    o=bpy.data.objects.new(n,cu);sc.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    o.rotation_euler=(np.pi/2,0,0);o.location=(0,dep/2,0)
    me.materials.clear();me.materials.append(face);me.materials.append(side)
    for p in me.polygons:p.material_index=0 if abs(p.normal.z)>.05 else 1;p.use_smooth=True
    me.set_sharp_from_angle(angle=.6)
    bm=bmesh.new();bm.from_mesh(me)
    for e in bm.edges:
        fl=[abs(f.normal.z)>.9999 for f in e.link_faces]
        if len(fl)==2 and fl[0]!=fl[1]:e.smooth=False
    for f in bm.faces:
        if abs(f.normal.z)>.9999:f.smooth=False
    bm.to_mesh(me);bm.free()
if a.get('floor') is not None:
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002));f=bpy.context.object;f.data.materials.append(mat('fl',a['floor'],a.get('frough',.12),0,0));
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.clip_end=1000
W_,H_=a.get('res',[2576,1717]);k=a.get('k',1)
if a.get('match'):
    c=json.load(open(D+'bcam.json'));R=np.array(c['R']);T=np.array(c['T'])
    A=np.array([[1,0,0],[0,0,1],[0,-1,0.]])     # logo(x,y down,z in)->blender
    pos=A@(-R.T@T)*S; C=A@R.T@np.diag([1,-1,-1])
    mm=Matrix(C.tolist()).to_4x4();mm.translation=Vector(pos.tolist());co.matrix_world=mm
    cam.sensor_width=36;cam.lens=c['f']/2576*36;cam.shift_x=-(c['cx']-1288)/2576;cam.shift_y=(c['cy']-858.5)/2576
else:
    tg=Vector(a.get('target',[-.77,.2,2.5]));az,el,ds=a['cam'];az,el=np.radians([az,el])
    co.location=tg+Vector((ds*np.sin(az)*np.cos(el),-ds*np.cos(az)*np.cos(el),ds*np.sin(el)))
    q=(tg-co.location).to_track_quat('-Z','Y');co.rotation_euler=(q.to_matrix()@Matrix.Rotation(np.radians(a.get('roll',0)),3,'Z')).to_euler();cam.lens=a.get('lens',70)
    cam.shift_x,cam.shift_y=a.get('shift',[0,0])
# environment (equirect), row0=bottom
H,Wd=1024,2048;v=np.linspace(-90,90,H)[:,None];u=90-np.linspace(-180,180,Wd)[None,:]
E=np.zeros((H,Wd))+a.get('amb',.012)
sm=lambda x,w:1/(1+np.exp(-x/w))
for bx in a['env']:   # az,el,half w,half h,intensity,soft,[grad]
    az,el,w,h,I,sf=bx[:6];g=bx[6] if len(bx)>6 else 0
    du=(u-az+180)%360-180
    E=E+I*sm(w-abs(du),sf)*sm(h-abs(v-el),sf)*(np.clip(.5+(v-el)/(2*h)*g,0,1)*2 if g else 1)
if a.get('fcard'):
    bpy.context.view_layer.update();cp=np.array(co.matrix_world.translation);X=[]
    for x in(-4.1,2.55):
        for z in(0,5.):
            d=np.array([x,0,z])-cp;d[1]*=-1;d/=np.linalg.norm(d);X.append((np.degrees(np.arctan2(d[0],-d[1])),np.degrees(np.arcsin(d[2]))))
    X=np.array(X);print('REFL',np.round(X,1).tolist())
    fc=a['fcard'];m=fc.get('m',4);a0,a1,e0,e1=X[:,0].min()-m,X[:,0].max()+m,X[:,1].min(),X[:,1].max()
    ang=np.radians(fc.get('ang',90));U=((u+180)%360-180-(a0+a1)/2)/((a1-a0)/2);V=(v-(e0+e1)/2)/((e1-e0)/2)
    s=(U*np.cos(ang)+V*np.sin(ang))/(abs(np.cos(ang))+abs(np.sin(ang)));sp=fc['stops']
    g=np.interp(s,np.array([q[0] for q in sp])*2-1,[q[1] for q in sp])
    kk=sm(1.25-abs(U),.05)*sm(1.35-abs(V),.05)
    E=E*(1-kk)+g*kk
im=bpy.data.images.new('e',Wd,H,float_buffer=True);im.colorspace_settings.name='Non-Color'
px=np.ones((H,Wd,4),np.float32);px[...,:3]=E[...,None];im.pixels.foreach_set(px.ravel());im.pack()
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;t=nt.nodes.new('ShaderNodeTexEnvironment');t.image=im
bg=next(n for n in nt.nodes if n.type=='BACKGROUND');nt.links.new(t.outputs[0],bg.inputs[0])
w.cycles_visibility.camera=False
if a.get('noself'):
    for o in sc.objects:
        if o.type=='MESH':o.visible_glossy=False
r=sc.render;r.engine='CYCLES';r.resolution_x=int(W_*k);r.resolution_y=int(H_*k);r.film_transparent=a.get('floor') is None
sc.cycles.samples=a.get('spp',48);sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=a.get('exp',0)
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';r.filepath=D+'r/'+a['name']+'.png'
if a.get('threads'):r.threads_mode='FIXED';r.threads=a['threads']
if a.get('glb'):bpy.ops.export_scene.gltf(filepath=a['glb'],export_apply=True)
t0=time.time();bpy.ops.render.render(write_still=True);print('DONE',a['name'],time.time()-t0)
