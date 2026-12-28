from setlib import *
rng=np.random.default_rng(4); pl=tex('clay_plaster',2.2,(1,.93,.82)); fl=tex('monastery_stone_floor',2.6,(.95,.88,.78)); wd=tex('dark_wooden_planks',1.4,(.9,.8,.7)); wt=tex('worn_planks',1.2); st=tex('large_sandstone_blocks',2.6,(1,.93,.84)); ln=tex('rough_linen',.35,(.95,.90,.80)); wl=tex('wool_boucle',.4,(.55,.16,.12)); wl2=tex('wool_boucle',.4,(.18,.24,.34)); wl3=tex('wool_boucle',.4,(.60,.44,.24)); clay=tex('clay_plaster',.6,(.62,.32,.19)); bread=tex('clay_plaster',.35,(.86,.58,.32)); X,Zb,Zf,Hh=3.7,-3.6,3.0,3.05
grid('floor',lambda u,v:(-X+2*X*u,.008*fbm((u*9,v*9,0)),Zf+(Zb-Zf)*v),40,40,fl,1.3)
# back wall with two arched windows
def win(x,y): 
    for cx in(-1.55,1.55):
        if abs(x-cx)<.42 and 1.15<y<1.95: return True
        if y>=1.95 and (x-cx)**2+(y-1.95)**2<.42**2: return True
    return False
N1=92
def wall(name,f,nu,nv,keep=None,flip=False): return grid(name,f,nu,nv,pl,1.,flip,keep)
und=lambda a,b,s=.03: s*fbm((a*1.1,b*1.1,3.3))
wall('back',lambda u,v:(-X+2*X*u,Hh*v,Zb+und(u*7,v*3)),N1,42,lambda u,v:not win(-X+2*X*u,Hh*v),False)
wall('front',lambda u,v:(X-2*X*u,Hh*v,Zf-und(u*7+9,v*3)),40,20)
wall('left',lambda u,v:(-X+und(u*7+20,v*3),Hh*v,Zf+(Zb-Zf)*u),40,20); wall('right',lambda u,v:(X-und(u*7+31,v*3),Hh*v,Zb+(Zf-Zb)*u),40,20)
for cx in(-1.55,1.55):   # window reveals
    P=[(cx-.42,1.15)]+[(cx-.42,1.95)]+[(cx+.42*math.cos(a),1.95+.42*math.sin(a)) for a in np.linspace(math.pi,0,13)]+[(cx+.42,1.15),(cx-.42,1.15)]
    grid('rev',lambda u,v,P=P:(np.interp(u*(len(P)-1),range(len(P)),[p[0] for p in P]),np.interp(u*(len(P)-1),range(len(P)),[p[1] for p in P]),Zb+.06-.45*v),len(P)-1,2,pl)
    box('sill',(cx,1.14,Zb+.02),(1.0,.06,.2),st,.012,.01)
    for k in range(4): box('bar',(cx-.3+.2*k,1.75,Zb-.18),(.03,1.3,.03),wd,.005)
for i in range(7): box('beam',(-X+.35+i*(2*X-.7)/6,Hh-.12,(Zb+Zf)/2),(.2,.24,Zf-Zb),wd,.02,.012,seed=i)
grid('ceil',lambda u,v:(-X+2*X*u,Hh,Zb+(Zf-Zb)*v),8,8,wt,.7)
for sx in(-1,1):   # pilasters and arch line
    for z in(Zb+.16,-.6,Zf-.2): box('pil',(sx*(X-.12),1.25,z),(.34,2.5,.42),st,.02,.015,cut=2,seed=z+sx)
    box('capm',(sx*(X-.1),2.53,-.6),(.44,.12,.52),st,.02,.01)
box('step',(0,.05,Zb+.3),(2*X,.1,.55),st,.02,.01,cut=1)
# low table with a linen runner
TX,TZ,TH=1.75,-1.35,.40
box('table',(0,TH-.03,TZ),(2*TX,.06,.86),wt,.012,.006,weight=2.2,cut=1)
for sx in(-1,1):
    for sz in(-1,1): box('leg',(sx*(TX-.15),(TH-.06)/2,TZ+sz*.3),(.1,TH-.06,.1),wd,.01,.004)
def cloth(u,v):
    x=(-1.05+2.1*u)*TX*.92; s=(v-.5)*1.18; z=TZ+max(-.44,min(.44,s)); d=max(0,abs(s)-.44); return (x+.01*fbm((x*3,v*4,1)),TH+.006-d*.95+.004*fbm((x*5,s*5,2)),z+math.copysign(.012+.02*abs(math.sin(x*9))*min(1,d*8),s)*(d>0))
grid('runner',cloth,64,26,ln,2.4)
Bx=[(-.62,.05),(.32,.16),(1.12,-.1),(-1.25,-.12)]
for x,z in Bx: 
    for k in range(2): lathe('bread',(x+.13*k*(-1)**k,TH+.01+.035*k,TZ+z+.03*k),[(0,.035),(.05,.034),(.09,.026),(.11,.012),(.105,.002),(0,0)],bread,20,2.2)
