"""python tools/assets/people.py <name>   One person: body, face, clothes, hair. Writes $ASSET_DIR/out2/<name>.glb and, for the crowd, <name>_lo.glb"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from specs import SPECS
import bmesh,math,json,time
import numpy as np
from mathutils import Matrix,Vector as V,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import garment as G
from garment import getco,setco,getno,ev
T0=time.time(); say=lambda *a: print(f'[{time.time()-T0:5.0f}s]',*a,flush=True)
name=sys.argv[1]; S=dict(SPECS[name]); OUT=A+'/out2'; CACHE=A+'/build/ppl'; os.makedirs(OUT,exist_ok=True); os.makedirs(CACHE,exist_ok=True); REDO=set(sys.argv[2].split(',')) if len(sys.argv)>2 else set()
H=svc('.services.humanservice','HumanService'); TS=svc('.services.targetservice','TargetService')
SYS=A+'/packs/hm08-mh_system_CC0/assets/'; TG=A+'/mpfb2/src/mpfb/data/targets/'; RG=A+'/mpfb2/src/mpfb/data/rigs/standard/'
m=dict(gender=1.,age=.55,muscle=.5,weight=.45,proportions=.6,height=.5,cupsize=.4,firmness=.6,race=dict(asian=.1,caucasian=.7,african=.2)); m.update(S.get('macro',{})); MALE=m['gender']>.5
b=H.create_human(macro_detail_dict=m)
for t,w in S.get('face',{}).items():
    for f in ([t] if os.path.exists(TG+t+'.target.gz') else [t.replace('/','/l-',1),t.replace('/','/r-',1)]): TS.load_target(b,TG+f+'.target.gz',weight=w)
rig=H.add_builtin_rig(b,'cmu_mb'); rig.name='Rig'; B=rig.data.bones; J=lambda n:B[n].head_local.copy(); BN=[x.name for x in B]; ix=BN.index
# ---------- expressions, as differences on the base mesh
U=TG+'expression/units/caucasian/'
EXP={'blink':[('eye-left-closure',1),('eye-right-closure',1)],'talk':[('mouth-open',.62),('mouth-depression',.12)],'round':[('mouth-compression',.75),('mouth-open',.3)],
     'sorrow':[('eyebrows-left-inner-up',.95),('eyebrows-right-inner-up',.95),('mouth-depression',.42),('eye-left-slit',.12),('eye-right-slit',.12)],'smile':[('mouth-corner-puller',.62),('eye-left-slit',.3),('eye-right-slit',.3)]}
nb=len(b.data.vertices); D={}
def keyco(k): a=np.empty(nb*3,np.float32); k.data.foreach_get('co',a); return a.reshape(-1,3)
for e,l in EXP.items():
    d=np.zeros((nb,3),np.float32)
    for f,w in l:
        before={k.name for k in b.data.shape_keys.key_blocks}; TS.load_target(b,U+f+'.target.gz',weight=0.0); k=[k for k in b.data.shape_keys.key_blocks if k.name not in before][0]; d+=w*(keyco(k)-keyco(b.data.shape_keys.key_blocks[0])); b.shape_key_remove(k)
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
    I=np.array([r[0] for r in rows]); W=np.array([r[1] for r in rows],np.float32); return {e:(d[I]*W[:,:,None]).sum(1) for e,d in D.items()}
delta={}
def asset(path,n,mh=None):
    o=H.add_mhclo_asset(path,b,asset_type='Clothes',subdiv_levels=0,material_type='MAKESKIN'); o.name=n; delta[n]=clo_delta(path,len(o.data.vertices))
    mt=mh or path.replace('.mhclo','.mhmat')
    for l in open(mt,errors='ignore') if os.path.exists(mt) else ():
        if l.startswith('diffuseTexture'): o['tex']=os.path.join(os.path.dirname(mh or path),l.split(None,1)[1].strip())
    return o
eyes=asset(SYS+'eyes/low-poly/low-poly.mhclo','Eyes',SYS+'eyes/materials/brown.mhmat'); lash=asset(SYS+'eyelashes/eyelashes02/eyelashes02.mhclo','Lashes'); brow=asset(SYS+'eyebrows/eyebrow010/eyebrow010.mhclo','Brows'); teeth=asset(SYS+'teeth/teeth_base/teeth_base.mhclo','Teeth'); scalp=asset(SYS+('hair/short02/short02.mhclo' if MALE else 'hair/bob01/bob01.mhclo'),'Scalp')
bpy.ops.object.select_all(action='DESELECT')
for o in [b,eyes,lash,brow,teeth,scalp]:
    if o.data.shape_keys: bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    if o is not b:
        for md in list(o.modifiers): o.modifiers.remove(md)
gi={g.name:g.index for g in b.vertex_groups}; idx2n={g.index:g.name for g in b.vertex_groups}; bones=set(BN)
def wmat(o):
    W=np.zeros((len(o.data.vertices),len(BN)),np.float32); mp={g.index:ix(g.name) for g in o.vertex_groups if g.name in bones}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in mp: W[v.index,mp[g.group]]=g.weight
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
WB=wmat(b); DOM=[BN[i] for i in WB.argmax(1)]; body_g=gi['body']; BODY=np.array([any(g.group==body_g for g in v.groups) for v in b.data.vertices])
# ---------- hands at rest: fingers curl a little, more towards the small finger
def curl():
    r=json.load(open(RG+'rig.default.json')); w=json.load(open(RG+'weights.default.json'))['weights']; P=getco(b); N0=P.copy(); jv={g.name:[v.index for v in b.data.vertices if any(q.group==g.index for q in v.groups)] for g in b.vertex_groups if g.name.startswith('joint-') and 'finger' in g.name}
    jp=lambda c: P[jv[c]].mean(0)
    for s,sg in(('L',1),('R',-1)):
        q=lambda f,k,e: V(jp(r[f'finger{f}-{k}.{s}'][e]['cube_name'])); a,c=q(2,1,'head'),q(5,1,'head'); mid=q(3,1,'head'); wr=J(('Left' if sg>0 else 'Right')+'Hand'); fwd=(mid-wr).normalized(); across=(c-a).normalized(); palm=fwd.cross(across).normalized()
        if palm.z>0: palm=-palm # palms face down in the rest pose
        for f,(a1,a2,a3,sp) in {1:(6,12,10,8),2:(13,20,12,-4),3:(17,25,15,0),4:(22,28,17,4),5:(27,30,18,9)}.items():
            M=Matrix(); dr=(q(f,1,'tail')-q(f,1,'head')).normalized(); ax=dr.cross(palm).normalized()
            for k,an in((1,a1),(2,a2),(3,a3)):
                p=M@q(f,k,'head'); R=Matrix.Rotation(math.radians(an),4,ax)
                if k==1: R=Matrix.Rotation(math.radians(sp)*(1 if (palm.cross(dr)).dot(across)>0 else -1)*-1,4,palm)@R
                M=Matrix.Translation(p)@R@Matrix.Translation(-p)@M; X=np.array(M); I=np.array([i for i,_ in w[f'finger{f}-{k}.{s}']]); wt=np.array([x for _,x in w[f'finger{f}-{k}.{s}']],np.float32)[:,None]
                N0[I]+=wt*((P[I]@X[:3,:3].T+X[:3,3])-P[I])
    setco(b,N0)
curl(); say('body',nb)
# ---------- body measures and the two poses used for dressing
P0=getco(b); hd,nk,sh=J('Head'),J('Neck'),J('LeftArm'); HB=P0[BODY&(P0[:,2]>hd.z+.06)]
PM=np.tile(np.eye(4,dtype=np.float32),(len(BN),1,1))
def pose(deg,fwd=.02):
    """arms at `deg` from straight down"""
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0)
    for s,sg in(('Left',1),('Right',-1)):
        for bn,el in((s+'Arm',0),(s+'ForeArm',S.get('elbow',12)*max(0,1-deg/45))):
            pb=rig.pose.bones[bn]; M=pb.bone.matrix_local; ch=s+('ForeArm' if bn.endswith('ForeArm') is False else 'Hand'); d=(J(ch)-J(bn)).normalized(); a=math.radians(deg-(0 if bn.endswith('ForeArm') is False else 5*max(0,1-deg/45))); t=V((sg*math.sin(a),-fwd-math.sin(math.radians(el)),-math.cos(a))).normalized(); r=d.rotation_difference(t); q=M.to_quaternion()
            if bn.endswith('ForeArm'): bpy.context.view_layer.update(); par=rig.pose.bones[s+'Arm']; Rp=(par.matrix.to_quaternion()@par.bone.matrix_local.to_quaternion().inverted()); r=Rp.inverted()@ (Rp@d).rotation_difference(t)@Rp
            pb.rotation_quaternion=q.inverted()@r@q
    bpy.context.view_layer.update()
    for i,n in enumerate(BN): pb=rig.pose.bones[n]; PM[i]=np.array(pb.matrix@pb.bone.matrix_local.inverted())
def skin(P,W,inv=False):
    M=np.einsum('vb,bij->vij',W,PM); M=np.linalg.inv(M) if inv else M; return np.einsum('vij,vj->vi',M[:,:3,:3],P)+M[:,:3,3]
def sub(keep,n):
    o=b.copy(); o.data=b.data.copy(); o.name=n; bpy.context.collection.objects.link(o)
    for md in list(o.modifiers): o.modifiers.remove(md)
    q=bmesh.new(); q.from_mesh(o.data); q.verts.ensure_lookup_table(); bmesh.ops.delete(q,geom=[v for v in q.verts if not keep[v.index]],context='VERTS'); q.to_mesh(o.data); q.free(); return o
pose(90,0); HX=float(skin(np.array([J('LeftHand')],np.float32),np.eye(len(BN),dtype=np.float32)[[ix('LeftForeArm')]])[0,0])
M_=dict(shoulder_z=float(sh.z),shoulder_x=float(sh.x),hand_x=HX,neck_z=float(nk.z),neck_y=float(nk.y),chest_y=(lambda q: float(q.min()+q.max())/2)(P0[BODY&(abs(P0[:,2]-(sh.z-.12))<.03)&(abs(P0[:,0])<.12),1]),head_top=float(HB[:,2].max()),head_front=float(HB[:,1].min()),head_back=float(HB[:,1].max()),head_r=float(abs(HB[:,0]).max()),head_z=float(hd.z),waist=float(J('LowerBack').z+.075)); say('measures',{k:round(v,3) for k,v in M_.items()})
hem=S.get('hem',.07); LONG=hem<.2; K=['hem','sleeve','mantle','mantle_len','mantle_open','veil','veil_w','veil_l','veil_brow','belt','elbow','macro']
sig=json.dumps([str(S.get(k)) for k in K]); cf=f'{CACHE}/{name}.npz'; old=dict(np.load(cf,allow_pickle=True)) if os.path.exists(cf) and 'cloth' not in REDO else {}
for k in('veil','mantle'):
    if k in REDO: old.pop(k,None)
coll=sub(BODY,'Collider'); WC=wmat(coll); C0=getco(coll); parts={}
robe,R0,ri=G.tunic(M_,hem=hem,sleeve=S.get('sleeve',.93),h=S.get('cell',.0165)); wz=M_['waist']; torso=abs(R0[:,0])<.31
if 'robe' in old: robeP=old['robe']
else:
    G.collider(coll,.005,S.get('slip',3)); shr=np.exp(-((R0[:,2]-wz)/.022)**2)*torso if S.get('belt',True) else np.zeros(len(R0))
    def step(f): k=G.sm(6,44,f); k=float(k); pose(45-k*(45-S.get('arm',14)),.02*k); setco(coll,skin(C0,WC)); coll.update_tag()
    F=88; robeP=G.sim(robe,F,fr=3,shrink=(shr,S.get('cinch',.52)),pose=step,quality=S.get('q',7)); say('robe',len(robeP),'low',round(float(robeP[:,2].min()),3),'nan',int((~np.isfinite(robeP)).sum()))
pose(S.get('arm',14)); setco(coll,skin(C0,WC)); setco(robe,robeP); parts['Robe']=(robe,R0,ri)
np.savez(cf,robe=robeP,**{k:v for k,v in old.items() if k!='robe'})
def still(o): # what the outer clothes lie on
    c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); [c.modifiers.remove(x) for x in list(c.modifiers)]; c.name='Still'; G.collider(c,.007,S.get('grip',22)); return c
if S.get('mantle'):
    HMAX=float(abs(getco(coll)[:,0]).max())
    mn,X0,mi=G.cape(M_,length=S.get('mantle_len',1.08),open_=S.get('mantle_open',126),seed=len(name)+ord(name[0]),out=(HMAX+.05,.27*sh.x/.198*.5+.135),pleat=S.get('pleat',.02))
    if 'mantle' in old: mp=old['mantle']
    else:
        if not coll.modifiers: G.collider(coll,.006,20)
        rc=still(robe); s_=mi['v']*S.get('mantle_len',1.08); mp=G.sim(mn,S.get('mf',62),mass=.42,bend=1.6,tens=22,fr=20,sfr=4,quality=6,dist=.006,pin=.75*np.clip((.085-s_)/.04,0,1)*(abs(mi['u'])>.25)); bpy.data.objects.remove(rc); say('mantle',len(mp),'low',round(float(mp[:,2].min()),3))
    setco(mn,mp); parts['Mantle']=(mn,X0,mi); old['mantle']=mp
if S.get('veil'):
    ve,X0,vi=G.veil(M_,half=S.get('veil_w',.46),length=S.get('veil_l',.9),brow=S.get('veil_brow',.0))
    if 'veil' in old: vp=old['veil']
    else:
        if not coll.modifiers: G.collider(coll,.006,20)
        rc=[still(o) for o in[robe]+([mn] if S.get('mantle') else [])]; pin=np.clip((.075-abs(vi['s']))/.03,0,1)*np.clip((.13-vi['v'])/.04,0,1); vp=G.sim(ve,64,mass=.24,bend=.8,tens=18,pin=pin,fr=16,sfr=4,quality=6,dist=.004,selfc=S.get('veil_self',False)); [bpy.data.objects.remove(x) for x in rc]; say('veil',len(vp),'low',round(float(vp[:,2].min()),3))
    setco(ve,vp); parts['Veil']=(ve,X0,vi); old['veil']=vp
np.savez(cf,robe=robeP,**{k:v for k,v in old.items() if k in('mantle','veil')})
# ================================================= from drapes to a light mesh with the folds drawn on
if 'drape' in sys.argv[3:]: sys.exit()
def tris(o):
    o.data.calc_loop_triangles(); n=len(o.data.loop_triangles); v=np.empty(n*3,np.int32); l=np.empty(n*3,np.int32); o.data.loop_triangles.foreach_get('vertices',v); o.data.loop_triangles.foreach_get('loops',l); return v.reshape(-1,3),l.reshape(-1,3)
def luv(o): a=np.empty(len(o.data.loops)*2,np.float32); o.data.uv_layers.active.data.foreach_get('uv',a); return a.reshape(-1,2)
def edges(o): a=np.empty(len(o.data.edges)*2,np.int32); o.data.edges.foreach_get('vertices',a); return a.reshape(-1,2)
def relax(A,E,k,it,mask=None):
    n=len(A); deg=np.bincount(E.ravel(),minlength=n)[:,None]+1e-6
    for _ in range(it):
        s=np.zeros_like(A); np.add.at(s,E[:,0],A[E[:,1]]); np.add.at(s,E[:,1],A[E[:,0]]); N=A*(1-k)+k*s/deg; A=N if mask is None else np.where(mask[:,None],N,A)
    return A
def bvh(*obs):
    P=[];F=[];n=0
    for o in obs: c=getco(o); P+=[tuple(p) for p in c]; F+=[tuple(int(i)+n for i in p.vertices) for p in o.data.polygons]; n+=len(c)
    return BVHTree.FromPolygons(P,F)
HEMI=(lambda k: np.stack([np.cos(k*2.39996)*np.sqrt((k+.5)/28),np.sin(k*2.39996)*np.sqrt((k+.5)/28),np.sqrt(1-(k+.5)/28)],1))(np.arange(28))
def occl(P,N,T,far=.35,off=.004):
    r=np.empty(len(P),np.float32)
    for i,(p,n) in enumerate(zip(P,N)):
        a=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]); t=np.cross(a,n); t/=np.linalg.norm(t)+1e-9; D_=HEMI@np.stack([t,np.cross(n,t),n]); o_=V(p+n*off); s=0
        for d in D_:
            h=T.ray_cast(o_,V(d),far); s+=1 if h[0] is None else min(1,h[3]/far)*.8
        r[i]=s/28
    return r
def raster(UV3,A3,H,W,out,wt):
    """fills `out` with vertex values A3 (n,3,k) over triangles UV3 (n,3,2) in pixels"""
    for t,a in zip(UV3,A3):
        lo=np.floor(t.min(0)-.5).astype(int); hi=np.ceil(t.max(0)+.5).astype(int); X,Y=np.meshgrid(np.arange(max(lo[0],0),min(hi[0]+1,W)),np.arange(max(lo[1],0),min(hi[1]+1,H)))
        if not X.size: continue
        (ax,ay),(bx,by),(cx,cy)=t; d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        l1=((by-cy)*(X+.5-cx)+(cx-bx)*(Y+.5-cy))/d; l2=((cy-ay)*(X+.5-cx)+(ax-cx)*(Y+.5-cy))/d; l3=1-l1-l2; ok=(l1>-.04)&(l2>-.04)&(l3>-.04); y,x=Y[ok],X[ok]; inside=np.minimum(np.minimum(l1,l2),l3)[ok]; k=inside>wt[y,x]; y,x=y[k],x[k]; wt[y,x]=inside[k]; L_=np.stack([l1[ok][k],l2[ok][k],l3[ok][k]],1); out[y,x]=L_@a
ATLAS=3.4; hip=M_['waist']-.075
bc=getco(coll); near=KDTree(len(bc)); [near.insert(p,i) for i,p in enumerate(bc)]; near.balance(); isarm=np.array([('Arm' in n or 'Hand' in n or 'Thumb' in n or 'Finger' in n) for n in BN]); WB_=WC.copy()
for s in('Left','Right'):
    hand=[i for i,n in enumerate(BN) if n.startswith(s) and ('Hand' in n or 'Thumb' in n or 'Finger' in n)]; WB_[:,ix(s+'ForeArm')]+=WB_[:,hand].sum(1); WB_[:,hand]=0
    for f in('Foot','ToeBase'):
        if s+f in BN: WB_[:,ix(s+'Leg')]+=WB_[:,ix(s+f)]; WB_[:,ix(s+f)]=0
armw=WB_[:,isarm].sum(1); KA=KDTree(int((armw>.5).sum())); [KA.insert(bc[i],int(i)) for i in np.nonzero(armw>.5)[0]]; KA.balance(); KT=KDTree(int((armw<=.5).sum())); [KT.insert(bc[i],int(i)) for i in np.nonzero(armw<=.5)[0]]; KT.balance()
def follow(P,K,n=5): 
    W=np.zeros((len(P),len(BN)),np.float32)
    for i,p in enumerate(P):
        h=K.find_n(p,n); w=np.array([1/(x[2]+.004)**2 for x in h]); W[i]=(WB_[[x[1] for x in h]]*(w/w.sum())[:,None]).sum(0)
    return W
def hang(W,P,E,z0,it): # below the waist the cloth is one curtain, shared softly between the hips and both legs
    low=P[:,2]<z0; W=relax(W,E,.6,it,low); k=np.clip((hip+.05-P[:,2])/.25,0,1)[:,None]*.0; return W
rows=[];pieces=[]
def piece(o,part,W,lod,y0,x0=0.,ao=None,over=None):
    pieces.append(dict(o=o,part=part,W=W,lod=lod,off=(x0,y0),ao=ao))
# robe
def rim(o):
    """open edges of the cloth: pairs of vertices"""
    from collections import Counter
    c=Counter(k for p in o.data.polygons for k in p.edge_keys); return np.array([k for k,n in c.items() if n==1],np.int32)
def fair(o,it=6): # a hem runs evenly: its line is smoothed along itself
    E=rim(o); P=getco(o); on=np.zeros(len(P),bool); on[E.ravel()]=True; deg=np.bincount(E.ravel(),minlength=len(P)); on&=deg==2; setco(o,relax(P,E,.5,it,on))
def off_skin(o,sel,gap):
    T=bvh(coll); P=getco(o)
    for i in np.nonzero(sel(P))[0]:
        h=T.find_nearest(V(P[i]),.05)
        if h[0] is not None:
            d=(V(P[i])-h[0]).dot(h[1])
            if d<gap: P[i]+=np.array(h[1])*(gap-d)
    setco(o,P)
fair(robe); setco(robe,relax(getco(robe),edges(robe),.5,2)); NECK=lambda P:(P[:,2]>M_['neck_z']-.17)&(abs(P[:,0])<.17)
for g_ in(.010,.008): off_skin(robe,NECK,g_); fair(robe,3)
off_skin(robe,NECK,.007)
if S.get('armor'): # under the breastplate and the belt the tunic is held against the body
    P=getco(robe); kd=KDTree(len(P)); [kd.insert(q,i) for i,q in enumerate(R0)]; kd.balance() # the short tunic slid to one side while it fell: one half is taken for both
    P[:,0]=np.where(R0[:,0]>=-1e-4,np.maximum(P[:,0],R0[:,0]*.62),P[:,0]); P[np.abs(R0[:,0])<=1e-4,0]=0
    for i in np.nonzero(R0[:,0]<-1e-4)[0]: P[i]=P[kd.find(V(R0[i]*np.array([-1,1,1])))[1]]*np.array([-1,1,1])
    P=relax(P,edges(robe),.6,30,(np.abs(R0[:,0])<.16)&(P[:,2]<hip+.02)); P=relax(P,edges(robe),.5,6,P[:,2]<hip+.02)
    BC=getco(coll); T=bvh(coll); fl=ri['flat']; sel=(P[:,2]>hip-.02)&(P[:,2]<M_['shoulder_z']+.02)&(np.abs(fl[:,0])<M_['shoulder_x']+.06)
    for i in np.nonzero(sel)[0]:
        z=P[i,2]; sl=BC[(np.abs(BC[:,2]-z)<.03)&(np.abs(BC[:,0])<.09)]; c=np.array([0,sl[:,1].mean() if len(sl) else 0,z]); d=P[i]-c; r=np.linalg.norm(d); h=T.ray_cast(V(c),V(d/max(r,1e-6)),.5)
        if h[0] is not None and r>h[3]+.012: k=float(np.clip((z-hip+.02)/.08,0,1)); P[i]=c+d/r*(r+(h[3]+.012-r)*k)
    setco(robe,relax(P,edges(robe),.5,2))
Pr=getco(robe); ax=np.abs(ri['flat'][:,0]); arm_=G.sm(M_['shoulder_x']+.0,M_['shoulder_x']+.10,ax)*(ri['flat'][:,1]>M_['shoulder_z']-.2); # measured on the flat pattern, so the whole sleeve goes with the arm
Wt,Wa=follow(Pr,KT),follow(Pr,KA); W=Wt*(1-arm_[:,None])+Wa*arm_[:,None]; Er=edges(robe); W=relax(W,Er,.5,5); low=(Pr[:,2]<hip+.0)&(arm_<.01)
if LONG: W=relax(W,Er,.6,60,low)
else: W=relax(W,Er,.6,18,low)
KP=KDTree(len(Pr)); [KP.insert(p,i) for i,p in enumerate(Pr)]; KP.balance(); pit=(abs(ri['flat'][:,0])>M_['shoulder_x']-.09)&(abs(ri['flat'][:,0])<M_['shoulder_x']+.16)&(ri['flat'][:,1]>M_['shoulder_z']-.34); Q=W.copy() # under the arm the front and the back of the cloth are close together: they must move as one
for _ in range(3):
    Q2=Q.copy()
    for i in np.nonzero(pit)[0]: h=np.array([x[1] for x in KP.find_range(V(Pr[i]),.09)]); h=h[np.linalg.norm(ri['flat'][h]-ri['flat'][i],axis=1)<.04]; Q2[i]=Q[h].mean(0)
    Q=Q2
W=Q
piece(robe,0,W,S.get('t_robe',4600),0.)
def under(o,cover,gap=.007): # whatever pokes through the layer above goes back under it
    T=bvh(cover); P=getco(o); n=0
    for i,p in enumerate(P):
        h=T.find_nearest(V(p),.05)
        if h[0] is None: continue
        d=(V(p)-h[0]).dot(h[1])
        if d>-gap: P[i]-=np.array(h[1])*(d+gap); n+=1
    setco(o,P); return n
def outward(o): # normals must point away from the body
    N=getno(o); P=getco(o); c=np.array([0,M_['neck_y'],0]); s=((P-c)*N)[:,:2].sum(1); 
    if (s*(P[:,2]<M_['neck_z']-.05)).sum()<0: o.data.flip_normals(); o.data.update()
robe_y=ri['uvh']+.03
if 'Mantle' in parts:
    fair(mn); Pm=relax(getco(mn),edges(mn),.5,2); setco(mn,Pm); outward(mn); outward(robe); T=bvh(robe)
    for i,p in enumerate(Pm):
        h=T.find_nearest(V(p),.03)
        if h[0] is not None:
            d=(V(p)-h[0]).dot(h[1])
            if d<.006 and d>-.03: Pm[i]+=np.array(h[1])*(.006-d)
    setco(mn,relax(Pm,edges(mn),.35,1)); say('robe pushed under',under(robe,mn)); Pr=getco(robe); Pm=getco(mn); Em=edges(mn); Wt,Wa=follow(Pm,KT),follow(Pm,KA); sd=np.array([KA.find(p)[2]-KT.find(p)[2] for p in Pm]); k=np.clip(.5-sd/.12,0,1)*np.clip((Pm[:,2]-(hip-.1))/.2,0,1); W=Wt*(1-.75*k[:,None])+Wa*.75*k[:,None]; W=relax(W,Em,.6,14); W=relax(W,Em,.6,50,Pm[:,2]<hip+.05); piece(mn,1,W,S.get('t_mantle',3000),robe_y)
    # the part of the robe that the mantle always covers is marked, so the game can leave it out and it never shows through a fold
    T=bvh(mn); Nr=getno(robe); cv=np.array([T.ray_cast(V(Pr[i]-Nr[i]*.004),V(Nr[i]),.14)[0] is not None for i in range(len(Pr))],np.float32)*(arm_<.05); Eb=edges(robe)
    for _ in range(4): c2=cv.copy(); np.minimum.at(c2,Eb[:,0],cv[Eb[:,1]]); np.minimum.at(c2,Eb[:,1],cv[Eb[:,0]]); cv=c2
    pieces[0]['cov']=cv; say('robe under the mantle',int(cv.sum()),len(cv))
if 'Veil' in parts:
    fair(ve); Pv=relax(getco(ve),edges(ve),.5,2); setco(ve,Pv); N=getno(ve); up=Pv[:,2]>M_['head_top']-.03
    if N[up,2].mean()<0: ve.data.flip_normals(); ve.data.update()
    outward(robe); T=bvh(mn if 'Mantle' in parts else robe); 
    for i,p in enumerate(Pv):
        h=T.find_nearest(V(p),.03)
        if h[0] is not None:
            d=(V(p)-h[0]).dot(h[1]); 
            if d<.007 and d>-.03: Pv[i]+=np.array(h[1])*(.007-d)
    setco(ve,Pv); W=np.zeros((len(Pv),len(BN)),np.float32); z=Pv[:,2]; f=np.clip((M_['head_z']+.03-z)/.17,0,1); f=f*f*(3-2*f); g=np.clip((M_['shoulder_z']-.12-z)/.3,0,1); g=g*g*(3-2*g); W[:,ix('Head')]=1-f; W[:,ix('Spine1')]=f*(1-g); W[:,ix('Spine')]=f*g; T=relax(follow(Pv,KA),edges(ve),.6,10)
    ka=np.clip((abs(Pv[:,0])-M_['shoulder_x']+.02)/.10,0,1)[:,None]*np.clip((M_['shoulder_z']+.03-z)/.1,0,1)[:,None]*.6; W=W*(1-ka)+T*ka; W=relax(W,edges(ve),.6,8); piece(ve,1,W,S.get('t_veil',2200),robe_y,mi['uvw']+.04 if 'Mantle' in parts else 0.)
top_y=robe_y+max([mi['uvh'] if 'Mantle' in parts else 0,vi['uvh'] if 'Veil' in parts else 0])+.03
# belt: a long woven sash wound round, tied at the front, its ends hanging
if S.get('belt',True):
    outward(robe); T=BVHTree.FromPolygons([tuple(p) for p in Pr],[tuple(p.vertices) for p in robe.data.polygons if max(arm_[i] for i in p.vertices)<.01 and max(abs(R0[i,0]) for i in p.vertices)<.45]); wz=M_['waist']; cy=float(Pr[(abs(Pr[:,2]-wz)<.03)&(arm_<.01),1].mean()); NA=64; ang=np.linspace(0,2*np.pi,NA+1); P=[];F=[];U=[]; rad=[]; prof=[(-.027,.001),(-.024,.008),(-.009,.0115),(.0,.0095),(.009,.0115),(.024,.008),(.027,.001)]
    for t in ang[:-1]:
        o_=V((0,cy,wz)); d=V((math.sin(t),-math.cos(t),0)); r=[]
        for dz in(-.018,-.009,0,.009,.018):
            h=T.ray_cast(o_+V((0,0,dz)),d,.4); r.append(h[3] if h[0] is not None else .13)
        rad.append(sorted(r)[2]+.006)
    rad=np.array(rad); 
    for _ in range(6): rad=np.maximum(rad,(np.roll(rad,1)+np.roll(rad,-1))/2)*.5+(np.roll(rad,1)+np.roll(rad,-1))*.25
    rad=np.append(rad,rad[0]); tilt=lambda t:.012*math.cos(t)
    for i in np.nonzero((abs(Pr[:,2]-wz)<.05)&(arm_<.01)&(abs(R0[:,0])<.45))[0]: # the sash holds the cloth in
        q=Pr[i]; t=math.atan2(q[0],-(q[1]-cy))%(2*math.pi); r=math.hypot(q[0],q[1]-cy); lim=np.interp(t,ang,rad); k=1-float(G.sm(.024,.05,abs(q[2]-wz+tilt(t))))
        if r>lim: f=(lim+(r-lim)*(1-k))/r; Pr[i,0]*=f; Pr[i,1]=cy+(q[1]-cy)*f
    setco(robe,Pr)
    for k,(h_,e_) in enumerate(prof):
        for i,t in enumerate(ang): P.append((math.sin(t)*(rad[i]+e_),cy-math.cos(t)*(rad[i]+e_),wz+h_-tilt(t)+.004*math.sin(t*3+1)))
    for k in range(len(prof)-1):
        for i in range(NA): a_=k*(NA+1)+i; f=[a_,a_+1,a_+NA+2,a_+NA+1]; F.append(f); U.append([((c%(NA+1))/NA*.95,(c//(NA+1))/6*.08) for c in f])
    tx=S.get('knot',.5); kt=np.array([math.sin(tx)*(np.interp(tx,ang,rad)+.012),cy-math.cos(tx)*(np.interp(tx,ang,rad)+.012),wz-.010]); fw=np.array([math.sin(tx),-math.cos(tx),0]); sd_=np.array([math.cos(tx),math.sin(tx),0]) # the knot
    b0=len(P); NR,NS=6,10
    for j in range(NR+1):
        for i in range(NS+1): a_,b_=math.pi*j/NR,2*math.pi*i/NS; q=kt+sd_*math.cos(b_)*math.sin(a_)*.026+fw*(math.sin(b_)*math.sin(a_)*.017+.004)+np.array([0,0,1])*math.cos(a_)*.028; P.append(tuple(q))
    for j in range(NR):
        for i in range(NS): f=[b0+j*(NS+1)+i,b0+(j+1)*(NS+1)+i,b0+(j+1)*(NS+1)+i+1,b0+j*(NS+1)+i+1]; F.append(f); U.append([(((c-b0)%(NS+1))/NS*.12+.98,((c-b0)//(NS+1))/NR*.08) for c in f])
    for e_,(dx,ln,tw) in enumerate(((-.010,.36,.6),(.014,.27,-.5))): # hanging ends
        b0=len(P); n_=12
        for j in range(n_+1):
            s=j/n_*ln; c_=kt+sd_*(dx+dx*2.2*s/ln+.006*math.sin(s*20+e_))+np.array([0,0,-.012-s]); hs=[T.ray_cast(V(c_+sd_*q+fw*.3),V(-fw),.6)[3] for q in(-.026,-.013,0,.013,.026)]; hs=[q for q in hs if q is not None]; base=c_*1.0
            if hs: base=c_+fw*(.3-min(hs)+.012+.010*math.exp(-s*20)+.006*e_)
            q_=sd_*math.cos(tw*s*3)+fw*math.sin(tw*s*3)*.5
            for i in range(4): w_=(i/3-.5)*(.046+.008*s/ln); P.append(tuple(base+q_*w_+fw*.004*(1-abs(i/3-.5)*2)))
        for j in range(n_):
            for i in range(3): f=[b0+j*4+i,b0+j*4+i+1,b0+(j+1)*4+i+1,b0+(j+1)*4+i][::-1]; F.append(f); U.append([(1.14+e_*.40+((c-b0)//4)/n_*ln,((c-b0)%4)/3*.05) for c in f])
    Pq=np.array(P); 
    for i,f in enumerate(F):
        c=Pq[f]; n_=np.cross(c[2]-c[0],c[3]-c[1]); m_=c.mean(0); o_=kt if 6*NA<=i<6*NA+NR*NS else np.array([0,cy,m_[2]]); 
        if n_.dot(m_-o_)<0: F[i]=f[::-1]; U[i]=U[i][::-1]
    be=G.mesh('Belt',P,F,U); Pb=np.array(P,np.float32); W=np.zeros((len(P),len(BN)),np.float32); W[:,ix('LowerBack')]=.55; W[:,ix('Hips')]=.45; dn=Pb[:,2]<wz-.05; KR=KDTree(len(Pr)); [KR.insert(p,i) for i,p in enumerate(Pr)]; KR.balance(); Wr=pieces[0]['W']; f=np.clip((wz-.04-Pb[:,2])/.1,0,1)[:,None]; W=W*(1-f)+np.array([Wr[KR.find(p)[1]] for p in Pb])*f; piece(be,2,W,0,top_y)
say('pieces',[(p['o'].name,len(p['o'].data.vertices)) for p in pieces])
if 'Mantle' in parts:
    T=bvh(mn)
    for p in pieces:
        if p['part']==2: o=p['o']; Pb,Nb=getco(o),getno(o); cv=np.array([T.ray_cast(V(Pb[i]-Nb[i]*.02),V(Nb[i]),.16)[0] is not None for i in range(len(Pb))],np.float32)*(Pb[:,1]>M_['neck_y'] if M_['neck_y']>0 else Pb[:,1]>.0); p['cov']=relax(cv[:,None],edges(o),.5,3)[:,0]*(cv>0); say('belt under the mantle',int(cv.sum()),len(cv))
if S.get('armor'): exec(open(os.path.dirname(os.path.abspath(G.__file__))+'/armor.py').read())
occ=bvh(coll,*[p['o'] for p in pieces])
CREASE={}
def creases(size):
    """linen that has been worn and sat in: long soft folds with small sharp ones across them. Height in metres on the pattern."""
    if size in CREASE: return CREASE[size]
    g=np.random.default_rng(sum(map(ord,name))+7); px=ATLAS/size; fx,fy=np.meshgrid(np.fft.fftfreq(size,px),np.fft.fftfreq(size,px)); tot=np.zeros((size,size))
    def band(l0,l1,st,rot): # noise with wavelengths between l0 and l1 metres, st times longer along the grain
        c,s_=math.cos(rot),math.sin(rot); a=fx*c+fy*s_; b_=(-fx*s_+fy*c)*st; f=np.hypot(a,b_); k=np.exp(-((np.log(f+1e-6)-math.log(1/math.sqrt(l0*l1)))/(.5*math.log(l1/l0)+.15))**2); q=np.fft.ifft2(np.fft.fft2(g.standard_normal((size,size)))*k).real; return q/q.std()
    rg=lambda a:-np.sqrt(a*a+.10); big=band(.10,.22,4.5,0); mid=rg(band(.07,.15,4.,.22)); mi2=rg(band(.07,.14,3.6,-.32)); fine=rg(band(.03,.06,2.5,.9)); w1=G.sm(.1,1.6,band(.22,.45,1.4,0)); w2=G.sm(.1,1.6,band(.22,.45,1.4,0)); w3=G.sm(.4,1.8,band(.12,.3,1,0)) # creases gather in places and leave others smooth
    tot=.0026*big+.0030*mid*w1+.0026*mi2*w2+.0008*fine*w3; CREASE[size]=tot; return tot
def finish(o,uvh,size):
    px=ATLAS/size; h=creases(size)*S.get('crease',1.); E={tuple(sorted(k)) for k in rim(o).tolist()}; L=[]; me=o.data
    for p_ in me.polygons:
        li=list(p_.loop_indices); vi=list(p_.vertices)
        for a in range(len(li)):
            b_=(a+1)%len(li)
            if tuple(sorted((vi[a],vi[b_]))) in E: L.append((uvh[li[a]],uvh[li[b_]]))
    D=np.full((size,size),.05); w=int(.022/px)+2
    for a,b_ in L:
        n_=max(2,int(np.linalg.norm(b_-a)*size/1.0)+1)
        for t in np.linspace(0,1,n_): # distance to the hem, in metres
            c=(a+(b_-a)*t)*size; x0,y0=int(c[0]),int(c[1]); X=np.arange(max(0,x0-w),min(size,x0+w+1)); Y=np.arange(max(0,y0-w),min(size,y0+w+1)); d=np.hypot(X+.5-c[0],(Y+.5-c[1])[:,None])*px; D[Y[0]:Y[-1]+1,X[0]:X[-1]+1]=np.minimum(D[Y[0]:Y[-1]+1,X[0]:X[-1]+1],d)
    hw=.013; hem_=.0022*(1-G.sm(hw,hw+.005,D)); h=h+hem_; gy,gx=np.gradient(h,px); lap=(np.roll(h,2,0)+np.roll(h,-2,0)+np.roll(h,2,1)+np.roll(h,-2,1)-4*h)/(2*px)**2; sh=np.clip(1-np.clip(lap,0,30)*.006,.72,1)*(1-.42*np.exp(-((D-hw-.004)/.0035)**2)); return gx,gy,sh
def build(scale,size,lodname):
    """all cloth as one mesh in the rest pose, plus its picture of folds"""
    img=np.zeros((size,size,3),np.float32); img[...,:2]=.5; img[...,2]=1; allm=[]
    for p in pieces:
        o=p['o']; hiP,hiN=getco(o),getno(o); vt,lt=tris(o); uvh=(luv(o)+np.array(p['off']))/ATLAS
        if p['ao'] is None: p['ao']=relax(occl(hiP,hiN,occ)[:,None],edges(o),.4,1)[:,0]; p['ao']=.45+.55*p['ao'] if p['part']==2 else p['ao']
        n_t=len(vt); want=p['lod']*scale if p['lod'] else (n_t if scale>.5 else n_t*.45)
        lo=o.copy(); lo.data=o.data.copy(); bpy.context.collection.objects.link(lo); [lo.modifiers.remove(x) for x in list(lo.modifiers)]
        if p['part'] in(0,1): e_=np.unique(rim(o)); g=lo.vertex_groups.new(name='keep'); g.add(list(range(len(hiP))),1.,'REPLACE'); g.add([int(i) for i in e_],.12 if scale>.5 else .5,'REPLACE')
        md=lo.modifiers.new('d','DECIMATE'); md.ratio=min(1,want/n_t); md.use_collapse_triangulate=True; md.vertex_group='keep' if p['part'] in(0,1) else ''; me=bpy.data.meshes.new_from_object(lo.evaluated_get(bpy.context.evaluated_depsgraph_get())); lo.modifiers.clear(); lo.data=me
        for f in me.polygons: f.use_smooth=True
        me.update(); lP,lN=getco(lo),getno(lo); lvt,llt=tris(lo); luvs=(luv(lo)+np.array(p['off']))/ATLAS
        # normals of the light mesh: those of the drape at the same place on the pattern, softened
        K2=KDTree(len(uvh)); lv=np.empty(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',lv); [K2.insert((*u,0),i) for i,u in enumerate(uvh)]; K2.balance(); llv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',llv); first=np.full(len(lP),-1); first[llv[::-1]]=np.arange(len(llv))[::-1]
        W=np.zeros((len(lP),len(BN)),np.float32); sN=relax(hiN,edges(o),.5,6); nN=lN.copy()
        for i in range(len(lP)):
            h=K2.find_n((*luvs[first[i]],0),4); w=np.array([1/(x[2]*ATLAS+.002) for x in h]); w/=w.sum(); id_=lv[[x[1] for x in h]]; W[i]=(p['W'][id_]*w[:,None]).sum(0); nN[i]=(sN[id_]*w[:,None]).sum(0)
        nN/=np.linalg.norm(nN,axis=1,keepdims=True)+1e-9
        if p['part']!=3 or 1:
            buf=np.zeros((size,size,4),np.float32); wt=np.full((size,size),-9.,np.float32); raster(uvh[lt]*size,np.concatenate([hiN[vt],p['ao'][vt][...,None]],2),size,size,buf,wt); m1=wt>-1
            e1=lP[lvt[:,1]]-lP[lvt[:,0]]; e2=lP[lvt[:,2]]-lP[lvt[:,0]]; d1=luvs[llt[:,1]]-luvs[llt[:,0]]; d2=luvs[llt[:,2]]-luvs[llt[:,0]]; det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]); ok=abs(det)>1e-12; det=np.where(ok,det,1)
            q0,q1=e1,e2; N3=nN[lvt]; q1p=np.cross(q1[:,None],N3); q0p=np.cross(N3,q0[:,None]); s_=np.sign(det)[:,None,None]; Tg=(q1p*d1[:,0][:,None,None]+q0p*d2[:,0][:,None,None])*s_; Bt=(q1p*d1[:,1][:,None,None]+q0p*d2[:,1][:,None,None])*s_; L_=np.sqrt(np.maximum((Tg**2).sum(2),(Bt**2).sum(2)))[...,None]+1e-12; Tg/=L_; Bt/=L_
            b2=np.zeros((size,size,9),np.float32); w2=np.full((size,size),-9.,np.float32); raster(luvs[llt]*size,np.concatenate([Tg,Bt,N3],2),size,size,b2,w2); y,x=np.nonzero(m1&(w2>-1)); M3=b2[y,x].reshape(-1,3,3).transpose(0,2,1); M3=M3+np.eye(3)*1e-6; n=np.linalg.solve(M3,buf[y,x,:3][...,None])[...,0]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n[n[:,2]<.15]=(0,0,1)
            if p['part'] in(0,1): gx,gy,sh=finish(o,uvh,size); n[:,0]-=gx[y,x]; n[:,1]-=gy[y,x]; n/=np.linalg.norm(n,axis=1,keepdims=True); buf[y,x,3]*=sh[y,x]
            img[y,x,:2]=n[:,:2]*.5+.5; img[y,x,2]=buf[y,x,3]
        z=lP[:,2]; dirt=np.clip((.42-z)/.4,0,1)**1.5*(p['part']!=3)
        # back to the rest pose
        B4=np.sort(W,1)[:,-4][:,None]; W[W<B4]=0; W[W<.01]=0; W/=np.maximum(W.sum(1,keepdims=True),1e-6); M=np.einsum('vb,bij->vij',W,PM); Mi=np.linalg.inv(M); bP=np.einsum('vij,vj->vi',Mi[:,:3,:3],lP)+Mi[:,:3,3]; bN=np.einsum('vji,vj->vi',M[:,:3,:3],nN); bN/=np.linalg.norm(bN,axis=1,keepdims=True)+1e-9
        near_=[lv[K2.find((*luvs[first[i]],0))[1]] for i in range(len(lP))]; aov=p['ao'][near_]; cov=p['cov'][near_]*.11 if 'cov' in p else 0.; allm.append(dict(P=bP,N=bN,F=lvt,U=luvs[llt],W=W,C=np.stack([aov,np.full(len(lP),p['part']/4)+cov,dirt,np.ones(len(lP))],1))); bpy.data.objects.remove(lo)
    # spread colours past the edges of the pattern
    m=(img[...,2]<1)|(abs(img[...,0]-.5)>1e-4); K=m.astype(np.float32); C=img*K[...,None]
    for _ in range(5):
        k2=sum(np.roll(K,s,a) for a in(0,1) for s in(1,-1)); c2=sum(np.roll(C,s,a) for a in(0,1) for s in(1,-1)); u=(K<.5)&(k2>0); C[u]=c2[u]/k2[u][:,None]; K[u]=1
    img[K>.5]=C[K>.5]; return allm,img
def merge(L):
    n=0; F=[]
    for m_ in L: F.append(m_['F']+n); n+=len(m_['P'])
    ks=[k for k in L[0] if k not in('F','D')]; r={k:np.concatenate([m_[k] for m_ in L]) for k in ks}; r['F']=np.concatenate(F)
    if any('D' in m_ for m_ in L): r['D']={e:np.concatenate([m_['D'][e] if 'D' in m_ else np.zeros_like(m_['P']) for m_ in L]) for e in EXP}
    return r
# ================================================= hair: ribbons that grow from the scalp and fall
from skins import remap
rng=np.random.default_rng(sum(map(ord,name))); P0=getco(b); bt,bl=tris(b); UV0=luv(b); okb=BODY[bt].all(1); bt,bl=bt[okb],bl[okb]; bN=getno(b); fuv=UV0[bl] # (n,3,2)
headt=np.isin(np.array([BN.index(d) if d else 0 for d in DOM])[bt[:,0]],[ix(k) for k in('Head','Neck','Neck1')]); HT=bt[headt]; Hb=BVHTree.FromPolygons([tuple(p) for p in P0],[tuple(map(int,t)) for t in HT]); cover=[p['o'] for p in pieces if p['part'] in(0,1) and p['o'].name!='Veil']; Cb=bvh(*cover) if cover else None
KS=KDTree(len(scalp.data.vertices)); [KS.insert(v.co,i) for i,v in enumerate(scalp.data.vertices)]; KS.balance(); hc=np.array([0,(M_['head_front']+M_['head_back'])/2+.012,M_['head_z']+.075]); crown=np.array([0,M_['head_back']-.055,M_['head_top']])
ears=np.array([[s*M_['head_r'],hc[1]+.012,M_['head_z']+.02] for s in(-1,1)])
BZ=float(getco(brow)[:,2].mean())
def scalpw(p,n):
    """the hairline: height above the eyebrows, going round from the forehead to the nape"""
    if min(np.linalg.norm(p-e) for e in ears)<.034: return 0.
    a=abs(math.degrees(math.atan2(p[0],-(p[1]-hc[1])))); z=float(np.interp(a,[0,22,40,54,64,74,84,100,118,140,180],S.get('hairline',[.058,.061,.058,.046,.012,-.022,-.012,.010,-.045,-.080,-.088]))) if MALE else float(np.interp(a,[0,25,45,58,70,82,100,118,140,180],[.054,.054,.046,.020,-.012,-.005,.010,-.045,-.080,-.088])); return float(np.clip((p[2]-BZ-z+.004*math.sin(a*1.3))/.010+.5,0,1))
SW=np.zeros(nb,np.float32); face=np.zeros(nb,np.float32)
for i in np.unique(HT): SW[i]=scalpw(P0[i],bN[i])
def bmask(u,v):
    st=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1)); d=np.abs(v-.517); edge=np.where(u<.888,.108-(.048*(u-.845))/.043,0.); top=np.where(u<.888,st(.838,.856,u)*st(edge-.007,edge+.008,d),np.where(u<.9,np.maximum(st(edge-.007,edge+.008,d)*st(.03,.045,d),st(.8885,.893,u)),1)); lips=st(.92,1.3,np.hypot((u-.907)/.0098,d/.031)); soul=np.where((u>.914)&(u<.924)&(d>.008)&(d<.03),.45,1); return top*lips*soul*(1-st(.118,.131,d))*(1-st(.952,.972,u+d*.1))*(u>.8)*(v>.36)*(v<.67)
blen=lambda u,v:np.where((u<.9)&(abs(v-.517)<.05),.42,.24+.76*np.clip((u-.885)/.045,0,1)*(1-.45*np.clip((abs(v-.517)-.05)/.06,0,1)))
vuv=np.zeros((nb,2),np.float32); vuv[bt.ravel()]=fuv.reshape(-1,2); BM=bmask(vuv[:,0],vuv[:,1])
for i in np.unique(HT): # the beard climbs in front of the ear until it meets the hair
    e=ears[0 if P0[i,0]<0 else 1]; q=P0[i]-e; f=-q[1]; BM[i]=max(BM[i],float(G.sm(.004,.012,f)*(1-G.sm(.024,.040,f))*G.sm(-.062,-.040,q[2])*(1-G.sm(.018,.040,q[2]))*(bN[i][0]*(1 if P0[i,0]>0 else -1)>.45))) if MALE else BM[i]
BM=relax(BM[:,None],edges(b),.5,2)[:,0]
def roots(n,wv,mind,extra=None):
    """points spread evenly over the skin where weight wv is high"""
    T=HT[(wv[HT].max(1)>.25)]; a=P0[T]; ar=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)*wv[T].mean(1); ar/=ar.sum(); L=[]; K_={}; ti=rng.choice(len(T),n*30,p=ar); r=rng.random((n*30,2)); fl=r.sum(1)>1; r[fl]=1-r[fl]
    for i,(u,v) in zip(ti,r):
        w=np.array([1-u-v,u,v]); p=(P0[T[i]]*w[:,None]).sum(0); 
        if rng.random()>(wv[T[i]]*w).sum()**.7: continue
        c=tuple(np.floor(p/mind).astype(int)); 
        if any(np.linalg.norm(p-q)<mind for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) for q in K_.get((c[0]+x,c[1]+y,c[2]+z),())): continue
        K_.setdefault(c,[]).append(p); nn=(bN[T[i]]*w[:,None]).sum(0); L.append((p,nn/np.linalg.norm(nn),T[i],w)); 
        if len(L)>=n: break
    return L
CARDS=[]; norm=lambda a:a/(np.linalg.norm(a)+1e-9)
def out_of(T,p,off,r=.06):
    h=T.find_nearest(V(p),r)
    if h[0] is None: return p
    d=(V(p)-h[0]).dot(h[1]); return p if d>=off else p+np.array(h[1])*(off-d)
def grow(p,n,d,L,seg,off,grav,wave=0.,lift=.3,freq=9.,cloth=True,comb=None):
    """a strand: near the skull it follows the head in the direction it is combed; past the ears and the jaw its own weight takes over"""
    st_=L/seg/2; ph=rng.random()*6.28; C=[p-n*.002]; q=p.copy(); d=norm(d+n*lift)
    for k in range(seg*2):
        s=(k+1)/(seg*2); side=norm(np.cross(d,n)); w_=side*wave*math.cos(ph+freq*s*6.28)+n*wave*.4*math.sin(ph*1.7+freq*s*5)
        if comb is not None:
            h=Hb.find_nearest(V(q),.2); n=np.array(h[1]); hold=float(G.sm(M_['head_z']-.03,M_['head_z']+.03,q[2])); fr=float(G.sm(hc[1]+.035,hc[1]-.02,q[1])); t=comb*fr+np.array([0,0,-1.])*(1-fr); t=t-n*t.dot(n)*hold; d=norm(d*.62+norm(t)*.38+w_*.35); q=q+d*st_; o_=off*min(1,.30+s*2.6); h=Hb.find_nearest(V(q),.2); dist=(V(q)-h[0]).dot(h[1]); want=max(dist,o_) if dist<o_ else dist+(o_-dist)*hold; q=q+np.array(h[1])*(want-dist)
        else: g=grav*(.4+s); d=norm(d*(1-g)+np.array([0,0,-1.])*g+w_*.5); q=q+d*st_; q=out_of(Hb,q,off*min(1,.25+s*2.2))
        if cloth and Cb is not None: q=out_of(Cb,q,.005+off*.35,.05)
        if k%2: C.append(q.copy())
    return np.array(C)
def card(C,n0,w0,tile,col,taper=.55,vol=.6,root=None,wt=None,flat=0.,twist=.7):
    """C: centre line. The ribbon faces away from the head; its normals are rounded so light rolls over it."""
    m_=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; O=C-hc; O[:,2]*=np.where(C[:,2]<hc[2],.25,1); O/=np.linalg.norm(O,axis=1,keepdims=True)+1e-9; O=O*(1-flat)+n0*flat; S_=np.cross(T,O); S_/=np.linalg.norm(S_,axis=1,keepdims=True)+1e-9; Nc=np.cross(S_,T); s=np.linspace(0,1,m_); w=w0*(1-taper*s**1.6)*np.minimum(1,.25+np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))])/.045 if m_>7 else .55+s*3); rot=(rng.random()-.5)*twist; S2=S_*math.cos(rot)+Nc*math.sin(rot)
    P=np.concatenate([C-S2*w[:,None]/2,C+S2*w[:,None]/2]); N=Nc*(1-vol)+O*vol; N=np.concatenate([N-S_*.18,N+S_*.18]); N/=np.linalg.norm(N,axis=1,keepdims=True); u0,v0,u1,v1=tile; 
    if rng.random()<.5: u0,u1=u1,u0
    U=np.concatenate([np.stack([np.full(m_,u0),v0+(v1-v0)*s],1),np.stack([np.full(m_,u1),v0+(v1-v0)*s],1)]); F=np.array([[i,i+m_,i+m_+1] for i in range(m_-1)]+[[i,i+m_+1,i+1] for i in range(m_-1)]); CARDS.append(dict(P=P,N=N,U=U,F=F,c=np.tile(np.stack([s,np.full(m_,rng.random()),np.full(m_,col)],1),(2,1)),root=root,wt=wt,kind=KIND))
LONGT=[((i*128+4)/1024,.005,((i+1)*128-4)/1024,.99) for i in range(6)]; STRAND=[((i*128+8)/1024,.60,((i+1)*128-8)/1024,.99) for i in range(3)]; CURL=[(772/1024,(i*256+2)/1024,892/1024,(i*256+252)/1024) for i in range(2)]; WISP=[(900/1024,(i*256+2)/1024,1020/1024,(i*256+252)/1024) for i in range(2)]
STY=S.get('hairdo') or ('long' if S.get('hair')=='long01' else 'short'); HAS=not S.get('veil') and not S.get('helmet'); den=S.get('hair_n',1.)
def tucked(C): # hair stays under the veil
    global VB
    if VB is None: VB=bvh(*[q['o'] for q in pieces if q['part']==1])
    for i,q in enumerate(C):
        d=q-hc; L=np.linalg.norm(d); d=d/L; h=VB.ray_cast(V(hc+d*.05),V(d),.20)
        if h[0] is not None and h[3]+.05<L+.013: C[i]=hc+d*(h[3]+.05-.013)
    return C
VB=None
def dohair():
    global KIND; KIND='hair'
    if HAS and STY=='long':
        end=M_['neck_z']-S.get('hair_len',.1); wave=S.get('wave',.16); part_=S.get('part',.0)
        for layer,(cnt,off,w0,tl,mind) in enumerate(((int(170*den),.006,.034,(0,0,1),.0115),(int(230*den),.014,.026,(0,1,1,2),.0098),(int(190*den),.021,.019,(1,2,3,3),.0105),(int(60*den),.023,.013,(4,5),.016))):
            for p,n,t,w in roots(cnt,SW,mind):
                if float((SW[t]*w).sum())<.5: continue # lone hairs past the hairline turn into dots
                sx=1 if p[0]>part_ else -1; up=np.clip((p[2]-hc[2])/.08,0,1); cm=np.array([sx*(.30+.65*up*np.clip(1-abs(p[0]-part_)/.05,0,1)),.80,-.30-.35*(1-up)]); near_part=np.clip(1-abs(p[0]-part_)/.03,0,1); d=norm(cm-n*cm.dot(n)); arc=np.linalg.norm(p[:2]-hc[:2])*0
                path=max(0,p[2]-end)*1.12+.06*up+max(0,hc[1]+.02-p[1])*.8; L=max(.05,path*(.82+.24*rng.random())); C=grow(p,n,d,L,12 if L>.15 else 7,off*(.8+.45*rng.random())*(1-.58*up*max(.6,near_part)),.2,wave*(.6+.8*rng.random())*(.55 if layer==3 else 1),.22-.12*near_part*up,freq=S.get('freq',1.5)*(.8+.5*rng.random())*L/.3,comb=cm); rr=np.linalg.norm((C[:,:2]-hc[:2])/np.array([.92,1.10]),axis=1); far=(C[:,2]>M_['neck_z']+.01)&(C[:,1]<hc[1]+.06)
                if (far&(rr>.112+.004*layer)).any(): continue
                card(C,n,w0*(.8+.5*rng.random()),LONGT[tl[rng.integers(len(tl))]],[.25,.6,.9,1.][layer],taper=.5,wt='hair',vol=.8,twist=[.1,.2,.35,.6][layer])
    elif HAS:
        L0=S.get('hair_cm',.045)
        for layer,(cnt,off,w0,tl,mind) in enumerate(((int(300*den),.003,.020,'c',.0084),(int(360*den),.007,.0135,'c',.0078),(int(240*den),.011,.0095,'w',.0088))):
            for p,n,t,w in roots(cnt,SW,mind):
                d=p-crown; d=d+np.array([0,-.02 if p[2]>hc[2]+.03 else 0,-.02]); d=norm(d-n*d.dot(n)+rng.normal(0,.35,3)); d=norm(d-n*d.dot(n)); L=L0*(.75+.5*rng.random())*(1 if p[2]>hc[2]-.03 else .62); C=grow(p,n,d,L,3,off*(.8+.6*rng.random()),.10,S.get('wave',.4)*(.5+rng.random()),.28,freq=1.2,cloth=False); card(C,n,w0*(.8+.5*rng.random()),(CURL if tl=='c' else WISP)[rng.integers(2)],[.3,.7,1.][layer],taper=.35,wt='hair',vol=.8,twist=.4)
    if S.get('veil'): # a little hair at the brow, under the cloth
        for layer,(cnt,off,w0,mind,tl) in enumerate(((190,.002,.030,.0085,(0,1)),(200,.0045,.020,.0075,(0,1,2)),(110,.0062,.010,.009,(3,4)))):
            for p,n,t,w in roots(cnt,SW*(P0[:,1]<hc[1]-.025),mind):
                sx=1 if p[0]>0 else -1; near=np.clip(1-abs(p[0])/.03,0,1); cm=np.array([sx*(.45+.5*near),.62,-.42]); d=norm(cm-n*cm.dot(n)); C=grow(p,n,d,.11*(.8+.4*rng.random()),7,off*(.8+.4*rng.random()),.12,.03,.05+.2*near,cloth=False,comb=cm); C=tucked(C); card(C,n,w0*(.8+.4*rng.random()),LONGT[tl[rng.integers(len(tl))]],[.3,.6,1.][layer],taper=.35,wt='hair',vol=.8,twist=.12)
    BL=S.get('beard_cm',{'jesus':.019,'baptist':.075,'peter':.042,'judas':.020,'andrew':.034,'joseph':.044,'elder':.075,'shepherd':.018,'john':.004}.get(name,.02)) if MALE and name not in('boy','soldier') else 0
    if BL>.008:
        KIND='beard'; bd_=S.get('beard_n',1.)
        for layer,(cnt,w0,mind) in enumerate(((int(330*bd_),.0095,.0052),(int(330*bd_),.0070,.0050),(int(150*bd_),.0050,.007))):
            for p,n,t,w in roots(cnt,BM,mind):
                u,v=(vuv[t]*w[:,None]).sum(0); must=u<.9 and abs(v-.517)<.05; sx=1 if p[0]>0 else -1; den_=float((BM[t]*w).sum()); L=(BL*float(blen(u,v))*(.75+.55*rng.random())*(1.15 if layer==2 else 1)+.006)*(.45+.55*min(1,den_*1.25))
                cheek=not must and u<.930+.012*rng.random()
                rim=cheek and den_<.93; L*=.62 if rim else 1
                if den_<((.55 if BL<.03 else .30)+.35*rng.random() if cheek else .42) and not must: continue # the thin edge on the cheek is painted on the skin: single tufts there look like scales
                if must: d=np.array([sx*(.55+.5*min(1,abs(p[0])/.02)),-.10,-.62]); L=max(.012,min(L,.0165)); g,lf,wv=.10,.25,.10
                else: chin=np.clip((u-.925)/.02,0,1); d=np.array([sx*.10,-.12*(1-chin),-1.]); g,lf,wv=.16,.10+.22*chin,.45
                if cheek: g,lf,wv=(.30,.03,.07) if BL<.03 else (.22,.07,.20) # on the cheek the hair lies flat and runs down to the jaw
                d=norm(d-n*d.dot(n)*.9); C=grow(p,n,d,L,4 if L>.03 else 3,.0012+.0012*layer*rng.random() if cheek else .0015+.0045*[.3,.8,1.3][layer]*rng.random(),g,wv*(.5+rng.random()),lf,freq=1.1+rng.random(),cloth=True); wd=w0*(.8+.5*rng.random())*(.75 if must else .42 if rim else (.60 if BL<.03 else .95) if cheek else 1); lay=[.3,.7,1.][layer]; tl_=WISP[1] if rim else STRAND[rng.integers(3)] if cheek and BL<.03 else (CURL if not must else WISP)[rng.integers(2)]; card(C,n,wd,tl_,.6 if rim else lay,taper=.12 if cheek else .30,vol=.92 if cheek else .85,root=(t,w),wt='face')
                if cheek and not rim: j=norm(np.cross(n,[0,0,1.]))*.0042*(1 if rng.random()<.5 else -1)+np.array([0,0,-.003+.006*rng.random()]); card(np.array([out_of(Hb,q+j,.0008) for q in C]),n,wd,STRAND[rng.integers(3)] if BL<.03 else CURL[rng.integers(2)],lay,taper=.12,vol=.92,root=(t,w),wt='face') # a second, narrow tuft fills the gap beside it
        MM_=BM*(vuv[:,0]<.902)*(abs(vuv[:,1]-.517)<.045)
        for p,n,t,w in roots(int(130*bd_),MM_,.0032):
            sx=1 if p[0]>0 else -1; k=min(1,abs(p[0])/.022); d=norm(np.array([sx*(.35+.75*k),-.06,-.80+.25*k])); d=norm(d-n*d.dot(n)*.9); C=grow(p,n,d,(.0095+.008*k)*(.8+.4*rng.random()),3,.0015+.002*rng.random(),.12,.12,.22,freq=1.,cloth=False); card(C,n,.0062*(.8+.5*rng.random()),WISP[1],.55+.4*rng.random(),taper=.3,vol=.75,root=(t,w),wt='face')
    KIND='brow'; Bp=getco(brow); 
    for s in(-1,1): # eyebrows: single hairs in small groups along the brow line
        q=Bp[(Bp[:,0]*s>0)]; o_=np.argsort(abs(q[:,0])); q=q[o_]; x0,x1=abs(q[0,0]),abs(q[-1,0]); full=S.get('brow',1.)
        for i in range(int(64*full)):
            f=rng.random()**.9; x=x0+(x1-x0)*f; k=np.abs(abs(q[:,0])-x)<.0045; 
            if not k.any(): continue
            z0,z1=q[k][:,2].min(),q[k][:,2].max(); y=q[k][:,1].mean(); th=(1-.55*f); z=(z0+z1)/2+(rng.random()-.55)*(z1-z0)*.42*th; h=Hb.find_nearest(V((s*x,y,z)),.03); p=np.array(h[0]); n=np.array(h[1]); up_=np.clip(1-f*2.6,0,1); d=norm(np.array([s*(1-.55*up_),.25,.75*up_+.12-.45*f])); d=norm(d-n*d.dot(n)); L=.0095*(1-.25*f)*(.8+.4*rng.random()); C=np.array([p+d*L*t+n*(.0004+.0016*math.sin(t*3.1)) for t in(0,.5,1)]); j=HT[h[2]]; card(C,n,.0052*(1-.3*f),WISP[0 if rng.random()<.6 else 1],.8,taper=.2,vol=.2,root=(j,np.ones(3)/3),wt='face',flat=1.)
dohair(); say('ribbons',{k:sum(c['kind']==k for c in CARDS) for k in('hair','beard','brow')})
def hairmesh(keep,seg,wide):
    out=[]
    for k_,n_ in(('hair',keep),('beard',keep),('brow',1 if keep==1 else .4)):
        Cs=[c for c in CARDS if c['kind']==k_]; 
        if not Cs: continue
        idx=np.arange(len(Cs)) if n_==1 else np.sort(rng.choice(len(Cs),max(1,int(len(Cs)*n_)),replace=False))
        for i in idx:
            c=Cs[i]; P=c['P'].copy(); m_=len(P)//2
            if n_<1: P=(P-(np.concatenate([P[:m_]+P[m_:]]*2)/2))*wide+np.concatenate([P[:m_]+P[m_:]]*2)/2
            sel=np.arange(m_)
            if seg<1 and m_>4: sel=np.unique(np.linspace(0,m_-1,max(4,int(m_*seg))).round().astype(int))
            s2=np.concatenate([sel,sel+m_]); m2=len(sel); F=np.array([[j,j+m2,j+m2+1] for j in range(m2-1)]+[[j,j+m2+1,j+1] for j in range(m2-1)]); P=P[s2]; W=np.zeros((len(P),len(BN)),np.float32)
            if c['wt']=='hair': f=np.clip((M_['head_z']-.01-P[:,2])/.16,0,1); f2,f3=np.clip(f*2,0,1),np.clip(f*2-1,0,1); W[:,ix('Head')]=1-f2; W[:,ix('Neck')]=f2-f3; W[:,ix('Spine1')]=f3
            else: 
                r_=(WB[c['root'][0]]*np.array(c['root'][1])[:,None]).sum(0); W[:]=r_; 
                if k_=='beard': W[:]=0; W[:,ix('Head')]=1
            dl={e:np.zeros_like(P) for e in EXP}
            if c['root'] is not None:
                for e in EXP: dl[e][:]=(D[e][c['root'][0]]*np.array(c['root'][1])[:,None]).sum(0)
            col=c['c'][s2]; out.append(dict(P=P,N=c['N'][s2],F=F,U=c['U'][s2][F],W=W,C=np.concatenate([col,np.full((len(P),1),.5 if k_=='beard' else .75+.25*min(1,float(np.linalg.norm(np.diff((c['P'][:m_]+c['P'][m_:])/2,axis=0),axis=1).sum())/.6))],1),D=dl)) # the fourth number tells the shader: .5 is a beard, above .75 how long the ribbon is
    # lashes
    P=getco(lash); vt,lt=tris(lash); uv=luv(lash); uv=np.stack([.75+uv[:,0]*.25,.75+uv[:,1]*.25],1); W=np.zeros((len(P),len(BN)),np.float32); W[:,ix('Head')]=1; out.append(dict(P=P,N=getno(lash),F=vt,U=uv[lt],W=W,C=np.tile(np.array([.4,.3,1.,1.]),(len(P),1)),D=delta['Lashes'])); return merge(out)
# ================================================= skin, eyes, teeth
arm={s:(J(s+'Arm'),J(s+'Hand')) for s in('Left','Right')}; slv=S.get('sleeve',.93); nkz=float(nk.z)
def vis(i):
    d=DOM[i]; p=V(P0[i]); z=p.z
    if not BODY[i]: return False
    if d in('Head','Neck','Neck1') or 'Hand' in d or 'Finger' in d or 'Thumb' in d or 'Foot' in d or 'Toe' in d: return True
    if 'ForeArm' in d or (slv<.6 and 'Arm' in d): a,w=arm['Left' if 'Left' in d else 'Right']; return (p-a).dot(w-a)/(w-a).length_squared>min(slv-.22,.5)
    if 'Leg' in d: return z<max(hem,.3)+.06
    return z>nkz-.13 and abs(p.x)<.13
kb=np.array([vis(i) for i in range(nb)]); allc=bvh(coll,*[p['o'] for p in pieces])
PB=skin(P0,WB); NB=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',WB,PM)[:,:3,:3],bN); clo=bvh(*[p['o'] for p in pieces if p['part']!=3]); hid=np.zeros(nb,np.float32)
for i in np.nonzero(kb)[0]: # skin that cloth covers is left out, so it can never show through when the body bends
    if (DOM[i] in('Head','Neck1') and not (S.get('veil') and SW[i]>.4)) or any(k in DOM[i] for k in('Hand','Finger','Thumb','Foot','Toe')): continue
    h=clo.ray_cast(V(PB[i]-NB[i]*.004),V(NB[i]),.06); hid[i]=0 if h[0] is None else 1
slack=np.zeros(nb,np.float32)
if slv>=.6: # the forearm stays whole inside a wide sleeve, because the sleeve opens when the hands come together; it is drawn in a little so it cannot push through
    fa=np.array(['ForeArm' in d for d in DOM])&kb; slack[fa]=hid[fa]; hid[fa]=0
for _ in range(3): Eb=edges(b); h2=hid.copy(); np.minimum.at(h2,Eb[:,0],hid[Eb[:,1]]); np.minimum.at(h2,Eb[:,1],hid[Eb[:,0]]); hid=np.where(P0[:,2]>M_['neck_z']-.14,h2,hid) # a neckline moves: a little more skin stays under its edge
kb&=~((relax(hid[:,None],edges(b),.5,2)[:,0]>.80)&~(slack>0)); say('visible skin',int(kb.sum()))
hairT=None
if CARDS: q=merge([dict(P=c['P'],F=c['F'],N=c['N']) for c in CARDS if c['kind']!='brow'] or [dict(P=np.zeros((3,3)),F=np.array([[0,1,2]]),N=np.zeros((3,3)))]); hairT=BVHTree.FromPolygons([tuple(p) for p in q['P']],[tuple(map(int,t)) for t in q['F']])
AO=np.ones(nb,np.float32); I_=np.nonzero(kb)[0]; AO[I_]=occl(PB[I_],NB[I_],allc,.25,.003)
if hairT:
    k=[i for i in I_ if P0[i][2]>nkz-.05]; AO[k]*=.45+.55*occl(P0[k],bN[k],hairT,.06,.002)
AO=relax(AO[:,None],edges(b),.4,1)[:,0]
under_=np.zeros(nb,np.float32)
if MALE and name not in('boy','soldier'): under_=np.maximum(under_,BM*(.9 if name!='john' else .5))
under_=np.maximum(under_,SW*(.95 if HAS or S.get('veil') else .55 if not S.get('helmet') else .8)); under_=relax(under_[:,None],edges(b),.4,1)[:,0]
dust_=np.clip((.09-P0[:,2])/.09,0,1)*.7
def bow():
    """where the upper teeth stand: the middle of their bow, and for each tooth its angle, its distance and its lower and upper end"""
    P=getco(teeth); par=list(range(len(P)))
    def root(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for x,y in edges(teeth): par[root(int(x))]=root(int(y))
    rt=np.array([root(i) for i in range(len(P))]); mv=np.linalg.norm(delta['Teeth']['talk'],axis=1); one=[np.nonzero(rt==r)[0] for r in np.unique(rt)]; one=[g for g in one if len(g)<200 and mv[g].max()<1e-3] # each tooth is a piece of its own; the upper ones stay still when the jaw opens
    cy=float(np.mean([P[g,1].mean() for g in one]))+.02; T_=[]
    for g in one: x,y=P[g,0],P[g,1]-cy; T_.append((math.atan2(x.mean(),-y.mean()),np.hypot(x,y).max(),P[g,2].min(),P[g,2].max()))
    T_=np.array(sorted(T_)); T_=T_[2:-2]; return cy,T_
upper=bow()
cy_,Tu=upper; q=P0-np.array([0,cy_,0]); rr=np.hypot(q[:,0],q[:,1]); lim=np.interp(np.arctan2(q[:,0],-q[:,1]),Tu[:,0],Tu[:,1]); nr=(bN[:,0]*q[:,0]+bN[:,1]*q[:,1])/(rr+1e-9); zc=float(Tu[:,2].mean())
gullet=(np.abs(P0[:,2]-zc)<.032)&(np.abs(q[:,0])<.036)&(q[:,1]<.05)&((rr<lim+.0015)|((rr<lim+.0075)&(nr<.3))|((rr<lim+.014)&(nr<-.2))); AO[gullet]=.02; say('inside of the mouth',int((gullet&kb).sum())) # it is dark in there
sl_=relax(slack[:,None],edges(b),.6,4)[:,0]; P0=P0-bN*(sl_*.006)[:,None]; setco(b,P0)
def bodymesh(ratio):
    o=sub(kb,'B_'); [o.modifiers.remove(x) for x in list(o.modifiers)]
    if ratio<1:
        g=o.vertex_groups.new(name='keep'); q=getco(o); fz=np.clip((M_['head_z']+.12-q[:,2])/.05,0,1)*np.clip((q[:,2]-M_['head_z']+.06)/.04,0,1)*np.clip((hc[1]-.02-q[:,1])/.04,0,1); [g.add([i],float(1-.8*f),'REPLACE') for i,f in enumerate(fz)]
        md=o.modifiers.new('d','DECIMATE'); md.ratio=ratio; md.use_collapse_triangulate=True; md.vertex_group='keep'; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; me.update()
    P=getco(o); vt,lt=tris(o); uv=luv(o)[lt].astype(np.float64); uv=np.array([remap(t,'hand' if abs(c[0])>.33 and c[2]>.6 else 'foot' if c[2]<.45 else 'head') for t,c in zip(uv,P[vt].mean(1))]); K=KDTree(len(I_)); [K.insert(P0[i],int(i)) for i in I_]; K.balance(); n=len(P); N=getno(o); W=np.zeros((n,len(BN)),np.float32); C=np.ones((n,4),np.float32); dl={e:np.zeros((n,3),np.float32) for e in EXP}
    for i,p in enumerate(P):
        h=K.find_n(p,3 if ratio<1 else 1); w=np.array([1/(x[2]+1e-5) for x in h]); w/=w.sum(); id_=[x[1] for x in h]; W[i]=(WB[id_]*w[:,None]).sum(0); C[i,:3]=[(AO[id_]*w).sum(),(under_[id_]*w).sum(),(dust_[id_]*w).sum()]
        if ratio==1 or h[0][2]<1e-4: N[i]=bN[id_[0]]
        for e in EXP: dl[e][i]=(D[e][id_]*w[:,None]).sum(0)
    bpy.data.objects.remove(o); return dict(P=P,N=N,F=vt,U=uv,W=W,C=C,D=dl)
def eyemesh(teethn):
    P=getco(eyes); vt,lt=tris(eyes); uv=luv(eyes)[lt].astype(np.float64); W=np.zeros((len(P),len(BN)),np.float32); W[:,ix('Head')]=1; N=getno(eyes); U=np.zeros_like(uv)
    for i,t in enumerate(uv): c=np.array([150/512,1-363/512]) if t.mean(0)[0]<.5 else np.array([361/512,1-152/512]); U[i]=.5+(t-c)*(.40/.285)
    lid=occl(P,N,Hb,.02,.0006); C=np.stack([lid,np.zeros(len(P)),np.zeros(len(P)),np.ones(len(P))],1); out=[dict(P=P,N=N,F=vt,U=U,W=W,C=C,D=delta['Eyes'])]
    if teethn:
        # the upper row only, as one bow laid over the front of the model's own teeth; the game draws the single teeth on it
        cy,T_=upper; n_=len(T_); say('teeth',n_); mid=(T_[1:]+T_[:-1])/2; end=lambda a,b:a+(a-b)/2; K_=[end(T_[0],T_[1])]
        for k in range(n_): K_+=[T_[k],mid[k] if k<n_-1 else end(T_[-1],T_[-2])]
        NC,NR=len(K_)-1,3; Q=[];NQ=[];UQ=[]
        for r in range(NR+1):
            for k,(a,R_,lo,hi) in enumerate(K_): t=r/NR; R1=R_-(.0005 if k%2==0 else 0)-.0012*(2*t-.7)**2; Q.append([math.sin(a)*R1,cy-math.cos(a)*R1,lo+(hi+.002-lo)*t-.0045]); NQ.append([math.sin(a),-math.cos(a),.25*(1-2*t)]); UQ.append([k/NC,t])
        Q,NQ,UQ=np.array(Q),np.array(NQ),np.array(UQ); F=[]
        for r in range(NR):
            for k in range(NC): a,b_=r*(NC+1)+k,(r+1)*(NC+1)+k; F+=[[a,a+1,b_+1],[a,b_+1,b_]]
        F=np.array(F); W=np.zeros((len(Q),len(BN)),np.float32); W[:,ix('Head')]=1; out.append(dict(P=Q,N=NQ,F=F,U=UQ[F],W=W,C=np.tile(np.array([.4,1.,0.,1.]),(len(Q),1)),D={e:np.zeros_like(Q) for e in EXP}))
    return merge(out)
# ================================================= write it out
def image(n,a,cs='Non-Color'):
    h,w=a.shape[:2]; i=bpy.data.images.new(n,w,h,alpha=False); i.colorspace_settings.name=cs; i.pixels.foreach_set(np.dstack([a[...,:3],np.ones((h,w))]).astype(np.float32).clip(0,1).ravel()); i.update(); i.pack(); return i
def material(n,nm=None):
    m_=bpy.data.materials.new(n); m_.use_nodes=True; t=m_.node_tree; p=t.nodes['Principled BSDF']; v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; t.links.new(v.outputs[0],p.inputs['Base Color'])
    if nm: x=t.nodes.new('ShaderNodeTexImage'); x.image=nm; q=t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs['Color'],q.inputs['Color']); t.links.new(q.outputs[0],p.inputs['Normal'])
    return m_
def solid(n,m_,mat_):
    # corners that share a point but not a place on the picture stay one point here; the writer splits them
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,p)) for p in m_['P']],[],[tuple(map(int,f)) for f in m_['F']]); l=me.uv_layers.new(name='UVMap'); 
    if len(me.polygons)!=len(m_['F']): raise SystemExit(f'{n}: lost faces')
    l.data.foreach_set('uv',np.asarray(m_['U'],np.float32).reshape(-1)); ca=me.color_attributes.new(name='Col',type='BYTE_COLOR',domain='POINT'); c=np.asarray(m_['C'],np.float32).clip(0,1); ca.data.foreach_set('color',np.concatenate([c[:,:3],np.ones((len(c),1),np.float32)],1).ravel())
    for p in me.polygons: p.use_smooth=True
    N=m_['N']/(np.linalg.norm(m_['N'],axis=1,keepdims=True)+1e-9); me.normals_split_custom_set_from_vertices([tuple(map(float,x)) for x in N]); me.materials.append(mat_); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); W=m_['W']
    for j in np.nonzero(W.max(0)>.004)[0]:
        g=o.vertex_groups.new(name=BN[j]); 
        for i in np.nonzero(W[:,j]>.004)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    if 'D' in m_:
        o.shape_key_add(name='Basis')
        for e in EXP: k=o.shape_key_add(name=e,from_mix=False); k.data.foreach_set('co',(m_['P']+m_['D'][e]).astype(np.float32).ravel())
    o.parent=rig; md=o.modifiers.new('a','ARMATURE'); md.object=rig; return o
def export(n,parts_):
    for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); rig.hide_set(False); rig.select_set(True); [o.select_set(True) for o in parts_]; T_={o.name:len(o.data.polygons) for o in parts_}; f=f'{OUT}/{n}.glb'
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=84,export_yup=True,export_morph_normal=False,export_try_sparse_sk=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False); say('GLB',n,os.path.getsize(f),T_,sum(T_.values()))
    for o in parts_: bpy.data.objects.remove(o)
LOS=S.get('lo',name in('andrew','elder','joseph','judas','peter','shepherd','john','woman'))
for tag,sc_,size,br,hk in [('',S.get('detail',1.),S.get('fold_px',1024),S.get('body_r',.62),1)]+([('_lo',.24,512,.16,.30)] if LOS else []):
    A_,im=build(sc_,size,tag); hm=hairmesh(hk,1 if hk==1 else .5,1 if hk==1 else 1.75); parts_=[solid('Body',bodymesh(br),material('Skin')),solid('Eyes',eyemesh(260 if not tag else 0),material('Eyes')),solid('Hair',hm,material('Hair')),solid('Cloth',merge(A_),material('Cloth',image('folds',im)))]; export(name+tag,parts_)
say('done')
