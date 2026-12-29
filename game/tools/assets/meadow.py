"""Grasses, flowers and bushes (Poly Haven, CC0) photographed from the side into one picture with transparency: public/assets/tex/meadow.webp
   $PY meadow.py <tile 0-7> <outdir>  renders one tile;   python3 meadow.py pack <dir> <out.webp>  puts the eight together"""
import sys,os,random
G,U,E,B='grass_medium_02','flower_ursinia','flower_empodium','shrub_02'
TILES=[([(G,k) for k in 'deedce'],'dry',.62),([(G,k) for k in 'bcdedbec'],'dry2',.62),([(G,k) for k in 'dcebdedc'],'green',.62),([(U,'a'),(G,'c'),(U,'b'),(G,'d'),(U,'c'),(U,'d'),(G,'b')],'red',.62),([(E,k) for k in 'abcadbc'],'lift',.66),([(U,'b'),(G,'b'),(U,'a'),(U,'c'),(G,'c'),(U,'d')],'white',.62),([(B,'a')],'lift',1.9),([(B,'c')],'lift',2.3)]
def render(i,out):
    import bpy,math; A=os.environ['ASSET_DIR']+'/props/'; keys,kind,W=TILES[i]; random.seed(i+3); bpy.ops.wm.read_factory_settings(use_empty=True); [bpy.ops.import_scene.gltf(filepath=f'{A}{n}/{n}.gltf') for n in sorted({n for n,_ in keys})]; src={o.name:o for o in bpy.data.objects if o.type=='MESH'}; S=bpy.context.scene
    use=[]
    for k,(n,s) in enumerate(keys):
        o=next((v for m,v in sorted(src.items()) if m.startswith(n) and m.endswith(f'_{s}_LOD0') or m.endswith(f'_{s}')),None)
        if o is None: raise SystemExit(f'{n}: no {s} in {list(src)}')
        c=o.copy(); S.collection.objects.link(c); use.append(c); f=(k+.5)/len(keys)-.5; c.parent=None; c.location=(f*W*(.62 if len(keys)>1 else 0),random.uniform(-.06,.06),0); c.rotation_mode='XYZ'; c.rotation_euler=(0,0,random.random()*6.28); q=random.uniform(.92,1.12)*(1.25 if n==U and kind=='red' else 1); c.scale=(q,q,q)
    for o in src.values(): o.hide_render=True
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.95
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=W; c=bpy.data.objects.new('c',cd); S.collection.objects.link(c); a=math.radians(12); c.location=(0,-4*math.cos(a),W/2+4*math.sin(a)-.01); c.rotation_euler=(math.pi/2-a,0,0); S.camera=c
    S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=24; S.cycles.use_denoising=False; S.cycles.max_bounces=3; S.cycles.transparent_max_bounces=24; S.render.threads_mode='FIXED'; S.render.threads=2; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=512; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=f'{out}/{i}.png'; bpy.ops.render.render(write_still=True)
def pack(d,out):
    import numpy as np; from PIL import Image,ImageFilter; big=np.zeros((1024,2048,4),np.float32)
    for i,t in enumerate(TILES):
        a=np.asarray(Image.open(f'{d}/{i}.png').convert('RGBA')).astype(np.float32)/255; r,g,b=a[...,0].copy(),a[...,1].copy(),a[...,2].copy(); L=r*.3+g*.59+b*.11
        kind=t[1]; pet=np.clip(((r-b)-.28)*4,0,1)*np.clip((r-g+.02)*7,0,1)*(r>.38)*(kind in('red','white'))
        if kind.startswith('dry'): k=1 if kind=='dry' else .8; T=np.stack([.96*L**.85*1.45,.79*L**.85*1.42,.47*L**.85*1.36],-1); a[...,:3]=a[...,:3]*(1-k)+T*k
        elif kind=='green': a[...,:3]=np.stack([.62*L**.8*1.5,.74*L**.8*1.5,.34*L**.8*1.5],-1)
        else: a[...,:3]=np.clip(a[...,:3]*1.05,0,1)**.68
        if kind=='red': a[...,:3]=a[...,:3]*(1-pet[...,None])+np.stack([.70*r+.12,.07*g+.03,.08*g+.05],-1)*pet[...,None]
        if kind=='white': a[...,:3]=a[...,:3]*(1-pet[...,None])+np.stack([.25*r+.72,.35*g+.72,.35*g+.62],-1)*pet[...,None]
        c=a[...,:3]*a[...,3:]; k=a[...,3].copy() # colour runs on past the edge of every leaf
        for _ in range(20):
            C=sum(np.roll(c,s,x) for x in(0,1) for s in(1,-1)); K=sum(np.roll(k,s,x) for x in(0,1) for s in(1,-1)); e=(k<.02)&(K>0); c[e]=C[e]/K[e][:,None]*.03; k[e]=.03
        a[...,:3]=np.where(k[...,None]>0,c/np.maximum(k[...,None],1e-4),a[...,:3][a[...,3]>.5].mean(0) if (a[...,3]>.5).any() else .3); a[-2:,:,3]=0; a[:2,:,3]=0; a[:,:2,3]=0; a[:,-2:,3]=0; big[(i//4)*512:(i//4+1)*512,(i%4)*512:(i%4+1)*512]=a
    Image.fromarray((big.clip(0,1)*255).astype(np.uint8)).save(out,quality=84,exact=True,method=6); print(out,os.path.getsize(out))
if sys.argv[1]=='pack': pack(*sys.argv[2:4])
else: render(int(sys.argv[1]),sys.argv[2])