prop('brass_goblets',(.02,TH+.008,TZ-.1),1.0,.3,2500,3.)
prop('carved_wooden_plate',(0.02,TH+.008,TZ+.18),.9,.2,900,3.); lathe('bread',(.02,TH+.03,TZ+.18),[(0,.05),(.06,.048),(.1,.036),(.125,.016),(.12,.002),(0,0)],bread,24,3.4)
for i,(x,z) in enumerate([(-.95,-.2),(.75,-.24),(1.42,.14),(-1.5,.2),(-.33,-.26)]): prop('wooden_bowl_0%d'%(1+i%2),(x,TH+.008,TZ+z),.72,i,700,2.2)
bowl=[(0,.0),(.03,0),(.035,.012),(.07,.05),(.075,.055),(.068,.05),(.03,.018),(0,.016)]
for x,z in[(-.8,.2),(.6,.26),(1.0,.25),(-1.15,.25),(-.2,.3),(.45,-.3)]: lathe('cup',(x,TH+.008,TZ+z),bowl,clay,16,2.)
jug=[(0,0),(.07,0),(.12,.08),(.135,.17),(.11,.26),(.055,.32),(.05,.36),(.066,.39),(.058,.39),(.042,.36),(0,.34)]
lathe('jug',(-1.42,TH+.008,TZ-.22),[(r*.75,h*.75) for r,h in jug],clay,20,2.); lathe('jug',(1.5,TH+.008,TZ-.2),[(r*.7,h*.7) for r,h in jug],clay,20,2.)
L=[(-.5,TZ-.02),(.62,TZ+.02),(-1.35,TZ+.02),(1.3,TZ-.02)]   # oil lamps on the table
for x,z in L: lathe('lamp',(x,TH+.008,z),[(0,0),(.04,0),(.06,.02),(.05,.035),(.018,.04),(.015,.034),(0,.034)],clay,16,2.4,1.25); lamp((x,TH+.10,z),7.5,r=.015)
for x,z,p in((-X+.35,-2.2,16),(X-.35,-2.2,16),(-X+.35,1.4,10),(X-.35,1.4,10)): 
    box('shelf',(x,1.62,z),(.34,.04,.3),wd,.006); lathe('lamp',(x,1.64,z),[(0,0),(.05,0),(.075,.025),(.06,.045),(.02,.05),(0,.04)],clay,14,1.4,1.25); lamp((x*.985,1.80,z),p,r=.02)
# mats and cushions round the table
def cushion(x,z,m,rot=0,s=(.62,.13,.56)):
    q=bmesh.new(); bmesh.ops.create_cube(q,size=1); bmesh.ops.subdivide_edges(q,edges=q.edges[:],cuts=6,use_grid_fill=True); R=Matrix.Rotation(rot,3,'Z')
    for v in q.verts: 
        p=v.co*2; e=(1-abs(p.x)**4*.35)*(1-abs(p.y)**4*.35); h=p.z*(.35+.65*(1-max(abs(p.x),abs(p.y))**5)); v.co=R@V((p.x*.5*s[0]*(1-.05*p.y*p.y),p.y*.5*s[2]*(1-.05*p.x*p.x),h*.5*s[1]+s[1]/2+.006*noise.noise(V((p.x*2+x,p.y*2+z,p.z)))))+B(x,.0,z)
    return add('cushion',q,m,True,1.3)
C=[wl,wl2,wl3]
SE=[(-1.45,-2.25),(-.72,-2.3),(0,-2.34),(.72,-2.3),(1.45,-2.25),(-2.35,-1.75),(-2.35,-.95),(2.35,-1.75),(2.35,-.95),(-1.3,-.3),(.0,-.05),(1.3,-.3)]
for i,(x,z) in enumerate(SE): cushion(x,z,C[i%3],.1*math.sin(i*3))
grid('rug',lambda u,v:(-1.6+3.2*u,.014+.004*fbm((u*7,v*7,1)),.35+1.7*v),16,10,wl3,1.)
# side corner: basin, towel and water jars for the washing of feet
prop('brass_pot_01',(-2.75,0.01,.75),1.1,.4,1800,1.6); prop('antique_ceramic_vase_01',(-3.1,0,-2.95),1.25,.4,1800); prop('wicker_basket_01',(3.05,0,-2.9),1.0,.8,1800); prop('jug_01',(-3.05,.0,.35),1.3,1.,1500,1.5)
for x,z,s in((3.1,.4,1.6),(3.2,-.15,1.3),(2.85,.0,1.1)): lathe('jar',(x,0,z),[(r*s,h*s) for r,h in jug],clay,22,1.2)
box('towel',(-2.62,.30,1.35),(.34,.05,.28),ln,.02,.01,cut=2); prop('wooden_stool_02',(-2.62,0,1.35),.62,.3,900)
for cx in(-1.55,1.55): area((cx,1.8,Zb-.7),(cx*.4,.2,.4),.9,26,(.36,.52,1.))
world(None,.05,(.25,.35,.7)); bake('upper',2048,int(sys.argv[1]) if len(sys.argv)>1 else 40,2.6)
