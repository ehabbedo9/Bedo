import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh,math
from mathutils import Matrix,Vector,Quaternion
H=svc('.services.humanservice','HumanService')
SYS=A+'/packs/hm08-mh_system_CC0/assets/'; VK=A+'/packs/hm08-RP_Viking_set_CC0/assets/'
b=H.create_human(macro_detail_dict={'gender':1.0,'age':0.58,'muscle':0.55,'weight':0.45,'proportions':0.6,'height':0.55,'cupsize':0.5,'firmness':0.5,'race':{'asian':0.12,'caucasian':0.68,'african':0.2}})
rig=H.add_builtin_rig(b,'cmu_mb'); rig.name='Rig'
def img(p,size,cs='sRGB'):
    i=bpy.data.images.load(p); 
    if i.size[0]>size: i.scale(size,int(size*i.size[1]/i.size[0]))
    i.colorspace_settings.name=cs; return i
def mat(name,diff=None,size=1024,color=(1,1,1,1),rough=.6,alpha=False,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; p=n.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value=rough; p.inputs['Base Color'].default_value=color
    if diff:
        t=n.nodes.new('ShaderNodeTexImage'); i=img(diff,size)
        if tint:
            import numpy as np
            a=np.empty(len(i.pixels),dtype=np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,4); a[:,:3]*=np.array(tint,dtype=np.float32); i.pixels.foreach_set(a.ravel().clip(0,1)); i.update()
        i.pack(); t.image=i; n.links.new(t.outputs['Color'],p.inputs['Base Color'])
        if alpha:
            mth=n.nodes.new('ShaderNodeMath'); mth.operation='ROUND' ; n.links.new(t.outputs['Alpha'],mth.inputs[0]); n.links.new(mth.outputs[0],p.inputs['Alpha'])
    return m
import glob
def asset(f,typ,name,size=1024,tint=None,rough=.7,alpha=True,sub=0,diff=None):
    o=H.add_mhclo_asset(f,b,asset_type=typ,subdiv_levels=sub,material_type='MAKESKIN'); o.name=name
    if not diff:
        mh=f.replace('.mhclo','.mhmat')
        for l in open(mh,errors='ignore'):
            if l.startswith('diffuseTexture'): diff=os.path.join(os.path.dirname(mh),l.split(None,1)[1].strip())
    o.data.materials.clear(); o.data.materials.append(mat(name,diff,size,rough=rough,alpha=alpha,tint=tint)); print(name,len(o.data.vertices),diff); return o
parts=[]
parts.append(asset(SYS+'eyes/high-poly/high-poly.mhclo','Eyes','Eyes',512,rough=.1,alpha=True,diff=glob.glob(SYS+'eyes/materials/brown_eye*')[0]))
parts.append(asset(SYS+'eyebrows/eyebrow010/eyebrow010.mhclo','Eyebrows','Brows',512,tint=(.5,.4,.35)))
parts.append(asset(SYS+'eyelashes/eyelashes02/eyelashes02.mhclo','Eyelashes','Lashes',256))
parts.append(asset(SYS+'hair/long01/long01.mhclo','Hair','Hair',1024,tint=(.75,.66,.6),rough=.8))
parts.append(asset(VK+'clothes/beard_viking/beardviking.mhclo','Clothes','Beard',512,tint=(1.0,.72,.55)))
parts.append(asset(VK+'clothes/moustache_viking/moustacheviking.mhclo','Clothes','Moustache',512,tint=(1.0,.72,.55)))
ho=parts[3]; hn=rig.data.bones['Neck'].head_local.z
for v in (ho.data.shape_keys.key_blocks[0].data if ho.data.shape_keys else ho.data.vertices):
    d=max(0,hn-v.co.z+.02)
    if v.co.y>0: v.co.y+=min(.045,d*.6)
skin=mat('Skin',SYS+'skins/young_caucasian_male/young_lightskinned_male_diffuse.png',2048,rough=.55,tint=(.86,.74,.64))
# ---- robe from helper geometry
bpy.ops.object.select_all(action='DESELECT')
def bake(o):
    dg=bpy.context.evaluated_depsgraph_get()
    for m in list(o.modifiers):
        if m.type!='ARMATURE': m.show_viewport=(m.type!='MASK' or o is not b); 
if b.data.shape_keys: 
    bpy.context.view_layer.objects.active=b; b.select_set(True); bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
for m in list(b.modifiers):
    if m.type=='MASK': b.modifiers.remove(m)
bones={x.name for x in rig.data.bones}
def dom(o,v):
    g=[(g.weight,o.vertex_groups[g.group].name) for g in v.groups if o.vertex_groups[g.group].name in bones]
    return max(g)[1] if g else ''
def ingrp(o,v,n): 
    i=o.vertex_groups[n].index; return any(g.group==i for g in v.groups)
robe=b.copy(); robe.data=b.data.copy(); robe.name='Robe'; bpy.context.collection.objects.link(robe)
TOR={'Hips','LowerBack','Spine','Spine1','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftForeArm','RightForeArm','Neck','LHipJoint','RHipJoint'}
wr=rig.data.bones['LeftHand'].head_local; kn=rig.data.bones['Neck'].head_local
keep=set()
hipz=rig.data.bones['LowerBack'].head_local.z
for v in robe.data.vertices:
    t=ingrp(robe,v,'helper-tights'); s=ingrp(robe,v,'helper-skirt')
    if s or (t and dom(robe,v) in TOR and v.co.z>(hipz-.04 if abs(v.co.x)<.25 else 0)): keep.add(v.index)
sk={v.index for v in robe.data.vertices if ingrp(robe,v,'helper-skirt')}
bm=bmesh.new(); bm.from_mesh(robe.data); bm.verts.ensure_lookup_table()
bm.normal_update()
arm={s:(rig.data.bones[s+'Arm'].head_local.copy(),rig.data.bones[s+'ForeArm'].head_local.copy(),rig.data.bones[s+'Hand'].head_local.copy()) for s in('Left','Right')}
for v in bm.verts:
    if v.index not in keep: continue
    c=v.co; d=dom(b,b.data.vertices[v.index])
    if v.index in sk:
        f=max(0,(hipz-c.z)/hipz); c.x*=1.03+.12*f; c.y=(c.y)*(1.03+.22*f)
    elif 'Arm' in d or 'ForeArm' in d:
        s='Left' if 'Left' in d else 'Right'; a,e,w=arm[s]
        t=(c-a).dot(w-a)/(w-a).length_squared; t=max(0,min(1,t))
        c+=v.normal*(.018+.05*t); c.z-=.035*t
    else: c+=v.normal*.014
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS')
bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)<3],context='FACES')
from mathutils import noise
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.6)
for _ in range(2): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
nk=rig.data.bones['Neck'].head_local
pl=Vector((0,-.45,1)).normalized()
cut=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,nk.y,nk.z-.002)),plane_no=pl,clear_outer=True)
bm.normal_update(); bm.verts.index_update()
waist=hipz+.07
def fold(v):
    c=v.co; n=v.normal
    if abs(c.x)>.27 and c.z>waist-.12:
        t=min(1,(abs(c.x)-.25)/.2); a=noise.noise(Vector((c.x*18,c.y*9,c.z*18)))
        return n*.016*t*a
    th=math.atan2(c.y,c.x); f=max(0,min(1,(waist-c.z)/waist))
    if c.z<waist:
        w=math.sin(th*13+3*noise.noise(Vector((th*1.3,c.z*1.2,0))))*.6+math.sin(th*7+1.7+2*noise.noise(Vector((c.z*2,th,3))))*.5
        r=Vector((c.x,c.y,0)).normalized(); return r*(.006+.026*f**.7)*w
    u=(c.z-waist)/(nk.z-waist)
    w=math.sin(th*15+4*noise.noise(Vector((th*2,c.z*4,7)))); return n*.006*w*(1-u)+n*.007*noise.noise(Vector((c.x*9,c.y*9,c.z*14)))
