"""A first-century Galilee fishing boat, about 8.2 m long: shell-first planks, light frames, stern deck, one mast."""
from setlib import *
pk=tex('weathered_planks',1.3,(1.35,1.12,.90)); pk2=tex('brown_planks_03',1.2,(1.0,.80,.62)); wd=tex('rough_wood',.8,(.8,.68,.56)); wl=tex('wool_boucle',.4,(.16,.11,.07)); ln=tex('rough_linen',.5,(.78,.70,.58)); rp=tex('rough_linen',.12,(.62,.48,.30)); wk=tex('bark_willow',.4)
L=4.1
def sec(t):   # t=-1 stern (toward -z) .. 1 bow; returns half-beam, keel height, gunwale height
    a=abs(t); w=1.14*(1-a**2.6)**.62+.03; k=-.40+.62*a**4.2; g=.52+.42*a**2.4+(.16*max(0,t)**3); return w,k,g
def hull(t,s,off):   # s=-1..1 across
    w,k,g=sec(t); a=abs(s); x=w*math.sin(a*math.pi/2)**.72; y=k+(g-k)*(1-math.cos(a*math.pi/2))**.86; n=V((x/(w+.05),-(1-a),0)); n=n.normalized() if n.length>0 else V((0,-1,0)); return (math.copysign(x+n.x*off,s),y+n.y*off,(t*L))
grid('out',lambda u,v:hull(-1+2*u,-1+2*v,.035),70,28,pk,1.,True); grid('in',lambda u,v:hull(-1+2*u,-1+2*v,0),70,28,pk,1.7)
for sd in(-1,1):
    tube('gunwale',[(lambda p:(p[0]*1.01,p[1]+.015,p[2]))(hull(t,sd,.015)) for t in np.linspace(-1,1,40)],[.045]*40,wd,8,1.5)
    for y in(.42,.68): tube('strake',[hull(t,sd*y,-.012) for t in np.linspace(-.93,.93,34)],[.014]*34,wd,5,1.2)
for t in np.linspace(-.86,.86,17): tube('frame',[hull(t,s,-.03) for s in np.linspace(-1,1,17)],[.032]*17,wk,6,1.3)
tube('stem',[(0,-.20,L*.93),(0,.25,L*1.0),(0,.95,L*1.04),(0,1.34,L*1.0)],[.07,.075,.065,.05],wd,8); tube('sternpost',[(0,-.18,-L*.93),(0,.3,-L*1.0),(0,.95,-L*1.05),(0,1.3,-L*1.12)],[.07,.075,.07,.055],wd,8)
# floor boards, benches and the stern deck
for i in range(-3,4): box('floor',(i*.205,-.17,-.1),(.19,.03,4.9-abs(i)*.5),pk2,.006,.006,cut=1,seed=i,weight=1.3)
for z in(-.75,.95,2.25): w,_,g=sec(z/L); box('thwart',(0,.20,z),(2*w*.93,.05,.30),pk2,.012,.006,cut=1,seed=z,weight=1.5)
for i in range(9): z=-3.62+i*.19; w=sec(z/L)[0]; box('deck',(0,.27,z),(2*w*.9,.04,.18),pk2,.006,.005,cut=1,seed=i,weight=1.7)
box('deckbeam',(0,.21,-2.05),(2*sec(-.5)[0]*.92,.09,.08),wd,.012)
# mast with the sail lowered along the yard
tube('mast',[(0,-.2,.55),(0,2.2,.57),(.02,4.7,.6)],[.075,.068,.045],wd,10); box('maststep',(0,-.1,.55),(.4,.12,.4),wd,.02)
YA=[(-1.9,3.10,.66),(-.9,3.28,.62),(0,3.36,.64),(.9,3.42,.62),(1.9,3.36,.66)]; tube('yard',YA,[.03,.042,.045,.042,.03],wd,8)
def sail(u,v): x=-1.75+3.5*u; y=np.interp(x,[p[0] for p in YA],[p[1] for p in YA]); a=v*2*math.pi; r=.12+.05*math.sin(u*23)+.03*math.sin(u*57+1); return (x,y-.13-.02*math.sin(u*23)+r*math.sin(a),.64+r*.8*math.cos(a))
grid('sail',sail,54,10,ln,1.)
for x in(-1.4,-.5,.5,1.4): y=np.interp(x,[p[0] for p in YA],[p[1] for p in YA]); tube('tie',[(x+.0*a,y-.12+.17*math.sin(a),.64+.15*math.cos(a)) for a in np.linspace(0,2*math.pi,11)],[.010]*11,rp,5)
for sx in(-1,1): tube('stay',[(0,4.45,.6),(sx*.62,2.4,.1),(sx*1.12,.62,-.3)],[.011]*3,rp,5); 
tube('forestay',[(0,4.5,.6),(0,2.8,2.3),(0,1.2,L*.98)],[.011]*3,rp,5)
for sx in(-1,1): tube('oar',[(sx*.5,.30,-1.9),(sx*.82,.52,.1),(sx*.98,.72,2.6)],[.026,.028,.026],wd,8); tube('steer',[(sx*1.02,1.05,-2.95),(sx*1.2,.4,-3.35),(sx*1.32,-.3,-3.7)],[.03,.032,.03],wd,8); box('blade',(sx*1.36,-.55,-3.85),(.05,.62,.24),wd,.015)
tube('coil',[(.45+(.22-.012*(k%7))*math.cos(k*.42),-.12+.0042*k,1.6+(.22-.012*(k%7))*math.sin(k*.42)) for k in range(64)],[.016]*64,rp,5,.8)
prop('wicker_basket_01',(-.45,-.15,1.75),1.05,.4,1500); prop('wicker_basket_02',(.5,-.15,-1.05),.9,.4,1500)
# the cushion at the stern (Mark 4:38)
q=bmesh.new(); bmesh.ops.create_cube(q,size=1); bmesh.ops.subdivide_edges(q,edges=q.edges[:],cuts=6,use_grid_fill=True)
for v in q.verts: p=v.co*2; e=1-max(abs(p.x),abs(p.y))**5; v.co=V((p.x*.31*(1-.05*p.y*p.y),p.y*.19*(1-.05*p.x*p.x),.075+p.z*.075*(.35+.65*e)-.02*math.exp(-6*(p.x**2+p.y**2))))+B(0,.29,-3.28)
add('cushion',q,wl,True,2.); grid('bilge',lambda u,v:(-.8+1.6*u,-.22,-2.0+4.2*v),2,2,plain('dark',(.02,.016,.012)),.2)
occluder(-.6); bake('boat',2048,max(8,SPP//2),1.05,'COLOR')
