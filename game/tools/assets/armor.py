# Part of people.py: a plain auxiliary soldier's gear over the tunic. A banded cuirass, leather strips at the hips and shoulders, a round helmet with cheek pieces.
ab=bmesh.new(); ab.from_mesh(coll.data); ab.verts.ensure_lookup_table(); Ca=getco(coll); Na=getno(coll); wz=M_['waist']; torso_=np.array([DOM[i] in('Hips','LHipJoint','RHipJoint','LowerBack','Spine','Spine1','LeftShoulder','RightShoulder','LeftArm','RightArm') if i<len(DOM) else False for i in np.nonzero(BODY)[0]])
keepv=torso_&(Ca[:,2]>wz-.075)&(abs(Ca[:,0])<M_['shoulder_x']-.012)&(Ca[:,2]<M_['neck_z']-.012); bmesh.ops.delete(ab,geom=[v for v in ab.verts if not keepv[v.index]],context='VERTS'); me=bpy.data.meshes.new('Cuirass'); ab.to_mesh(me); ab.free(); cu=bpy.data.objects.new('Cuirass',me); bpy.context.collection.objects.link(cu)
kd=KDTree(len(Ca)); [kd.insert(p,i) for i,p in enumerate(Ca)]; kd.balance(); Pc=getco(cu); Nc_=relax(np.array([Na[kd.find(p)[1]] for p in Pc]),edges(cu),.6,14); Nc_/=np.linalg.norm(Nc_,axis=1,keepdims=True)+1e-9; Pc=relax(Pc+Nc_*.030,edges(cu),.5,10); Pc+=Nc_*.006; setco(cu,Pc); outward(cu)
def cyl(P,x0): r=.16; return np.stack([x0+np.arctan2(P[:,0],-(P[:,1]-M_['chest_y']))*r+r*math.pi,P[:,2]-wz+.1],1)
def setuv(o,uv):
    me=o.data; l=me.uv_layers.new(name=robe.data.uv_layers.active.name) if not me.uv_layers else me.uv_layers[0]; lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); l.data.foreach_set('uv',uv[lv].astype(np.float32).ravel())
setuv(cu,cyl(Pc,0)); say('robe under armour',under(robe,cu,.006)); Pr=getco(robe); Wc=np.zeros((len(Pc),len(BN)),np.float32); k=G.sm(wz-.02,M_['chest_y']*0+M_['shoulder_z']-.12,Pc[:,2]); Wc[:,ix('LowerBack')]=(1-k)*.6; Wc[:,ix('Hips')]=(1-k)*.4; Wc[:,ix('Spine1')]=k; piece(cu,3,Wc,1100,top_y)
KR=KDTree(len(Pr)); [KR.insert(p,i) for i,p in enumerate(Pr)]; KR.balance(); Wr=pieces[0]['W']; P=[];F=[];U=[];Wp=[]; Tr=bvh(robe); cy=float(Pc[abs(Pc[:,2]-wz)<.03][:,1].mean())
def strip(p0,down,out,ln,wd,w,u0): # one leather strip hanging from p0
    b0=len(P); sd=np.cross(down,out); n_=5
    for j in range(n_+1):
        c=p0+down*ln*j/n_; h=Tr.ray_cast(V(c+out*.25),V(-out),.5); c=np.array(h[0])+out*.012 if h[0] is not None and j else c
        for i in range(3): P.append(tuple(c+sd*wd*(i/2-.5)+out*.003*(1-abs(i-1)))); U.append((u0+i*.02,ln*j/n_)); Wp.append(w if w is not None else Wr[KR.find(P[-1])[1]])
    for j in range(n_):
        for i in range(2): a_=b0+j*3+i; F.append([a_,a_+3,a_+4,a_+1])
T=bvh(cu); n_=22
for i in range(n_):
    t=2*math.pi*i/n_; d=np.array([math.sin(t),-math.cos(t),0]); h=T.ray_cast(V((0,cy,wz-.055))+V(d)*.6,V(-d),.6); r=np.array(h[0]) if h[0] is not None else np.array([0,cy,wz-.055])+d*.17; strip(r+d*.002,np.array([0,0,-1.]),d,.21+.01*math.sin(i*2.3),.040,None,1.1+i*.045)
for s,sg in(('Left',1),('Right',-1)):
    a0=np.array(PM[ix(s+'Arm')]@np.array([*J(s+'Arm'),1]))[:3]; dn=np.array(PM[ix(s+'Arm')]@np.array([*J(s+'ForeArm'),1]))[:3]-a0; dn/=np.linalg.norm(dn); w=np.zeros(len(BN),np.float32); w[ix(s+'Arm')]=.75; w[ix(s+'Shoulder')]=.25
    for i in range(7):
        t=math.pi*(i/6-.5); o_=np.array([sg*math.cos(t)*.9,math.sin(t),.35*math.cos(t)]); o_-=dn*o_.dot(dn); o_/=np.linalg.norm(o_); strip(a0+o_*.075-dn*.03,dn,o_,.15,.036,w,2.1+i*.045+(.4 if sg<0 else 0))
st=G.mesh('Straps',P,F,[[U[i] for i in f] for f in F]); outward(st); piece(st,2,np.array(Wp,np.float32),0,top_y+.55)
# helmet
c=np.array([0,(M_['head_front']+M_['head_back'])/2,M_['head_z']+.085]); rx=M_['head_r']+.014; ry=(M_['head_back']-M_['head_front'])/2+.014; rz=M_['head_top']-c[2]+.018; NA,NR=36,12; P=[];F=[];U=[]
BZ_=float(getco(brow)[:,2].mean())+.020
for i in range(NA+1):
    t=2*math.pi*i/NA; back=G.sm(.2,.9,-math.cos(t)); zend=(1-back)*BZ_+back*(M_['head_z']-.015)
    for j in range(NR+3):
        f=j/NR
        if j<=NR: a_=f*math.pi/2; z=c[2]+rz*math.cos(a_) if f<1 else c[2]; r=math.sin(a_); z=max(z,zend) if f>.6 else z; e=0
        else: z=zend-(j-NR-1)*.006; r=1+(.05+.30*back)*(j-NR-1)+.02; e=1
        if j==NR: z=zend+.004
        P.append((c[0]+math.sin(t)*rx*r,c[1]-math.cos(t)*ry*r,float(z))); U.append((i/NA*.6,j/(NR+2)*.3+0))
for i in range(NA):
    for j in range(NR+2): a_=i*(NR+3)+j; F.append([a_,a_+1,a_+NR+4,a_+NR+3])
b0=len(P)
for s in(-1,1): # cheek pieces
    b0=len(P)
    for j in range(6):
        for i in range(4):
            q=np.array([s*(rx-.002-.012*(j/5)**1.5-.010*(i/3)**2),c[1]-.012-i*.016+.010*(j/5)*(1 if i==0 else 0)-.006*j/5*(i==3)-.012*(j/5),BZ_-.012-j*.0185]); h=Hb.find_nearest(V(q),.1) if 'Hb' in globals() else (None,); P.append(tuple(q)); U.append((.7+i*.02+(.12 if s>0 else 0),j*.02))
    for j in range(5):
        for i in range(3): a_=b0+j*4+i; F.append([a_,a_+1,a_+5,a_+4])
he=G.mesh('Helmet',P,F,[[U[i] for i in f] for f in F]); Ph=getco(he); Nh=getno(he)
if ((Ph-c)*Nh).sum()<0: he.data.flip_normals(); he.data.update()
W=np.zeros((len(P),len(BN)),np.float32); W[:,ix('Head')]=1; piece(he,3,W,0,top_y,1.3)
