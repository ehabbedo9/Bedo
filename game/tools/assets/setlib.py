import bpy,sys,os,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bmesh
from mathutils import Vector as V,Matrix,noise,Euler
A=os.environ['ASSET_DIR']; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def B(x,y,z): return V((x,-z,y))          # game space (y up) -> Blender
OBJ=[]; MATS={}
def tex(n,scale=1.,tint=(1,1,1),rough=None,bump=1.,box=True,name=None,sat=1.,val=1.):
    k=name or f'{n}_{scale}_{tint}_{val}'
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; N=t.nodes.new; co=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/scale,)*3; t.links.new(co.outputs['Object' if box else 'UV'],mp.inputs[0])
    def im(s,cs):
        f=f'{A}/tex/{n}_{s}.jpg'
        if not os.path.exists(f): return None
        x=N('ShaderNodeTexImage'); x.image=bpy.data.images.load(f,check_existing=True); x.image.colorspace_settings.name=cs; t.links.new(mp.outputs[0],x.inputs[0])
        if box: x.projection='BOX'; x.projection_blend=.35
        return x
    d=im('diff','sRGB'); h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; t.links.new(d.outputs[0],h.inputs['Color']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; t.links.new(h.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); t.links.new(mx.outputs[2],p.inputs['Base Color'])
    a=im('arm','Non-Color')
    if a: s=N('ShaderNodeSeparateColor'); t.links.new(a.outputs[0],s.inputs[0]); t.links.new(s.outputs[1],p.inputs['Roughness'])
    if rough is not None:
        for l in list(p.inputs['Roughness'].links): t.links.remove(l)
        p.inputs['Roughness'].default_value=rough
    # bump from luminance: works with box projection, unlike tangent normal maps
    b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=.55*bump; b.inputs['Distance'].default_value=.03; t.links.new(d.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal']); MATS[k]=m; return m
def plain(k,c,rough=.8,emit=0,sub=0):
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough
    if emit: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=emit
    if sub: p.inputs['Subsurface Weight'].default_value=sub
    MATS[k]=m; return m
def add(name,q,m,smooth=True,weight=1.):
    me=bpy.data.meshes.new(name); q.to_mesh(me); q.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(m); o['w']=weight
    for p in me.polygons: p.use_smooth=smooth
    OBJ.append(o); return o
def box(name,c,s,m,bev=.02,jit=0.,seg=1,rot=0.,weight=1.,cut=0,seed=0,tilt=(0,0)):
    q=bmesh.new(); bmesh.ops.create_cube(q,size=1)
    for v in q.verts: v.co=V((v.co.x*s[0],v.co.y*s[2],v.co.z*s[1]))
    if cut: bmesh.ops.subdivide_edges(q,edges=q.edges[:],cuts=cut,use_grid_fill=True)
    if bev: bmesh.ops.bevel(q,geom=[e for e in q.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6],offset=bev,segments=max(1,seg),affect='EDGES',profile=.6)
    if jit:
        for v in q.verts: v.co+=V(noise.noise_vector((v.co+V((seed,seed*2.,0)))*3.1))*jit
    R=Euler((tilt[0],tilt[1],rot)).to_matrix()
    for v in q.verts: v.co=R@v.co+B(*c)
    return add(name,q,m,bev>0 or cut>0,weight)
def lathe(name,c,prof,m,n=24,weight=1.,squash=1.):
    q=bmesh.new(); rows=[[q.verts.new(B(c[0]+math.cos(t)*r,c[1]+h,c[2]+math.sin(t)*r*squash)) for t in np.linspace(0,2*math.pi,n,endpoint=False)] for r,h in prof]
    for a,b in zip(rows,rows[1:]):
        for i in range(n): q.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bmesh.ops.remove_doubles(q,verts=q.verts[:],dist=1e-5); bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); return add(name,q,m,True,weight)
def tube(name,pts,r,m,n=8,weight=1.):
    q=bmesh.new(); P=[B(*p) for p in pts]; R=r if hasattr(r,'__len__') else [r]*len(P); rows=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.orthogonal().normalized(); 
        if rows: a=(la-d*la.dot(d)).normalized()
        la=a; b=d.cross(a); rows.append([q.verts.new(p+(a*math.cos(t)+b*math.sin(t))*R[i]) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
    for a,b in zip(rows,rows[1:]):
        for i in range(n): q.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    for r_ in(rows[0],rows[-1]): q.faces.new(r_)
    bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); return add(name,q,m,True,weight)
def grid(name,f,nu,nv,m,weight=1.,flip=False,keep=None):
    q=bmesh.new(); G=[[q.verts.new(B(*f(i/nu,j/nv))) for i in range(nu+1)] for j in range(nv+1)]
    for j in range(nv):
        for i in range(nu):
            if keep and not keep((i+.5)/nu,(j+.5)/nv): continue
            k=(G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]); q.faces.new(k[::-1] if flip else k)
    bmesh.ops.delete(q,geom=[v for v in q.verts if not v.link_faces],context='VERTS'); return add(name,q,m,True,weight)
def prop(n,c,s=1.,rot=0.,tris=2500,weight=1.,tilt=(0,0)):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/props/{n}/{n}.gltf'); new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']; others=[o.name for o in new if o.type!='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]
    if len(ms)>1: bpy.ops.object.join()
    o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); t=sum(len(p.vertices)-2 for p in o.data.polygons)
    if t>tris: md=o.modifiers.new('d','DECIMATE'); md.ratio=tris/t; bpy.ops.object.modifier_apply(modifier='d')
    z0=min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation(B(*c))@Euler((tilt[0],tilt[1],rot)).to_matrix().to_4x4()@Matrix.Scale(s,4)@Matrix.Translation((0,0,-z0))); o['w']=weight; o.name=n
    for nm in others:
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
    if o.data.uv_layers: o.data.uv_layers[0].name='UVMap'
    for mt in o.data.materials:   # pin each texture to its own UV set, the atlas becomes the active one later
        nt=mt.node_tree; u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'
        for x in nt.nodes:
            if x.type=='TEX_IMAGE' and not x.inputs[0].links: nt.links.new(u.outputs[0],x.inputs[0])
            if x.type=='NORMAL_MAP': x.uv_map='UVMap'
    OBJ.append(o); return o
