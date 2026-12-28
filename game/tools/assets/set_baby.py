"""The newborn: a sleeping face from the CC0 base mesh, wrapped in linen bands."""
from common import *
import numpy as np,math; H=svc('.services.humanservice','HumanService'); TS=svc('.services.targetservice','TargetService')
b=H.create_human(macro_detail_dict=dict(gender=.5,age=.0,muscle=.4,weight=.6,proportions=.5,height=.4,cupsize=.4,firmness=.6,race=dict(asian=.15,caucasian=.7,african=.15)))
for f in('eye-left-closure','eye-right-closure'): TS.load_target(b,A+f'/mpfb2/src/mpfb/data/targets/expression/units/caucasian/{f}.target.gz',weight=1.)
rig=H.add_builtin_rig(b,'cmu_mb'); hd=rig.data.bones['Head'].head_local.copy(); bpy.context.view_layer.objects.active=b; bpy.ops.object.shape_key_remove(all=True,apply_mix=True); gi=b.vertex_groups['body'].index; ok=[any(g.group==gi for g in v.groups) and v.co.z>hd.z-.06+.35*max(0,v.co.y-hd.y)+max(0,abs(v.co.x)-.03)*1.6 for v in b.data.vertices]
co=[tuple(v.co-hd) for v in b.data.vertices]; uv=b.data.uv_layers.active.data; F=[([v for v in p.vertices],[tuple(uv[i].uv) for i in p.loop_indices]) for p in b.data.polygons if all(ok[v] for v in p.vertices)]; print('head faces',len(F),'span',max(c[2] for c,o in zip(co,ok) if o))
from setlib import *
ln=tex('rough_linen',.22,(.95,.89,.78)); q=bmesh.new(); L=q.loops.layers.uv.new('UVMap'); M={}
top=max(c[2] for c,o in zip(co,ok) if o); k=.135/top     # newborn head height
def P(c): x,y,z=(a*k for a in c); return V((x,z,-y))      # lying on the back: crown toward +y (Blender), face up
for vs,us in F:
    for v in vs: M.setdefault(v,None); M[v]=M[v] or q.verts.new(P(co[v])+V((0,.0,.055)))
    try: f=q.faces.new([M[v] for v in vs])
    except ValueError: continue
    for l,u in zip(f.loops,us): l[L].uv=u
sk=bpy.data.materials.new('sk'); sk.use_nodes=True; nt=sk.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(A+'/packs/hm08-mh_system_CC0/assets/skins/young_caucasian_female/'+[g for g in sorted(os.listdir(A+'/packs/hm08-mh_system_CC0/assets/skins/young_caucasian_female')) if 'diffuse' in g][0]); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; nt.links.new(u.outputs[0],t.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(.72,.50,.39,1); nt.links.new(t.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],nt.nodes['Principled BSDF'].inputs['Base Color'])
bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); add('head',q,sk,True,3.)
# body: a tapered bundle whose surface steps where the bands overlap; game space: feet toward +z, face up
def bundle(u,v):
    a=u*2*math.pi; z=-.02+.42*v; r=np.interp(v,[0,.06,.2,.45,.75,.93,1],[.036,.062,.082,.080,.062,.046,.0]); w=(v*8.5+.55*math.sin(a)*.5+.12*math.cos(2*a))%1; r+=.0055*w+.002*math.sin(9*a+v*30); return (r*1.05*math.cos(a),.062+r*.80*math.sin(a),z)
grid('bundle',bundle,56,96,ln,1.6)
def hood(u,v):   # linen folded round the head, open over the face
    a=u*2*math.pi; ph=v*math.pi; d=V((math.sin(ph)*math.cos(a),math.sin(ph)*math.sin(a),-math.cos(ph))); w=.0025*math.sin(a*7+v*9)+.002*math.sin(v*31); return (d.x*(.080+w),.055+d.y*(.086+w),-.058+d.z*(.100+w))
def keep(u,v): x,y,z=hood(u,v); return (V((x,y-.055,z+.058)).normalized()).dot(V((0,.955,.295)))<.80
grid('hood',hood,64,44,ln,1.6,False,keep)
occluder(-.02,2.); bake('baby',1024,max(8,SPP//2),1.05,'COLOR')
