"""Bethlehem: a limestone cave used as a stable, a stone manger, one oil lamp."""
from setlib import *
rk=tex('rock_boulder_dry',3.0,(.86,.72,.54)); fl=tex('rock_ground_02',1.8,(1.2,.98,.74)); straw=tex('thatch_roof_angled',.9,(.80,.58,.25)); wd=tex('weathered_planks',1.1,(.85,.72,.6)); bark=tex('bark_brown_02',.6); clay=tex('clay_plaster',.6,(1.25,.72,.48)); st=tex('rock_boulder_dry',1.4,(.92,.84,.70)); ln=tex('rough_linen',.35,(.92,.86,.74)); wl=tex('wool_boucle',.4,(.13,.085,.05)); rng=np.random.default_rng(3)
def cave(u,v):      # u around from the right side of the mouth, over the back, to the left; v from floor to crown
    a=-.18*math.pi+u*1.36*math.pi; h=v; r=1-.0*h; w=math.cos(h*math.pi/2)**.62; X=3.5*math.cos(a)*w; Z=-.4-3.1*math.sin(a)*w; Y=2.75*math.sin(h*math.pi/2)**.9
    n=.34*fbm((X*.55,Y*.7,Z*.55),4)+.09*fbm((X*2.3,Y*2.3,Z*2.3),3); d=V((X,Y*.6,Z+.4)); d=d.normalized() if d.length>1e-6 else V((0,1,0)); k=min(1,v*6+.25); return (X-d.x*n*k,max(-.05,Y-d.y*n*k),Z-d.z*n*k)
grid('cave',cave,96,44,rk,1.)
grid('floor',lambda u,v:(-4+8*u,.035*fbm((u*6,v*6,1),4)+.10*max(0,((u-.5)*2)**4),3.2-7.2*v),54,48,fl,1.1)
grid('strawbed',lambda u,v:(-1.7+3.3*u,.055*math.sin(math.pi*u)**.5*math.sin(math.pi*v)**.5+.03*fbm((u*9,v*9,4))-.012,-2.6+2.7*v),44,38,straw,1.5)
# loose straw
q=bmesh.new()
def strand(x,y,z,l,a,e,r=.0025):
    d=V((math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e))); s=V((-math.sin(a),0,math.cos(a)))*r; p=V((x,y,z)); m=p+d*l*.5+V((0,.012,0)); t=p+d*l; vs=[q.verts.new(B(*k)) for k in(p-s,p+s,m+s,m-s,t)]; q.faces.new(vs[:4]); q.faces.new((vs[3],vs[2],vs[4]))
for _ in range(950): x,z=rng.normal(0,.75),-1.35+rng.normal(0,.62); strand(x,.045+rng.random()*.03,z,.1+rng.random()*.2,rng.random()*6.28,rng.normal(.06,.13))
MX,MZ,MY=0.,-1.55,.50
for _ in range(620): x,z=MX+rng.uniform(-.4,.4),MZ+rng.uniform(-.19,.19); strand(x,MY-.02+rng.random()*.05,z,.09+rng.random()*.17,rng.random()*6.28,rng.normal(.18,.3))
for _ in range(150): sx=rng.choice([-1,1]); strand(MX+rng.uniform(-.42,.42),MY+.02,MZ+sx*.20,.12+rng.random()*.14,sx*math.pi/2+rng.normal(0,.5),-rng.random()*.9)
add('straws',q,straw,False,2.2)
# manger: a block of limestone with a hollow
def trough(u,v):
    a=u*2*math.pi; cs,sn=math.cos(a),math.sin(a); k=(abs(cs)**5+abs(sn)**5)**(-1/5); prof=[(.0,.50,0),(.12,.50,.02),(.30,.50,.2),(.44,.50,.44),(.5,.49,.5),(.62,.455,.51),(.72,.41,.49),(.80,.38,.37),(1.,.0,.36)]
    vs=[p[0] for p in prof]; r=np.interp(v,vs,[p[1] for p in prof]); y=np.interp(v,vs,[p[2] for p in prof]); n=.018*fbm((cs*k*3,y*5,sn*k*3)); return (MX+cs*k*(r*1.08+n),y+n*.6,MZ+sn*k*(r*.56+n))
grid('manger',trough,72,34,st,1.8)
grid('mstraw',lambda u,v:(MX+(-.43+.86*u),MY-.045+.05*math.sin(math.pi*u)*math.sin(math.pi*v)+.02*fbm((u*7,v*5,2)),MZ-.22+.44*v),22,14,straw,2.4)
grid('cloth',lambda u,v:((lambda s,x:(MX+x,MY+.022-(max(0,abs(s)-.2)*.9)+.008*fbm((x*7,s*7,5)),MZ+max(-.225,min(.255,s))+.02*math.copysign(max(0,abs(s)-.24),s)))((v-.5)*.74,-.27+.56*u)),30,30,ln,2.2)
# timber pen, lamp ledge, jars, feed basket, saddle blanket
for x,z in((1.55,-2.5),(2.35,-1.35),(2.6,-.1)): tube('post',[(x,-.05,z),(x+.03,.6,z+.02),(x-.01,1.25,z)],[.055,.05,.045],bark,9)
for y in(.45,.95): tube('rail',[(1.45,y,-2.62),(1.98,y+.03,-1.9),(2.42,y,-1.28),(2.62,y+.02,-.0)],[.035]*4,bark,8)
box('ledge',(-1.75,.98,-2.42),(.62,.09,.42),rk,.03,.03,cut=2,rot=.35)
lathe('lamp',(-1.62,1.03,-2.34),[(0,0),(.05,0),(.075,.025),(.06,.045),(.02,.05),(0,.04)],clay,16,2.4,1.25); lamp((-1.55,1.17,-2.24),38,r=.03)
box('stool',(-1.05,.40,.35),(.36,.05,.3),wd,.01); 
for sx in(-1,1):
    for sz in(-1,1): tube('leg',[(-1.05+sx*.13,.38,.35+sz*.1),(-1.05+sx*.17,0,.35+sz*.13)],[.018,.016],bark,7)
lathe('lamp2',(-1.05,.43,.35),[(0,0),(.05,0),(.075,.025),(.06,.045),(.02,.05),(0,.04)],clay,16,2.4,1.25); lamp((-1.0,.56,.32),17,r=.025)
jar(-2.25,0,-1.5,1.35); jar(-2.5,0,-1.15,1.0); prop('wicker_basket_01',(1.35,.02,-2.75),1.1,.4,1700,1.2); prop('wooden_bucket_01',(-2.1,.0,-.55),1.,.8,1500,1.3); prop('namaqualand_boulder_05',(2.75,-.05,.9),.6,.4,1200); prop('namaqualand_boulder_05',(-2.7,-.05,.75),.55,2.,1200)
grid('blanket',lambda u,v:(1.62+.62*u,(.99 if abs(v-.5)<.06 else .97-abs(v-.5)*1.0)+.01*fbm((u*5,v*5,1)),-2.02+.78*u+(v-.5)*.16),12,20,wl,1.6)
area((.3,2.0,3.6),(0,.4,-1.5),2.0,30,(.34,.5,1.)); area((-.5,2.3,-1.2),(0,.4,-1.5),1.4,11,(1.,.66,.36)); world(None,.03,(.3,.4,.8)); bake('stable',2048,SPP,2.0)