def lamp(c,power,col=(1,.55,.22),r=.03):
    l=bpy.data.lights.new('l','POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=B(*c); sc.collection.objects.link(o); return o
def area(c,look,size,power,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size; o=bpy.data.objects.new('a',l); o.location=B(*c); o.rotation_euler=(B(*look)-B(*c)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def world(hdr=None,strength=1.,col=(0,0,0),yaw=0.):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; bg.inputs[1].default_value=strength; bg.inputs[0].default_value=(*col,1)
    if hdr:
        # game: azimuth atan2(z,x)-yaw ; Blender equirect looks up atan2(y,x) with y=-z, mirrored
        e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{A}/hdri/k8/{hdr}.hdr'); c=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,yaw); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],bg.inputs[0])
def nark(x): return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def srgb(x): return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def join():
    bpy.ops.object.select_all(action='DESELECT')
    for o in OBJ:
        uv=o.data.uv_layers.new(name='bake'); o.data.uv_layers.active=uv; o.data.uv_layers['bake'].active_render=False
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=0,scale_to_bounds=False,correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
        uv=o.data.uv_layers['bake']; ar=sum(p.area for p in o.data.polygons); d=np.empty(len(uv.data)*2,np.float32); uv.data.foreach_get('uv',d); d=d.reshape(-1,2); ua=0
        for p in o.data.polygons:
            k=[d[i] for i in p.loop_indices]; ua+=abs(sum(k[i][0]*k[(i+1)%len(k)][1]-k[(i+1)%len(k)][0]*k[i][1] for i in range(len(k))))/2
        d*=math.sqrt(ar/max(ua,1e-9))*.1*o.get('w',1.); uv.data.foreach_set('uv',d.ravel()); o.select_set(False)
    for o in OBJ: o.select_set(True)
    bpy.context.view_layer.objects.active=OBJ[0]; bpy.ops.object.join(); o=bpy.context.object; o.data.uv_layers.active=o.data.uv_layers['bake']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0012,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); return o
def bake(name,size=2048,spp=48,exposure=1.,kind='COMBINED',q=84):
    o=join(); print(name,'tris',sum(len(p.vertices)-2 for p in o.data.polygons)); im=bpy.data.images.new('bk',size,size,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
    for m in o.data.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.max_bounces=5; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; sc.render.bake.margin=6; sc.render.threads_mode='AUTO'
    def run(t):
        k=dict(type=t); 
        if t=='DIFFUSE': k['pass_filter']={'COLOR'}
        bpy.ops.object.bake(**k); a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); return a.reshape(size,size,4)[:,:,:3].copy()
    if kind=='COMBINED': a=run('COMBINED')*exposure; a=srgb(nark(a))
    else: d=run('DIFFUSE'); ao=run('AO'); a=srgb(np.clip(d*(.25+.75*ao),0,1))
    z=bpy.data.images.new('o',size,size,alpha=False); z.colorspace_settings.name='sRGB'; z.pixels.foreach_set(np.dstack([a,np.ones((size,size),np.float32)]).astype(np.float32).ravel()); z.filepath_raw=f'{A}/out/sets/{name}.webp'; z.file_format='WEBP'; z.save(quality=q)
    for u in [u.name for u in o.data.uv_layers if u.name!='bake']: o.data.uv_layers.remove(o.data.uv_layers[u])
    for ca in list(o.data.color_attributes): o.data.color_attributes.remove(ca)
    e=bpy.data.materials.new('Baked'); o.data.materials.clear(); o.data.materials.append(e)
    for p in o.data.polygons: p.material_index=0
    for x in list(bpy.data.objects):
        if x is not o: bpy.data.objects.remove(x)
    o.name=name; bpy.ops.export_scene.gltf(filepath=f'{A}/out/sets/{name}.glb',export_format='GLB',export_yup=True,export_animations=False,export_normals=kind!='COMBINED'); print(name,'glb',os.path.getsize(f'{A}/out/sets/{name}.glb'),'webp',os.path.getsize(f'{A}/out/sets/{name}.webp'))
def fbm(p,o=4,f=1.): return noise.fractal(V(p)*f,1.,2.,o)
