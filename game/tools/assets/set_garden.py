"""Gethsemane: old olive trees (trunks baked, leaves as cards), an oil-press stone and boulders."""
from setlib import *
bk=tex('bark_willow',.75,(1.7,1.55,1.35)); rk=tex('rock_boulder_dry',1.8,(.95,.88,.78)); st=tex('rock_boulder_dry',1.2,(.8,.72,.6)); rng=np.random.default_rng(11); LV=[]
def olive(x,z,s,seed):
    r=np.random.default_rng(seed); n=r.integers(3,5); H=1.25*s
    def trunk(u,v):  # gnarled, fluted, twisting
        a=u*2*math.pi; y=v*H; k=(.22*(1-v)**2.2+.20+.10*max(0,v-.75)*4)*s; tw=a+v*1.5; f=1+.22*math.sin(3*tw+seed)+.13*math.sin(5*tw+1)+.2*fbm((math.cos(a)*2,y*1.8,math.sin(a)*2+seed),3); return (x+k*f*math.cos(a)+.12*s*math.sin(v*2+seed),y-.08,z+k*f*math.sin(a)+.1*s*math.sin(v*2.4))
    grid('trunk',trunk,30,16,bk,1.4,True)
    def branch(p,d,l,rad,dep):
        P=[p]; R=[rad]; m=5
        for i in range(m): d=(d+V(r.normal(0,.20,3))+V((0,.05 if dep<2 else -.05,0))).normalized(); p=p+d*l/m; P.append(p); R.append(rad*(1-.55*(i+1)/m))
        tube('br',[tuple(q) for q in P],R,bk,7 if dep==0 else 5,1.)
        if dep<2:
            for k in range(3 if dep==0 else 4): i=min(m,2+k); q=P[i]; a=r.uniform(0,6.28); dd=(d*.55+V((math.cos(a),r.uniform(.0,.55),math.sin(a)))*.8).normalized(); branch(q,dd,l*r.uniform(.55,.75),R[i]*.72,dep+1)
        if dep>=1:
            for q in P[2 if dep==1 else 1:]:
                for _ in range(3): LV.append((q+V(r.normal(0,.13*s,3)),V((x,H+.75*s,z)),r.uniform(.42,.68)*s,r))
    for k in range(n): a=k*2*math.pi/n+r.uniform(-.4,.4); branch(V((x+.13*s*math.cos(a)+.12*s*math.sin(2+seed),H*.86,z+.13*s*math.sin(a))),V((math.cos(a)*.75,.8,math.sin(a)*.75)).normalized(),1.15*s,.135*s,0)
for i,(x,z,s) in enumerate(((-2.5,-2.7,1.25),(2.7,-3.2,1.15),(-5.2,-5.6,1.3),(5.6,-6.0,1.35),(.6,-8.2,1.25),(-4.9,1.4,1.2),(4.6,1.9,1.15))): olive(x,z,s,i*3+1)
for n,x,z,s,r in(('namaqualand_boulder_03',.15,-3.35,.75,.5),('namaqualand_boulder_05',-1.5,-1.1,0.65,1.),('namaqualand_boulder_05',1.75,-1.2,0.76,2.6),('stone_01',.8,-1.5,2.4,.4),('stone_01',-.7,-2.2,3.,2.),('namaqualand_boulder_05',-6.8,-3.4,1.,1.),('namaqualand_boulder_05',6.9,-3.2,1.35,3.)): prop(n,(x,-.07,z),s,r,1300,.9)
lathe('press',(-3.7,-.03,-.9),[(0,.34),(.42,.33),(.50,.40),(.60,.40),(.63,.33),(.62,0),(.6,-.05)],st,36,1.3)
q=bmesh.new(); uv=q.loops.layers.uv.new('UVMap'); col=q.loops.layers.color.new('Col'); nor=[]
for p,c,s,r in LV:
    out_=(p-c); out_=out_.normalized() if out_.length>0 else V((0,1,0)); a=V(r.normal(0,1,3)); a=(a-out_*a.dot(out_)*.6).normalized(); u=a.cross(V(r.normal(0,1,3))).normalized(); t=r.integers(0,4); ox,oy=(t%2)*.5,(t//2)*.5; sh=min(1.,.42+.5*(p-c).length/1.6)+r.uniform(-.08,.08)
    vs=[q.verts.new(B(*(p+a*s*i+u*s*j*.5))) for i,j in((0,-1),(0,1),(1,1),(1,-1))]; f=q.faces.new(vs); n=B(*(out_*.8+V((0,.45,0)))).normalized(); nor+=[n]*4
    for l,(U,W) in zip(f.loops,((0,0),(.5,0),(.5,.5),(0,.5))): l[uv].uv=(ox+U,oy+W); l[col]=(sh,sh,sh,1)
me=bpy.data.meshes.new('Leaves'); q.to_mesh(me); q.free(); lo=bpy.data.objects.new('Leaves',me); sc.collection.objects.link(lo); lm=bpy.data.materials.new('Leaf'); me.materials.append(lm); me.normals_split_custom_set_from_vertices(nor); print('leaf cards',len(LV)); lo.hide_render=True
occluder(-.02); bake('garden',2048,max(8,SPP//2),1.05,'COLOR',keep=(lo,))
