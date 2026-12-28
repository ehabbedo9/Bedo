import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from mathutils import Matrix,Vector,Quaternion
H=svc('.services.humanservice','HumanService')
b=H.create_human(macro_detail_dict=dict(gender=1.,age=.55,muscle=.5,weight=.42,proportions=.6,height=.55,cupsize=.4,firmness=.6,race=dict(asian=.1,caucasian=.7,african=.2)))
rig=H.add_builtin_rig(b,'cmu_mb'); rig.name='Rig'
bpy.context.view_layer.objects.active=b; bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
import bmesh
gi=b.vertex_groups['body'].index; rm=[v.index for v in b.data.vertices if not any(g.group==gi for g in v.groups)]
q=bmesh.new(); q.from_mesh(b.data); q.verts.ensure_lookup_table(); bmesh.ops.delete(q,geom=[q.verts[i] for i in rm],context='VERTS'); q.to_mesh(b.data); q.free()
for m in list(b.modifiers):
    if m.type!='ARMATURE': b.modifiers.remove(m)
if not any(m.type=='ARMATURE' for m in b.modifiers): b.modifiers.new('a','ARMATURE').object=rig
# ---- retarget
sc=bpy.context.scene; sc.render.fps=30
def retarget(f,name,a0,a1,inplace=False,step=4,loop=False,lens=(26,48),skip=5):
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
    # turn the performance to face straight ahead
    vx=vy=0
    for sf in range(a0,a1+1,step*4):
        sc.frame_set(sf); d=(s.pose.bones['Hips'].matrix.to_quaternion()@sR['Hips'].inverted())@Vector((0,-1,0)); vx+=d.x; vy+=d.y
    YC=Quaternion((0,0,1),-(math.atan2(vy,vx)+math.pi/2)) if name!='Walk' else Quaternion(); print(name,'yaw fix',round(math.degrees(YC.angle)))
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
    prev={}
    for sf in range(a0,a1+1,step):
        sc.frame_set(sf); W={}
        for x in rig.data.bones:
            n=x.name; R=x.matrix_local.to_quaternion()
            pr=(W[x.parent.name]@ (x.parent.matrix_local.to_quaternion().inverted()@R)) if x.parent else R
            if n in al and not n.endswith('FingerBase') and 'Thumb' not in n:
                w=YC@(s.pose.bones[n].matrix.to_quaternion()@sR[n].inverted())@al[n]@R
            else: w=pr
            W[n]=w; q=pr.inverted()@w
            if n in prev and prev[n].dot(q)<0: q.negate()
            prev[n]=q; pb=rig.pose.bones[n]; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=fr)
        p=YC@(s.pose.bones['Hips'].matrix.translation*k)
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
        for a0_ in range(skip,n-lens[0]-2,1 if lens[0]<60 else 6):
            for ln in range(lens[0],lens[1],1 if lens[0]<60 else 3):
                if a0_+ln<n-3:
                    c=sum(sum(1-abs(Q[a0_+o][q].dot(Q[a0_+ln+o][q])) for q in Q[0]) for o in(-2,0,2))
                    if c<best[0]: best=(c,a0_,a0_+ln)
        r0,r1=best[1],best[2]; w=lambda f:hb.matrix_local.to_quaternion()@L[f]
        d=w(r1)-w(r0); d.z=0; print('LOOP',best,'speed',d.length/((r1-r0)/30),'dir',d.normalized())
        ln=r1-r0; bl=8 if lens[0]<60 else 24; L0=w(r0)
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

C=dict(Walk=('07_04',2,450,dict(loop=True)),Kneel=('23_03',2,813,{}),Idle=('111_28',2,1900,dict(loop=True,inplace=True,lens=(230,400),skip=10)),Talk=('18_08',2,2080,dict(loop=True,inplace=True,lens=(230,400),skip=10)),Weep=('22_03',2,812,dict(loop=True,inplace=True,lens=(90,180),skip=6)),Sit=('13_04',2,2400,dict(loop=True,inplace=True,lens=(150,300),skip=10)))
w=sys.argv[1:] or list(C)
import re
acts=[]
for n in w:
    f,a0,a1,k=C[n]; a1=min(a1,int(open(f'{A}/build/{f}.bvh').read().split('Frames:')[1].split()[0])); acts.append(retarget(f,n,a0,a1,**k))
for a in acts:
    t=rig.animation_data.nla_tracks.new(); t.name=a.name; t.strips.new(a.name,1,a)
rig.animation_data.action=None
bpy.data.objects.remove(b)
for o in list(bpy.data.objects):
    if o is not rig: bpy.data.objects.remove(o)
out=A+'/out/moves_'+'_'.join(w)+'.glb'
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_optimize_animation_size=True)
print('GLB',out,os.path.getsize(out),'hip',rig.data.bones['Hips'].head_local.z)