D=[(v,fold(v)) for v in bm.verts]
for v,dv in D: v.co+=dv
# blouse over belt
for v in bm.verts:
    if abs(v.co.x)<.27:
        k=math.exp(-((v.co.z-waist)/.022)**2); c=Vector((0,.01,v.co.z)); v.co+=(c-v.co)*.07*k
        k=math.exp(-((v.co.z-waist-.06)/.035)**2); v.co+=v.normal*.012*k
bm.to_mesh(robe.data); bm.free()
def shell(name,test,off,m):
    o=robe.copy(); o.data=robe.data.copy(); o.name=name; bpy.context.collection.objects.link(o)
    q=bmesh.new(); q.from_mesh(o.data); q.normal_update()
    for v in q.verts: v.co+=v.normal*off
    for no,co in test: bmesh.ops.bisect_plane(q,geom=q.verts[:]+q.edges[:]+q.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    bmesh.ops.smooth_vert(q,verts=q.verts[:],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    q.to_mesh(o.data); q.free(); o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0
    print(name,len(o.data.vertices)); return o
belt=shell('Belt',[(Vector((0,0,1)),Vector((0,0,waist+.022))),(Vector((0,0,-1)),Vector((0,0,waist-.022))),(Vector((1,0,0)),Vector((.26,0,0))),(Vector((-1,0,0)),Vector((-.26,0,0)))],.011,mat('Belt',color=(.12,.06,.03,1),rough=.8))
mantle=shell('Mantle',[(Vector((-1,0,-.42)).normalized(),Vector((.0,0,waist+.12))),(Vector((0,0,-1)),Vector((0,0,.42)))],.022,mat('Mantle',color=(.3,.09,.06,1),rough=.95))
parts+= [belt,mantle]
print('robe',len(robe.data.vertices),robe.dimensions)
robe.data.materials.clear(); robe.data.materials.append(mat('Robe',color=(.62,.53,.40,1),rough=.95))
for p in robe.data.polygons: p.material_index=0
# ---- body: drop helpers and covered faces
COV={'Hips','LowerBack','Spine','LHipJoint','RHipJoint','LeftUpLeg','RightUpLeg','LeftArm','RightArm'}
bm=bmesh.new(); bm.from_mesh(b.data)
rm=[v for v in bm.verts if not ingrp(b,b.data.vertices[v.index],'body') or (dom(b,b.data.vertices[v.index]) in COV and v.co.z<hn-.13)]
bmesh.ops.delete(bm,geom=rm,context='VERTS'); bm.to_mesh(b.data); bm.free()
b.name='Body'; b.data.materials.clear(); b.data.materials.append(skin)
for p in b.data.polygons: p.material_index=0
for o in parts+[robe,b]:
    for m in list(o.modifiers):
        if m.type!='ARMATURE': o.modifiers.remove(m)
    for p in o.data.polygons: p.use_smooth=True
    if not any(m.type=='ARMATURE' for m in o.modifiers):
        m=o.modifiers.new('a','ARMATURE'); m.object=rig
    print(o.name,len(o.data.vertices),[m.type for m in o.modifiers],o.parent)
# ---- retarget
sc=bpy.context.scene; sc.render.fps=30
def retarget(f,name,a0,a1,inplace=False,step=4,loop=False):
    bpy.ops.import_anim.bvh(filepath=f'{A}/build/{f}.bvh',global_scale=.056,rotate_mode='QUATERNION')
    s=bpy.context.object; sR={x.name:x.matrix_local.to_quaternion() for x in s.data.bones}
    def dr(o,n):
        x=o.data.bones[n]; return (x.tail_local-x.head_local).normalized()
    # rest foot-to-hip height ratio
    ls=lambda o:(o.data.bones['LeftUpLeg'].length+o.data.bones['LeftLeg'].length); k=ls(rig)/ls(s)
    order=[x.name for x in rig.data.bones if x.name in sR]
    al={}
    for n in order:
        al[n]=dr(rig,n).rotation_difference(dr(s,n)) if any(t in n for t in('Arm','UpLeg','Leg')) else Quaternion()
    for h in ('Left','Right'): al[h+'Hand']=al[h+'ForeArm']; al[h+'FingerBase']=al[h+'ForeArm']; al[h[0]+'Thumb']=al[h+'ForeArm']
    act=bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action=act
    p0=None; fr=1
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    prev={}
    for sf in range(a0,a1+1,step):
        sc.frame_set(sf); W={}
        for x in rig.data.bones:
            n=x.name; R=x.matrix_local.to_quaternion()
            pr=(W[x.parent.name]@ (x.parent.matrix_local.to_quaternion().inverted()@R)) if x.parent else R
            if n in al and not n.endswith('FingerBase') and 'Thumb' not in n:
                w=(s.pose.bones[n].matrix.to_quaternion()@sR[n].inverted())@al[n]@R
            else: w=pr
            W[n]=w; q=pr.inverted()@w
            if n in prev and prev[n].dot(q)<0: q.negate()
            prev[n]=q; pb=rig.pose.bones[n]; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=fr)
        p=s.pose.bones['Hips'].matrix.translation*k
        if p0 is None: p0=p.copy()
        hb=rig.data.bones['Hips']; loc=Vector((p.x-p0.x,p.y-p0.y,p.z)); 
        if inplace: loc.x=loc.y=0
        off=Vector((loc.x,loc.y,loc.z-hb.head_local.z))
        pb=rig.pose.bones['Hips']; pb.location=hb.matrix_local.to_quaternion().inverted()@off; pb.keyframe_insert('location',frame=fr); fr+=1
    import numpy as np
    n=fr-1; lows=[]; L=[]; Q=[]
    for f2 in range(1,fr):
        sc.frame_set(f2); e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); a=np.empty(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get('co',a); lows.append(float(a[2::3].min())); e.to_mesh_clear()
        L.append(rig.pose.bones['Hips'].location.copy()); Q.append({x.name:x.rotation_quaternion.copy() for x in rig.pose.bones})
    k=np.pad(np.array(lows),2,mode='edge'); sm=np.convolve(k,np.ones(5)/5,'valid')
    inv=hb.matrix_local.to_quaternion().inverted(); L=[l+inv@Vector((0,0,-float(z))) for l,z in zip(L,sm)]
    print(name,'lift',min(lows),max(lows))
    r0,r1=0,n-1
    if loop:
        best=(1e9,0,0)
        for a0_ in range(5,n-28):
            for ln in range(26,48):
                if a0_+ln<n-3:
                    c=sum(sum(1-abs(Q[a0_+o][q].dot(Q[a0_+ln+o][q])) for q in Q[0]) for o in(-2,0,2))
                    if c<best[0]: best=(c,a0_,a0_+ln)
        r0,r1=best[1],best[2]; w=lambda f:hb.matrix_local.to_quaternion()@L[f]
        d=w(r1)-w(r0); d.z=0; print('LOOP',best,'speed',d.length/((r1-r0)/30),'dir',d.normalized())
        ln=r1-r0; bl=8; L0=w(r0)
        NL=[];NQ=[]
        for f in range(ln+1):
            t=f/ln; g=r0+f; l=w(g)-d*t; l.x-=L0.x; l.y-=L0.y; qd=dict(Q[g])
            if f>ln-bl and g-ln>=0:
                u=(f-(ln-bl))/bl; l2=w(g-ln)-d*(t-1); l2.x-=L0.x; l2.y-=L0.y; l=l.lerp(l2,u)
                for q in qd:
                    o=Q[g-ln][q].copy(); 
                    if o.dot(qd[q])<0:o.negate()
                    qd[q]=qd[q].slerp(o,u)
            NL.append(inv@l);NQ.append(qd)
        L,Q=NL,NQ
    bpy.data.actions.remove(act); act=bpy.data.actions.new(name); rig.animation_data.action=act
    for f,(l,qd) in enumerate(zip(L,Q),1):
        rig.pose.bones['Hips'].location=l; rig.pose.bones['Hips'].keyframe_insert('location',frame=f)
        for x,q in qd.items(): rig.pose.bones[x].rotation_quaternion=q; rig.pose.bones[x].keyframe_insert('rotation_quaternion',frame=f)
    print(name,'frames',len(L))
    bpy.data.objects.remove(s); act.use_fake_user=True; return act
acts=[retarget('07_04','Walk',2,450,loop=True),retarget('23_03','Kneel',2,int(open(A+'/build/23_03.bvh').read().split('Frames:')[1].split()[0]))]
for a in acts:
    t=rig.animation_data.nla_tracks.new(); t.name=a.name; t.strips.new(a.name,1,a)
rig.animation_data.action=None
for o in list(bpy.data.objects):
    if o not in parts+[robe,b,rig]: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=A+'/out/man.blend')
bpy.ops.export_scene.gltf(filepath=A+'/out/man.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='WEBP',export_yup=True,export_apply=False)
print('TRIS',sum(len(p.vertices)-2 for o in parts+[robe,b] for p in o.data.polygons))
print('GLB',os.path.getsize(A+'/out/man.glb'))
