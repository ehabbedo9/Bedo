"""Clothes made the way cloth is: cut flat, put on a body with its arms out, then left to fall while the arms come down.
Every mesh keeps its flat pattern as UV (in metres), so weave, creases and shadow can be drawn on the pattern itself."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector as V, noise

def getco(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(o,a): o.data.vertices.foreach_set('co',np.asarray(a,np.float32).ravel()); o.data.update()
def getno(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def ev(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); e.to_mesh_clear(); return a.reshape(-1,3)
def mesh(name,P,F,UV,uvn='UVMap'):
    """UV: one per face corner, same nesting as F."""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in P],[],F); me.validate(); l=me.uv_layers.new(name=uvn); l.data.foreach_set('uv',np.array([c for f in UV for c in f],np.float32).ravel())
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
sm=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

def tunic(m,h=.0165,hem=.07,sleeve=.93,width=.29,flare=.13,wide=.10,neck=.078,drop=45):
    """m: body measures with the arms held straight out. Two T-shaped panels joined at the sides, shoulders and under the sleeves; the sleeves are set `drop` degrees down."""
    kx=min(1.05,m['shoulder_x']/.198*.5+.5); width*=kx; wide*=kx; zs,xs,zn,yc=m['shoulder_z'],m['shoulder_x'],m['neck_z'],m['chest_y']; xe=xs+(m['hand_x']-xs)*sleeve; top=lambda x: np.where(x<xs,zn-.012+(zs+.072-zn+.012)*np.clip((x-.06)/(xs-.06),0,1),zs+.072-.012*np.clip((x-xs)/(xe-xs),0,1))
    zp=zs-wide-.035; nz=max(4,round((zp-hem)/h)); nb=max(6,round((zs+.06-zp)/h)); n=round(width/h); k=round((xe-width)/h)
    Z=lambda j,x: hem+(zp-hem)*j/nz if j<=nz else zp+(float(top(np.float32(x)))-zp)*(j-nz)/nb
    W=lambda j: width+flare*sm(.0,1.,1-j/nz)**1 if j<=nz else width
    ids={}; P=[]; Q=[]; J=nz+nb
    def d(x,j): # half thickness of the garment at this place
        ax=abs(x)
        if j<=nz: w=W(j); dep=.185*kx+.05*(1-j/nz); return dep*math.sqrt(max(0,1-(ax/w)**2.6))
        t=(j-nz)/nb; a=max(0,1-(ax/(width+.02))**4) if ax<width+.02 else 0; tor=.185*kx*a**.5*math.sqrt(max(0,1-max(0,(t-.35)/.65)**2)); sl=.082*kx*math.sqrt(max(0,1-(2*t-1)**2)); return max(tor,sl if ax>xs*.7 else 0)
    def node(side,i,j): # i: column, 0 in the middle
        w=W(j); x=(i/n)*w if abs(i)<=n else math.copysign(width+(abs(i)-n)/k*(xe-width),i); hole=j==J and abs(x)<neck
        edge=(j<=nz and abs(i)==n) or (j==nz and abs(i)>=n) or (j==J and not hole); key=(0 if edge else side,i,j)
        if key not in ids:
            z=Z(j,abs(x)); y=yc+side*d(x,j)
            if j>J-6 and abs(x)<neck+.05: # neck opening: deeper in front
                e=(j-(J-6))/6*max(0,1-(max(0,abs(x)-neck*.4)/(neck*.6+.05))); y=yc+(side*(.085 if side<0 else .07)+m['neck_y']-yc)*e+side*d(x,j)*(1-e); z-=(.055 if side<0 else .008)*e
            ids[key]=len(P); Q.append((x,z)); a=math.radians(drop)*float(sm(xs-.07,xs+.07,abs(x)))*(1 if j>nz-6 else 0); dx,dz=abs(x)-xs,z-zs; P.append((math.copysign(xs+dx*math.cos(a)+dz*math.sin(a),x) if a else x,y,zs-dx*math.sin(a)+dz*math.cos(a) if a else z))
        return ids[key]
    F=[];U=[]; so=xe+.03
    for side in(-1,1):
        for j in range(J):
            r=n if j<nz else n+k
            for i in range(-r,r):
                a=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; f=[node(side,*c) for c in a]; uv=[]
                for c in a: w=W(c[1]); x=(c[0]/n)*w if abs(c[0])<=n else math.copysign(width+(abs(c[0])-n)/k*(xe-width),c[0]); uv.append(((x+so)+(0 if side<0 else 2*so),Z(c[1],abs(x))))
                if side>0: f=f[::-1]; uv=uv[::-1]
                if len(set(f))==4: F.append(f);U.append(uv)
    # belt line: rows near the waist gather; tag for weights
    o=mesh('Robe',P,F,U); info=dict(flat=np.array(Q,np.float32),uvw=4*so,uvh=max(q[1] for q in Q)+.02); return o,np.array(P,np.float32),info

def cape(m,h=.018,length=1.12,open_=128,seed=1,pleat=.02,neck=(.088,.085),out=(.335,.225),drop=.02):
    """A rectangle of wool laid over the shoulders."""
    zn,yn=m['neck_z'],m['neck_y']; rng=np.random.default_rng(seed); ph=rng.random(6)*6.28; TH=math.radians(open_); nu=round(2*TH*.36/h); nv=round(length/h); P=[];F=[];U=[]; W=2.3
    for j in range(nv+1):
        s=j/nv*length
        for i in range(nu+1):
            u=i/nu*2-1; th=u*TH; c,sn=math.cos(th),math.sin(th); a=np.array([sn*neck[0],c*neck[1]]); b=np.array([sn*out[0],c*out[1]]); l=float(np.linalg.norm(b-a)); slope=.42; ls=l*math.sqrt(1+slope*slope)
            t=min(1,s/ls); r=t-max(0,(t-.75))*.12; q=a+(b-a)*r; z=zn+.022-drop*max(0,-c)-slope*l*r-max(0,s-ls)*.985; A=pleat*sm(0,.5,s)*(math.sin(th*15+ph[0])+.6*math.sin(th*23+ph[1]+s*2)+.4*math.sin(th*8+ph[2])); q=q*(1+A/.3)+np.array([0,yn+.01]); k=1+.10*max(0,s-ls); P.append((q[0]*k,(q[1]-yn)*k+yn,max(z,.05)))
    for j in range(nv):
        for i in range(nu): F.append([j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1]); U.append([((c%(nu+1))/nu*W,(1-(c//(nu+1))/nv)*length) for c in F[-1]])
    o=mesh('Mantle',P,F,U); uu=np.array([(i%(nu+1))/nu*2-1 for i in range(len(P))]); vv=np.array([(i//(nu+1))/nv for i in range(len(P))]); return o,np.array(P,np.float32),dict(u=uu,v=vv,uvw=W,uvh=length)

def veil(m,h=.0125,half=.46,length=.86,front=.02,brow=.0):
    """A square of cloth laid over the head; its middle stays put, the rest falls on the shoulders."""
    top,fy,by,hr,zh=m['head_top'],m['head_front'],m['head_back'],m['head_r']+.010,m['head_z']; nu=round(2*half/h); nv=round(length/h); P=[];F=[];U=[]; yc=(fy+by)/2; ry=(by-fy)/2+.010; rz=top-zh-.095+.012; cz=zh+.095
    for j in range(nv+1):
        v=j/nv*length
        for i in range(nu+1):
            s=(i/nu*2-1)*half; a=v/((rz+ry)/2)-.62+brow; # angle from the brow backwards over the crown
            if a<1.75: y0=yc-math.cos(a+.0)*ry if a<0 else yc+math.sin(a)*ry*1.0; y0=yc+math.sin(a-.0)*ry; z0=cz+math.cos(a)*rz; n_=(math.sin(a),math.cos(a))
            else: e=(a-1.75)*(rz+ry)/2; f=max(0,e-.05); y0=yc+math.sin(1.75)*ry+min(e,.05)*.2+f*.78; z0=cz+math.cos(1.75)*rz-min(e,.05)-f*.6; n_=(1,0)
            b=min(abs(s)/hr,1.45); r_=max(0,abs(s)-hr*1.45); x=math.copysign(hr*math.sin(b),s) if s else 0; dn=1-math.cos(b)
            # the side goes down from the crown line towards the ear
            zz=z0-dn*(z0-(zh+.03))*.92-r_*.5; yy=y0+(yc-y0)*dn*.55; x+=math.copysign(r_*.86,s) if s else 0; P.append((x,yy,zz))
    for j in range(nv):
        for i in range(nu): F.append([j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1]); U.append([((c%(nu+1))/nu*half*2,(1-(c//(nu+1))/nv)*length) for c in F[-1]])
    o=mesh('Veil',P,F,U); s=np.array([((i%(nu+1))/nu*2-1)*half for i in range(len(P))]); v=np.array([(i//(nu+1))/nv*length for i in range(len(P))]); return o,np.array(P,np.float32),dict(s=s,v=v,uvw=2*half,uvh=length)

def sim(o,frames,mass=.28,bend=.6,tens=18,shrink=None,pin=None,selfc=True,quality=6,dist=.005,damp=2.5,pose=None,goal=1.0,fr=14,sfr=2):
    g=None; md=o.modifiers.new('cl','CLOTH'); s=md.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tens; s.shear_stiffness=tens*.35; s.bending_stiffness=bend; s.bending_damping=.5; s.tension_damping=s.compression_damping=6; s.air_damping=damp
    if shrink is not None:
        g=o.vertex_groups.new(name='shr'); [g.add([int(i)],float(w),'REPLACE') for i,w in enumerate(shrink[0]) if w>0]; s.vertex_group_shrink='shr'; s.shrink_min=0; s.shrink_max=shrink[1]
    if pin is not None:
        p=o.vertex_groups.new(name='pin'); [p.add([int(i)],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]; s.vertex_group_mass='pin'; s.pin_stiffness=goal
    c=md.collision_settings; c.collision_quality=5; c.distance_min=dist; c.use_self_collision=selfc; c.self_distance_min=.004; c.self_friction=sfr; c.friction=fr; md.point_cache.frame_start=1; md.point_cache.frame_end=frames; sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames
    for f in range(1,frames+1):
        if pose: pose(f)
        sc.frame_set(f)
    a=ev(o); o.modifiers.remove(md)
    for n in('shr','pin'):
        if n in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups[n])
    return a
def collider(o,outer=.004,fr=12):
    c=o.modifiers.new('co','COLLISION'); o.collision.thickness_outer=outer; o.collision.thickness_inner=.02; o.collision.cloth_friction=fr; o.collision.use_culling=False; return o
