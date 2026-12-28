"""Builds one game character GLB (no animation) from CC0 MakeHuman assets. Usage: python chars.py <name>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from specs import SPECS
import bmesh,math,glob,gzip,random
import numpy as np
from mathutils import Matrix,Vector,noise
from mathutils.kdtree import KDTree
name=sys.argv[1]; LO=name.endswith('_lo'); S=dict(SPECS[name[:-3] if LO else name])
if LO: S['lod']=.24; S['skin_size']=1024
H=svc('.services.humanservice','HumanService'); TS=svc('.services.targetservice','TargetService')
SYS=A+'/packs/hm08-mh_system_CC0/assets/'; VK=A+'/packs/hm08-RP_Viking_set_CC0/assets/'
TG=A+'/mpfb2/src/mpfb/data/targets/'
m=dict(gender=1.,age=.55,muscle=.5,weight=.45,proportions=.6,height=.5,cupsize=.4,firmness=.6,race=dict(asian=.1,caucasian=.7,african=.2)); m.update(S.get('macro',{}))
b=H.create_human(macro_detail_dict=m)
for t,w in S.get('face',{}).items():
    fs=[t] if os.path.exists(TG+t+'.target.gz') else [t.replace('/','/l-',1),t.replace('/','/r-',1)]
    for f in fs: TS.load_target(b,TG+f+'.target.gz',weight=w)
rig=H.add_builtin_rig(b,'cmu_mb'); rig.name='Rig'
B=rig.data.bones; J=lambda n:B[n].head_local.copy()
# ---------- expression morphs, as deltas on the base mesh
U=TG+'expression/units/caucasian/'
EXP={'blink':[('eye-left-closure',1),('eye-right-closure',1)],'talk':[('mouth-open',.75)],
     'sorrow':[('eyebrows-left-inner-up',.9),('eyebrows-right-inner-up',.9),('mouth-depression',.55)],
     'smile':[('mouth-corner-puller',.6),('eye-left-slit',.25),('eye-right-slit',.25)]}
nb=len(b.data.vertices); D={}
def keyco(k): a=np.empty(nb*3,dtype=np.float32); k.data.foreach_get('co',a); return a.reshape(-1,3)
for e,l in EXP.items():
    d=np.zeros((nb,3),dtype=np.float32)
    for f,w in l:
        before=set(k.name for k in b.data.shape_keys.key_blocks)
        TS.load_target(b,U+f+'.target.gz',weight=0.0)
        k=[k for k in b.data.shape_keys.key_blocks if k.name not in before][0]
        d+=w*(keyco(k)-keyco(b.data.shape_keys.key_blocks[0])); b.shape_key_remove(k)
    D[e]=d
def clo_delta(path,n):
    rows=[];on=False
    for l in open(path,errors='ignore'):
        p=l.split()
        if not p: continue
        if p[0]=='verts': on=True; continue
        if on:
            if len(rows)==n: break
            try: v=[float(x) for x in p]
            except ValueError:
                if rows: break
                continue
            rows.append(([int(v[0])]*3,[1,0,0]) if len(v)==1 else ([int(x) for x in v[:3]],v[3:6]))
    I=np.array([r[0] for r in rows]); W=np.array([r[1] for r in rows],dtype=np.float32)
    assert len(I)==n,(path,len(I),n)
    return {e:(d[I]*W[:,:,None]).sum(1) for e,d in D.items()}
# ---------- images
def loadimg(p,size=None):
    i=bpy.data.images.load(p,check_existing=False)
    if size: i.scale(size,size)
    a=np.empty(len(i.pixels),dtype=np.float32); i.pixels.foreach_get(a); a=a.reshape(i.size[1],i.size[0],-1)
    if a.shape[2]==3: a=np.dstack([a,np.ones(a.shape[:2],np.float32)])
    bpy.data.images.remove(i); return a
def mkimg(n,a,cs='sRGB'):
    i=bpy.data.images.new(n,a.shape[1],a.shape[0],alpha=True); i.colorspace_settings.name=cs
    i.pixels.foreach_set(a.astype(np.float32).clip(0,1).ravel()); i.update(); i.pack(); return i
def diff_of(mh):
    for f in (mh,):
        for l in open(f,errors='ignore'):
            if l.startswith('diffuseTexture'): return os.path.join(os.path.dirname(f),l.split(None,1)[1].strip())
def mat(n,im=None,nm=None,alpha=False,rough=.7,vcol=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough
    if im:
        x=t.nodes.new('ShaderNodeTexImage'); x.image=im; t.links.new(x.outputs['Color'],p.inputs['Base Color'])
        if alpha:
            r=t.nodes.new('ShaderNodeMath'); r.operation='ROUND'; t.links.new(x.outputs['Alpha'],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Alpha'])
    if nm:
        x=t.nodes.new('ShaderNodeTexImage'); x.image=nm; q=t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs['Color'],q.inputs['Color']); t.links.new(q.outputs[0],p.inputs['Normal'])
    if vcol:
        v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; t.links.new(v.outputs[0],p.inputs['Base Color'])
    return m
def blur(a,n):
    for _ in range(n): a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
# ---------- fitted assets
bones={x.name for x in B}
hairparts=[]; delta={}
def asset(path,n,mh=None):
    o=H.add_mhclo_asset(path,b,asset_type='Clothes',subdiv_levels=0,material_type='MAKESKIN'); o.name=n
    delta[n]=clo_delta(path,len(o.data.vertices)); o['tex']=diff_of(mh or path.replace('.mhclo','.mhmat')) or ''
    return o
eyes=asset(SYS+'eyes/low-poly/low-poly.mhclo','Eyes',SYS+'eyes/materials/brown.mhmat')
brow=asset(SYS+f"eyebrows/{S.get('brows','eyebrow010')}/{S.get('brows','eyebrow010')}.mhclo",'Brows')
lash=asset(SYS+'eyelashes/eyelashes02/eyelashes02.mhclo','Lashes'); hairparts=[(brow,3),(lash,4)]
if S.get('hair') or S.get('veil'): hairparts.append((asset(SYS+f"hair/{S.get('hair','long01')}/{S.get('hair','long01')}.mhclo",'Scalp'),0))
if S.get('beard',True) and m['gender']>.5:
    bd=asset(VK+'clothes/beard_viking/beardviking.mhclo','Beard'); mo=asset(VK+'clothes/moustache_viking/moustacheviking.mhclo','Moustache'); hairparts+=[(bd,1),(mo,2)]
# ---------- freeze base shape
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=b; b.select_set(True)
if b.data.shape_keys: bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
for o in [b,eyes]+[x for x,_ in hairparts]:
    if o.data.shape_keys: bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    for md in list(o.modifiers):
        if md.type!='ARMATURE': o.modifiers.remove(md)
gi={g.name:g.index for g in b.vertex_groups}
ing=lambda v,n:any(g.group==gi[n] for g in v.groups)
idx2n={g.index:g.name for g in b.vertex_groups}
def dom(v):
    g=[(g.weight,idx2n[g.group]) for g in v.groups if idx2n[g.group] in bones]; return max(g)[1] if g else ''
DOM=[dom(v) for v in b.data.vertices]; BODY=[ing(v,'body') for v in b.data.vertices]
hip=J('LowerBack').z; waist=hip+.07; nk=J('Neck'); hd=J('Head'); sh=J('LeftArm'); knee=J('LeftLeg').z
# ---------- collider for cloth
def sub(keep,n):
    o=b.copy(); o.data=b.data.copy(); o.name=n; bpy.context.collection.objects.link(o)
    for md in list(o.modifiers): o.modifiers.remove(md)
    q=bmesh.new(); q.from_mesh(o.data); q.verts.ensure_lookup_table()
    bmesh.ops.delete(q,geom=[v for v in q.verts if not keep[v.index]],context='VERTS'); q.to_mesh(o.data); q.free(); return o
coll=sub(BODY,'Collider')
def bisect(q,co,no): bmesh.ops.bisect_plane(q,geom=q.verts[:]+q.edges[:]+q.faces[:],plane_co=co,plane_no=no,clear_outer=True)
def hemline(q,it=10):
    bv=[v for v in q.verts if v.is_boundary]; nb_={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bv}
    for _ in range(it):
        n={v:(v.co*.5+sum((o.co for o in nb_[v]),Vector())*(.5/len(nb_[v]))) for v in bv if len(nb_[v])==2}
        for v,c in n.items(): v.co=c
sx=dict(use_axis_x=True,use_axis_y=True,use_axis_z=True)
TOR={'Hips','LowerBack','Spine','Spine1','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftForeArm','RightForeArm','Neck','LHipJoint','RHipJoint'}
hem=S.get('hem',.07); sleeve=S.get('sleeve',1.0)
keep=[(ing(v,'helper-skirt')) or (ing(v,'helper-tights') and DOM[v.index] in TOR and v.co.z>(hip-.04 if abs(v.co.x)<.25 else 0)) for v in b.data.vertices]
isk=[ing(v,'helper-skirt') for v in b.data.vertices]
robe=sub(keep,'Robe')
q=bmesh.new(); q.from_mesh(robe.data); q.normal_update(); q.verts.ensure_lookup_table()
kept=[i for i in range(nb) if keep[i]]
arm={s:(J(s+'Arm'),J(s+'Hand')) for s in('Left','Right')}
for v in q.verts:
    i=kept[v.index]; p=v.co; d=DOM[i]
    if isk[i]:
        f=max(0,(hip-p.z)/hip); p.x*=1.05+.16*f; p.y*=1.06+.3*f
        if p.z<knee: p.z=hem+(p.z-.0)*(knee-hem)/knee if hem<.2 else p.z
    elif 'Arm' in d:
        s='Left' if 'Left' in d else 'Right'; a,w=arm[s]; t=max(0,min(1,(p-a).dot(w-a)/(w-a).length_squared)); p+=v.normal*(.014+.030*t)
    else: p+=v.normal*.013
lay=q.verts.layers.int.new('sk')
for v in q.verts: v[lay]=1 if isk[kept[v.index]] else 2 if ('Arm' in DOM[kept[v.index]] or 'Hand' in DOM[kept[v.index]]) else 0
def cutpart(flag,z,no):
    g=[v for v in q.verts if v[lay]==flag]; gs=set(g); es=[e for e in q.edges if e.verts[0] in gs and e.verts[1] in gs]; fs=[f for f in q.faces if f.verts[0] in gs]
    r=bmesh.ops.bisect_plane(q,geom=g+es+fs,plane_co=Vector((0,0,z)),plane_no=Vector((0,0,no)),clear_outer=True)
    return [e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
skt=max(v.co.z for v in q.verts if v[lay]==1); zt=min(waist+.012,skt+.05); e1=cutpart(0,zt,-1); e2=cutpart(1,min(waist-.012,skt-.05),1)
e1=[e for e in e1 if e.is_valid and e.is_boundary]; e2=[e for e in e2 if e.is_valid and e.is_boundary]; print('hand z',round(J('LeftHand').z,2),'x',round(J('LeftHand').x,2),'waist',round(waist,2)); print('waist loops',len(e1),len(e2),'skirt top',round(skt-waist,3))
bmesh.ops.bridge_loops(q,edges=e1+e2); bmesh.ops.recalc_face_normals(q,faces=q.faces[:])
if sum((f.calc_center_median().xy-Vector((0,.0))).dot(f.normal.xy) for f in q.faces)<0: bmesh.ops.reverse_faces(q,faces=q.faces[:])
bmesh.ops.subdivide_edges(q,edges=q.edges[:],cuts=1,use_grid_fill=True,smooth=.6)
for _ in range(2): bmesh.ops.smooth_vert(q,verts=[v for v in q.verts if not v.is_boundary],factor=.4,**sx)
bisect(q,Vector((0,nk.y,nk.z-.002)),Vector((0,-.45,1)).normalized())
if hem>.2: bisect(q,Vector((0,0,hem)),Vector((0,0,-1)))
if sleeve<1:
    for s in('Left','Right'):
        a,w=arm[s]; g_=[v for v in q.verts if v.co.x*a.x>0 and abs(v.co.x)>sh.x+.03 and (v.co-a-(w-a)*((v.co-a).dot(w-a)/(w-a).length_squared)).length<.13 and (v.co-a).dot(w-a)>0]; gs=set(g_)
        bmesh.ops.bisect_plane(q,geom=g_+[e for e in q.edges if e.verts[0] in gs and e.verts[1] in gs]+[f for f in q.faces if all(v in gs for v in f.verts)],plane_co=a+(w-a)*sleeve,plane_no=(w-a).normalized(),clear_outer=True)
hemline(q,8)
q.to_mesh(robe.data); q.free()
def getco(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(o,a): o.data.vertices.foreach_set('co',a.astype(np.float32).ravel()); o.data.update()
def ev(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); e.to_mesh_clear(); return a.reshape(-1,3)
sc=bpy.context.scene; BN=[x.name for x in B]
def wmat(o):
    W=np.zeros((len(o.data.vertices),len(BN)),np.float32); mp={g.index:BN.index(g.name) for g in o.vertex_groups if g.name in bones}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in mp: W[v.index,mp[g.group]]=g.weight
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
def setw(o,W):
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    W=W.copy(); part=np.sort(W,1)[:,-4][:,None]; W[W<part]=0; W/=np.maximum(W.sum(1,keepdims=True),1e-6)
    for j,n in enumerate(BN):
        nz=np.nonzero(W[:,j]>.004)[0]
        if len(nz):
            g=o.vertex_groups.new(name=n)
            for i in nz: g.add([int(i)],float(W[i,j]),'REPLACE')
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
def edges(o): a=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',a); return a.reshape(-1,2)
def smoothw(W,E,mask,it):
    n=len(W); deg=np.bincount(E.ravel(),minlength=n)[:,None]+1e-6
    for _ in range(it):
        s=np.zeros_like(W); np.add.at(s,E[:,0],W[E[:,1]]); np.add.at(s,E[:,1],W[E[:,0]]); W=np.where(mask[:,None],.4*W+.6*s/deg,W)
    return W
def robew(o):
    W=wmat(o); P=getco(o); E=edges(o); ix=BN.index; low=(P[:,2]<hip-.02)&(np.abs(P[:,0])<.4)
    for s in('Left','Right'):
        for ft in('Foot','ToeBase'): W[:,ix(s+'Leg')]+=W[:,ix(s+ft)]; W[:,ix(s+ft)]=0
    W=smoothw(W,E,low|((P[:,2]<hip+.02)&(np.abs(P[:,0])<.4)),45 if hem<.2 else 10); return setw(o,smoothw(W,E,np.ones(len(W),bool),3))
# pose used while draping: arms relaxed at the sides
PM=np.tile(np.eye(4,dtype=np.float32),(len(BN),1,1))
def posed():
    from mathutils import Euler
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    for s,sg in(('Left',1),('Right',-1)):
        bn=rig.pose.bones[s+'Arm']; M=bn.bone.matrix_local; d=(J(s+'Hand')-J(s+'Arm')).normalized(); t=V((sg*math.sin(math.radians(17)),-.02,-math.cos(math.radians(17)))); r=d.rotation_difference(t)
        q=M.to_quaternion(); bn.rotation_quaternion=q.inverted()@r@q
    bpy.context.view_layer.update()
    for i,n in enumerate(BN):
        pb=rig.pose.bones[n]; PM[i]=np.array(pb.matrix@pb.bone.matrix_local.inverted())
V=Vector; posed()
def skin(P,W,inv=False):
    M=np.einsum('vb,bij->vij',W,PM); 
    if inv: M=np.linalg.inv(M)
    return np.einsum('vij,vj->vi',M[:,:3,:3],P)+M[:,:3,3]
WR=robew(robe)
for md in list(coll.modifiers): coll.modifiers.remove(md)
setco(coll,skin(getco(coll),wmat(coll))); coll.modifiers.new('c','COLLISION'); coll.collision.thickness_outer=.006; coll.collision.cloth_friction=12
def drape(o,pin,frames=26,grow=.07,bend=.4,mass=.25):
    g=o.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0: g.add([i],float(w),'REPLACE')
    md=o.modifiers.new('cl','CLOTH'); s=md.settings; s.quality=5; s.mass=mass; s.tension_stiffness=15; s.compression_stiffness=8; s.shear_stiffness=5; s.bending_stiffness=bend; s.air_damping=3
    s.vertex_group_mass='pin'; s.shrink_min=-grow; s.shrink_max=-grow; s.pin_stiffness=1
    md.collision_settings.collision_quality=3; md.collision_settings.distance_min=.006; md.point_cache.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
    a=ev(o); o.modifiers.remove(md); o.vertex_groups.remove(o.vertex_groups['pin']); sc.frame_set(1); return a
P0=getco(robe); rad=np.hypot(P0[:,0],P0[:,1]-nk.y); base=skin(P0,WR)
pin=np.clip((.15-rad)/.05,0,1)*(P0[:,2]>nk.z-.1)
torso=sum(WR[:,BN.index(k)] for k in BN if 'Arm' in k or 'Hand' in k)<.15; pin=np.maximum(pin,np.exp(-((P0[:,2]-waist)/.025)**2)*torso)
sho=np.clip((P0[:,2]-(sh.z-.02))/.03,0,1)*(np.abs(P0[:,0])<sh.x+.03); pin=np.maximum(pin,.6*sho)
setco(robe,base); co=drape(robe,pin,grow=S.get('grow',.03))
bad=~np.isfinite(co).all(1)|(np.linalg.norm(co-base,axis=1)>.25); print('drape moved',round(float(np.linalg.norm(co-base,axis=1).mean()),4),'bad',int(bad.sum()),'of',len(co)); co[bad]=base[bad]
co[:,2]=np.maximum(co[:,2],.02)
k=np.exp(-((P0[:,2]-waist)/.02)**2)*torso; co[:,0]*=1-.07*k; co[:,1]+=(.01-co[:,1])*.07*k
co=skin(co,WR,True); setco(robe,co)
def shell(n,cuts,off,smooth=1):
    o=robe.copy(); o.data=robe.data.copy(); o.name=n; bpy.context.collection.objects.link(o); q=bmesh.new(); q.from_mesh(o.data); q.normal_update()
    for v in q.verts: v.co+=v.normal*off
    for no,co_ in cuts: bisect(q,co_,no.normalized())
    for _ in range(smooth): bmesh.ops.smooth_vert(q,verts=q.verts[:],factor=.5,**sx)
    q.to_mesh(o.data); q.free(); return o
cloth=[(robe,0)]
if S.get('belt',True):
    Pr=getco(robe); nz=np.abs(Pr[:,2]-waist)<.03; WA=wmat(robe); nz&=sum(WA[:,BN.index(k)] for k in BN if 'Arm' in k or 'Hand' in k or 'Shoulder' in k)<.12; R_=Pr[nz]; cy=float(R_[:,1].mean()); an=np.arctan2(R_[:,1]-cy,R_[:,0]); rr=np.hypot(R_[:,0],R_[:,1]-cy); q=bmesh.new(); rows=[]; NA=56
    rad_=np.array([rr[np.abs(np.angle(np.exp(1j*(an-t))))<.16].max(initial=.1) for t in np.linspace(-np.pi,np.pi,NA,endpoint=False)]); rad_=(rad_+np.roll(rad_,1)+np.roll(rad_,-1))/3
    for h_,o_ in((-.021,.002),(-.019,.009),(.0,.012),(.019,.009),(.021,.002)): rows.append([q.verts.new((math.cos(t)*(r_+o_),cy+math.sin(t)*(r_+o_),waist+h_)) for t,r_ in zip(np.linspace(-np.pi,np.pi,NA,endpoint=False),rad_)])
    for a_,b_ in zip(rows,rows[1:]):
        for i in range(NA): q.faces.new((a_[i],a_[(i+1)%NA],b_[(i+1)%NA],b_[i]))
    me=bpy.data.meshes.new('Belt'); q.to_mesh(me); q.free(); bo=bpy.data.objects.new('Belt',me); bpy.context.collection.objects.link(bo); uv=me.uv_layers.new(name=robe.data.uv_layers.active.name)
    for l in me.loops: c_=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(math.atan2(c_.y,c_.x)/6.283,c_.z)
    g=bo.vertex_groups.new(name='LowerBack'); g.add(range(len(me.vertices)),.6,'REPLACE'); g=bo.vertex_groups.new(name='Hips'); g.add(range(len(me.vertices)),.4,'REPLACE'); cloth.append((bo,2))
if S.get('mantle'):
    ml=S.get('mantle_len',.26); mc=[(V((0,0,-1)),V((0,0,ml)))]; W0=wmat(robe); aw=sum(W0[:,BN.index(k)] for k in BN if 'Arm' in k or 'Hand' in k); P0_=getco(robe)
    mn=shell('Mantle',[],.02,1); q=bmesh.new(); q.from_mesh(mn.data); q.verts.ensure_lookup_table(); kill=[]
    for i,v in enumerate(q.verts):
        if aw[i]>.55:
            a_,w_=arm['Left' if v.co.x>0 else 'Right']
            if (v.co-a_).dot(w_-a_)/(w_-a_).length_squared>S.get('mantle_sleeve',.7): kill.append(v)
    bmesh.ops.delete(q,geom=kill,context='VERTS'); bisect(q,mc[0][1],mc[0][0]); q.normal_update()
    for v in q.verts:
        for sd in('Left','Right'):
            a_,w_=arm[sd]; t=(v.co-a_).dot(w_-a_)/(w_-a_).length_squared
            if t>0 and v.co.x*a_.x>0 and abs(v.co.x)>sh.x+.02 and (v.co-a_-(w_-a_)*t).length<.12: v.co+=v.normal*.035*min(1,t)
    def openw(z): u=max(0,min(1,(z-ml)/(sh.z-ml))); return S.get('mantle_open',.055)+.085*(1-u)
    bmesh.ops.delete(q,geom=[v for v in q.verts if v.co.y<nk.y-.02 and abs(v.co.x)<openw(v.co.z)],context='VERTS'); hemline(q,14)
    q.to_mesh(mn.data); q.free(); WM=robew(mn); M0=getco(mn); mb=skin(M0,WM)
    rc=robe.copy(); rc.data=robe.data.copy(); bpy.context.collection.objects.link(rc)
    for md in list(rc.modifiers): rc.modifiers.remove(md)
    setco(rc,skin(getco(robe),WR)); rc.modifiers.new('c','COLLISION'); rc.collision.thickness_outer=.01; rc.collision.cloth_friction=20
    mp=np.clip((M0[:,2]-(sh.z-.035))/.04,0,1)*(np.abs(M0[:,0])<sh.x+.05); setco(mn,mb); mo_=drape(mn,mp,30,.10,.8,.4)
    bad=~np.isfinite(mo_).all(1)|(np.linalg.norm(mo_-mb,axis=1)>.35); print('cloak bad',int(bad.sum()),len(mo_)); mo_[bad]=mb[bad]; mo_[:,2]=np.maximum(mo_[:,2],.03); setco(mn,skin(mo_,WM,True)); bpy.data.objects.remove(rc); cloth.append((mn,1))
if S.get('armor'):
    ar=shell('Armor',[(V((0,0,-1)),V((0,0,waist-.1))),(V((1,0,0)),V((sh.x+.03,0,0))),(V((-1,0,0)),V((-sh.x-.03,0,0)))],.02,3); cloth.append((ar,3))
if S.get('veil'):
    hw,ln=S.get('veil_w',.46),S.get('veil_l',.86); NU,NVv=46,44; top=max(v.co.z for v in b.data.vertices if ing(v,'body')); hh=[v.co for v in b.data.vertices if ing(v,'body') and v.co.z>hd.z+.06]; fy=min(c.y for c in hh); by=max(c.y for c in hh); hr=max(abs(c.x) for c in hh)+.012
    q=bmesh.new(); G=[]
    for j_ in range(NVv+1):
        v_=j_/NVv*ln; row=[]
        y_=fy+S.get('veil_y',.012)+v_; zt_=top+.012-(S.get('veil_front',.034)*(1-min(1,v_/.07))**2); 
        if v_>(by-fy)*.8: e_=v_-(by-fy)*.8; y_=fy+.012+(by-fy)*.8+e_*.45; zt_-=e_*.75
        for i_ in range(NU+1):
            s_=(i_/NU*2-1)*hw; a_=min(abs(s_)/hr,math.pi/2); x_=hr*math.sin(a_); z_=zt_-hr*(1-math.cos(a_))*1.1; r_=max(0,abs(s_)-hr*math.pi/2); z_-=r_*.93; x_+=r_*.36
            row.append(q.verts.new((math.copysign(x_,s_) if s_ else 0,y_+.03*(1-math.cos(a_))*(1 if v_<.05 else 0)-.05*min(1,r_/.12)*(1-min(1,v_/.25)),z_)))
        G.append(row)
    for j_ in range(NVv):
        for i_ in range(NU): q.faces.new((G[j_][i_],G[j_][i_+1],G[j_+1][i_+1],G[j_+1][i_]))
    me=bpy.data.meshes.new('Veil'); q.to_mesh(me); q.free(); ve=bpy.data.objects.new('Veil',me); bpy.context.collection.objects.link(ve); uv=me.uv_layers.new(name=robe.data.uv_layers.active.name)
    for l in me.loops: k_=l.vertex_index; uv.data[l.index].uv=((k_%(NU+1))/NU*hw*2*1.1,(k_//(NU+1))/NVv*ln*1.1)
    rc=robe.copy(); rc.data=robe.data.copy(); bpy.context.collection.objects.link(rc)
    for md in list(rc.modifiers): rc.modifiers.remove(md)
    setco(rc,skin(getco(robe),WR)); rc.modifiers.new('c','COLLISION'); rc.collision.thickness_outer=.012; rc.collision.cloth_friction=30; coll.collision.cloth_friction=40; coll.collision.thickness_outer=.008
    P=getco(ve); base=P.copy(); Iu=np.arange(len(P))%(NU+1); Iv=np.arange(len(P))//(NU+1); su=np.abs((Iu/NU*2-1)*hw); vv=Iv/NVv*ln
    pin=np.clip((.13-su)/.05,0,1)*np.clip((.15-vv)/.05,0,1); co2=drape(ve,pin,44,-.0,1.2,.3)
    bad=~np.isfinite(co2).all(1); co2[bad]=base[bad]; co2[:,2]=np.maximum(co2[:,2],.4); setco(ve,co2); bpy.data.objects.remove(rc); cloth.append((ve,1)); print('veil',len(P),'bad',int(bad.sum()),'low',round(float(co2[:,2].min()),2))
bpy.data.objects.remove(coll)
if S.get('helmet'):
    top=max(v.co.z for v in body_src.data.vertices) if 'body_src' in globals() else hd.z+.21
    q=bmesh.new(); cy=hd.y+.008; prof=[(.0,1.0),(.45,.93),(.78,.72),(.96,.42),(1.0,.12),(1.0,-.06),(1.16,-.12),(1.17,-.15),(1.0,-.13)]; NA=28; rows=[]
    for r_,z_ in prof: rows.append([q.verts.new((math.sin(t)*r_*.089,cy-math.cos(t)*r_*(.112 if math.cos(t)>0 else .108)-(0 if r_<1.1 or math.cos(t)>-.2 else -.045*-math.cos(t)*0+.0),hd.z+.105+z_*.115-(.05*max(0,-math.cos(t)) if r_>1.1 else 0))) for t in np.linspace(0,2*np.pi,NA,endpoint=False)])
    for a_,b_ in zip(rows,rows[1:]):
        for i_ in range(NA): q.faces.new((a_[i_],a_[(i_+1)%NA],b_[(i_+1)%NA],b_[i_]))
    for sd in(-1,1):
        pts=[(.088,-.035,.10),(.092,.02,.10),(.088,.012,.035),(.078,-.03,.0),(.066,-.062,.012),(.078,-.055,.06)]; q.faces.new([q.verts.new((sd*x_,cy+y_,hd.z+z_)) for x_,y_,z_ in pts][::sd])
    bmesh.ops.remove_doubles(q,verts=q.verts[:],dist=.0005); bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); me=bpy.data.meshes.new('Helmet'); q.to_mesh(me); q.free(); ho=bpy.data.objects.new('Helmet',me); bpy.context.collection.objects.link(ho); me.uv_layers.new(name=robe.data.uv_layers.active.name)
    g=ho.vertex_groups.new(name='Head'); g.add(range(len(me.vertices)),1,'REPLACE'); cloth.append((ho,3))
# ---------- skin weights
for o,pt in cloth:
    if o.name=='Veil':
        P=getco(o); W=np.zeros((len(P),len(BN)),np.float32); f=np.clip((hd.z-P[:,2])/.16,0,1); f=f*f*(3-2*f); W[:,BN.index('Head')]=1-f; W[:,BN.index('Spine1')]=f; setw(o,W)
    elif o.name!='Helmet': setw(o,smoothw(wmat(o),edges(o),np.ones(len(o.data.vertices),bool),2))
for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0)
for o,_ in hairparts:
    if o.name=='Scalp':
        N=BN; W=wmat(o); P=getco(o); f=np.clip((nk.z+.03-P[:,2])/.18,0,1); back=P[:,1]>nk.y-.02
        W[:]=0; f2=np.clip(f*2,0,1); f3=np.clip(f*2-1,0,1); W[:,N.index('Head')]=1-f2; W[:,N.index('Neck')]=f2-f3; W[:,N.index('Spine1')]=f3; setw(o,W)
        d=np.clip(nk.z+.02-P[:,2],0,None); P[:,1]+=np.where(P[:,1]>nk.y,np.minimum(.045,d*.6),0)
        cut=S.get('hair_len')
        if cut:
            z0=nk.z-cut; P[:,2]=np.where(P[:,2]<nk.z+.05,nk.z+.05-(nk.z+.05-P[:,2])*((nk.z+.05-z0)/max(.01,nk.z+.05-P[:,2].min())),P[:,2])
        nn=np.empty(len(P)*3,np.float32); o.data.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3); th=np.arctan2(P[:,0],P[:,1]-hd.y); lowk=np.clip((hd.z+.0-P[:,2])/.1,0,1); capk=np.clip((P[:,2]-hd.z)/.06,0,1); P-=nn*(S.get('hair_tight',.002)*capk)[:,None]
        wv=S.get('wave',.005); P+=nn*(wv*np.sin(P[:,2]*70+4*np.sin(th*7))*lowk+.004*np.sin(th*23+P[:,2]*20)*lowk)[:,None]
        setco(o,P)
    if o.name=='Beard' and S.get('beard_len',1)!=1:
        P=getco(o); z0=J('Head').z+.03; L=S['beard_len']; low=P[:,2]<z0; P[low,2]=z0-(z0-P[low,2])*(L if L>1 else (.45+.55*L)); setco(o,P)
# ---------- cloth vertex data: r = fold shading, g = part, b = hem dirt
def cavity(o):
    P=getco(o); E=edges(o); n=len(P); deg=np.bincount(E.ravel(),minlength=n)[:,None]+1e-6; A=P.copy()
    for _ in range(6): s=np.zeros_like(A); np.add.at(s,E[:,0],A[E[:,1]]); np.add.at(s,E[:,1],A[E[:,0]]); A=.5*A+.5*s/deg
    nn=np.empty(n*3,np.float32); o.data.vertices.foreach_get('normal',nn); return ((P-A)*nn.reshape(-1,3)).sum(1)
for o,pt in cloth:
    cv=cavity(o); shade=np.clip(.78+cv/.0055*.22,.35,1) if pt!=3 else np.full(len(cv),.9); P=getco(o); dirt=np.clip((.42-P[:,2])/.4,0,1)**1.5
    ca=o.data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='POINT'); a=np.ones((len(P),4),np.float32); a[:,0]=shade; a[:,1]=pt/4; a[:,2]=dirt; ca.data.foreach_set('color',a.ravel())
# ---------- body: only visible parts, with a pore-level normal map
hl=hem if hem>.2 else .3
def vis(v):
    d=DOM[v.index]; z=v.co.z
    if not BODY[v.index]: return False
    if d in('Head','Neck','Neck1') or 'Hand' in d or 'Finger' in d or 'Thumb' in d: return True
    if 'Foot' in d or 'Toe' in d: return True
    if 'ForeArm' in d:
        a,w=arm['Left' if 'Left' in d else 'Right']; return (v.co-a).dot(w-a)/(w-a).length_squared>sleeve-.2
    if 'Leg' in d: return z<hl+.06
    return z>nk.z-.13
kb=[vis(v) for v in b.data.vertices]; body=sub(kb,'Body'); ki=np.array([i for i in range(nb) if kb[i]]); delta['Body']={e:d[ki] for e,d in D.items()}
bpy.data.objects.remove(b)
sz=S.get('skin_size',1024); sk=loadimg(SYS+f"skins/{S['skin']}",2048); L=sk[:,:,:3]@np.array([.3,.6,.1],np.float32)
hp=L-blur(L,10); gx=np.roll(hp,1,1)-np.roll(hp,-1,1); gy=np.roll(hp,1,0)-np.roll(hp,-1,0); st=S.get('pores',3.5)
nz=np.ones_like(L); nn=np.sqrt((gx*st)**2+(gy*st)**2+1); nrm=np.dstack([gx*st/nn*.5+.5,gy*st/nn*.5+.5,nz/nn*.5+.5,np.ones_like(L)])
sk[:,:,:3]*=np.array(S.get('tint',(.88,.76,.66)),np.float32)
def half(a): return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
for bo_ in ([x for x,_ in hairparts if x.name in('Beard','Moustache')],[x for x,_ in hairparts if x.name=='Scalp']):
  if bo_:
      T_=KDTree(sum(len(x.data.vertices) for x in bo_)); k_=0
      for x in bo_:
          for v in x.data.vertices: T_.insert(v.co,k_); k_+=1
      T_.balance(); bw=np.array([max(0,min(1,((.017 if bo_[0].name!='Scalp' else (.03 if S.get('veil') else .012))-T_.find(v.co)[2])/.012)) for v in body.data.vertices]); mask=np.zeros(sk.shape[:2],np.float32); S2=sk.shape[0]; uvl=body.data.uv_layers.active.data
      for p in body.data.polygons:
          w_=[bw[i] for i in p.vertices]
          if max(w_)<=0: continue
          uvp=np.array([uvl[l].uv[:] for l in p.loop_indices])*S2
          for t in range(1,len(w_)-1):
              A_,B_,C_=uvp[0],uvp[t],uvp[t+1]; mn_=np.floor(np.minimum(np.minimum(A_,B_),C_)).astype(int); mx=np.ceil(np.maximum(np.maximum(A_,B_),C_)).astype(int)+1; X_,Y_=np.meshgrid(np.arange(mn_[0],mx[0]),np.arange(mn_[1],mx[1])); dt=(B_[1]-C_[1])*(A_[0]-C_[0])+(C_[0]-B_[0])*(A_[1]-C_[1])
              if abs(dt)<1e-9: continue
              l1=((B_[1]-C_[1])*(X_-C_[0])+(C_[0]-B_[0])*(Y_-C_[1]))/dt; l2=((C_[1]-A_[1])*(X_-C_[0])+(A_[0]-C_[0])*(Y_-C_[1]))/dt; l3=1-l1-l2; ok=(l1>-.02)&(l2>-.02)&(l3>-.02); mask[Y_[ok].clip(0,S2-1),X_[ok].clip(0,S2-1)]=np.maximum(mask[Y_[ok].clip(0,S2-1),X_[ok].clip(0,S2-1)],(l1*w_[0]+l2*w_[t]+l3*w_[t+1])[ok])
      red=np.clip((sk[:,:,0]-sk[:,:,1]*1.45)*6,0,1); mask=blur(mask,6)*(1-red*.7); sp=np.random.default_rng(3).random(mask.shape).astype(np.float32); sp=blur(sp,1); sp=np.clip((sp-.38)*5,0,1); k_=(mask**1.2*(.45+.5*sp) if bo_[0].name!='Scalp' else mask**.7*(.86+.14*sp))[:,:,None]*(S.get('stubble',.92) if bo_[0].name!='Scalp' else 1); hcol=np.array(S.get('hair_rgb',(.05,.032,.02)),np.float32)**(1/2.2)*1.05; sk[:,:,:3]=sk[:,:,:3]*(1-k_)+hcol*k_
if S.get('veil'):
    x_=[x for x,_ in hairparts if x.name=='Scalp'][0]; hairparts=[h for h in hairparts if h[0]!=x_]; bpy.data.objects.remove(x_)
if sz==1024: sk=half(sk)
nrm=half(nrm)
def setmat(o,m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0; p.use_smooth=True
setmat(body,mat('Skin',mkimg('skin',sk),mkimg('skin_n',nrm,'Non-Color'),rough=.52))
setmat(eyes,mat('Eyes',mkimg('eye',loadimg(eyes['tex'],256)),rough=.08))
# ---------- hair atlas
rng=np.random.default_rng(7)
def strands(h,w,fx,wav,fy=3):
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None,:]; g=rng.random((64,64)).astype(np.float32)
    def nz(u,v): 
        i=np.floor(u).astype(int); j=np.floor(v).astype(int); a=u-i; b=v-j; a=a*a*(3-2*a); b=b*b*(3-2*b); G=lambda p,q:g[q%64,p%64]; return (G(i,j)*(1-a)+G(i+1,j)*a)*(1-b)+(G(i,j+1)*(1-a)+G(i+1,j+1)*a)*b
    X=x+wav*np.sin(y*22+6*nz(x*9,y*2))*.5+wav*nz(x*30,y*6); Y=np.broadcast_to(y,(h,w))
    t=np.zeros((h,w),np.float32); amp=0
    for k,f in enumerate((fx,fx*2.3,fx*5)): t+=nz(X*f+17*k,Y*fy*(k+1))/(k+1); amp+=1/(k+1)
    return t/amp
AT=np.zeros((1024,2048,4),np.float32); cells={0:(0,0,1024),1:(1024,512,512),2:(1536,512,512),3:(1024,0,512),4:(1536,0,512)}; hc=np.array(S.get('hair_tint',(.6,.5,.42)),np.float32)
for o,cid in hairparts:
    x,y,s=cells[cid]; t=loadimg(o['tex'],s); t[:,:,3]=np.clip(t[:,:,3]*(2.2 if cid else 1),0,1); lum=t[:,:,:3].mean(2,keepdims=True); av=lum[t[:,:,3]>.4].mean() if (t[:,:,3]>.4).any() else .3
    rel=np.clip(lum/max(av,.02),.35,2.2); t[:,:,:3]=rel*np.array(S.get('hair_rgb',(.05,.032,.02)),np.float32)*(.45 if cid in(3,4) else 1); t[:,:,:3]=np.clip(t[:,:,:3],0,1)**(1/2.2)
    if cid==0:
        n1=.45*strands(s,s,60,.012)+.55*strands(s,s,260,.008,4); n2=strands(s,s,170,.01,5); hc_=np.array(S.get('hair_rgb',(.05,.032,.02)),np.float32); k=np.clip((n1-.3)*2.2,0,1)[:,:,None]
        t[:,:,:3]=np.clip(hc_*(.25+1.9*k**1.6)*(.8+.4*n2[:,:,None]),0,1)**(1/2.2); va=np.linspace(0,1,s)[:,None]
        t[:,:,3]=np.clip(t[:,:,3]*1.2-np.clip(.5-n2,0,.5)*1.6*(1-np.clip((va-.12)/.25,0,1)),0,1)
        # outer shell: loose locks only (right half of a second lookup, packed as alpha-only variation)
        o['shell']=1
    AT[y:y+s,x:x+s]=t; uv=o.data.uv_layers.active.data; a=np.empty(len(uv)*2,np.float32); uv.foreach_get('uv',a); a=a.reshape(-1,2); a=np.where((a<0)|(a>1),a%1,a)*.996+.002
    a[:,0]=(x+a[:,0]*s)/2048; a[:,1]=(y+a[:,1]*s)/1024; uv.foreach_set('uv',a.ravel())
hm=mat('Hair',mkimg('hair',AT),alpha=True,rough=.75)
for o,_ in hairparts: setmat(o,hm)
cm=mat('Cloth',rough=.95,vcol=True)
for o,_ in cloth: setmat(o,cm)
# ---------- decimate, then transfer morphs to the reduced meshes
def dec(o,r):
    dl=delta.get(o.name); P=getco(o)
    if r<1:
        md=o.modifiers.new('d','DECIMATE'); md.ratio=r; md.use_collapse_triangulate=True
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        while o.modifiers[0].name!='d': bpy.ops.object.modifier_move_up(modifier='d')
        bpy.ops.object.modifier_apply(modifier='d')
    if dl:
        T=KDTree(len(P)); [T.insert(p,i) for i,p in enumerate(P)]; T.balance(); Q=getco(o); R={e:np.zeros_like(Q) for e in dl}
        for i,p in enumerate(Q):
            hits=T.find_n(p,3); w=np.array([1/(h[2]+1e-5) for h in hits]); w/=w.sum()
            for e in dl: R[e][i]=sum(wi*dl[e][h[1]] for wi,h in zip(w,hits))
        return R
r=S.get('lod',.6); keys={}
for o in [body]+[x for x,_ in hairparts]+[x for x,_ in cloth]:
    k=o.name; ratio={'Body':min(1,r*1.15),'Robe':r*.62,'Mantle':r*.62,'Veil':r*.8,'Beard':min(1,r*1.05),'Moustache':min(1,r*1.05),'Scalp':min(1,r*1.2)}.get(k,1); keys[k]=dec(o,ratio)
def join(objs,n):
    parts=[(len(o.data.vertices),keys.get(o.name)) for o in objs]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=n; o.data.name=n; return o,parts
def addkeys(o,parts):
    n=len(o.data.vertices); P=getco(o); o.shape_key_add(name='Basis')
    for e in EXP:
        d=np.zeros((n,3),np.float32); i=0
        for c,R in parts:
            if R: d[i:i+c]=R[e]
            i+=c
        k=o.shape_key_add(name=e,from_mix=False); k.data.foreach_set('co',(P+d).ravel())
hair,hp_=join([x for x,_ in hairparts],'Hair'); addkeys(hair,hp_); addkeys(body,[(len(body.data.vertices),keys['Body'])])
clo,_=join([x for x,_ in cloth],'Cloth')
if S.get('scale_z'): pass
final=[body,eyes,hair,clo]
for o in final:
    for md in list(o.modifiers): o.modifiers.remove(md)
    o.parent=rig; md=o.modifiers.new('a','ARMATURE'); md.object=rig
for o in list(bpy.data.objects):
    if o not in final+[rig]: bpy.data.objects.remove(o)
tris={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in final}; print(name,'TRIS',tris,sum(tris.values()),'height',round(max(getco(body)[:,2]),3),'hip',round(J('Hips').z,4))
out=f'{A}/out/{name}.glb'
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=False,export_image_format='WEBP',export_image_quality=82,export_yup=True,export_morph_normal=False,export_try_sparse_sk=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print('GLB',name,os.path.getsize(out))
