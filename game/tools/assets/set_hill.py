"""Golgotha: three rough crosses on a low rock. No figures here."""
from setlib import *
rk=tex('rock_boulder_dry',2.6,(.95,.86,.76)); w1=tex('rough_wood',.7,(.66,.54,.44)); w2=tex('bark_brown_02',.5,(.30,.23,.17)); rp=tex('rough_linen',.12,(.58,.45,.30)); bd=tex('brown_planks_03',.8,(1.3,1.15,.95))
def h(x,z): r=math.hypot(x*.62,z*1.25); return .85*max(0,1-(r/3.6)**2)**1.3+(.20*fbm((x*.5,z*.6,2),4)+.05*fbm((x*2.4,z*2.4,1),3))*max(0,1-(r/3.9)**2)-.06
grid('rock',lambda u,v:(-6+12*u,h(-6+12*u,3-6*v),3-6*v),88,46,rk,.9)
def beam(p0,p1,r,m,seed):   # squared timber with adze marks
    a,b=V(p0),V(p1); n=14; return tube('beam',[tuple(a.lerp(b,i/n)+V((.012*fbm((i*.7,seed,1)),.0,.012*fbm((i*.7,seed,5))))) for i in range(n+1)],[r*(1+.10*fbm((i*.9,seed,3))) for i in range(n+1)],m,6,1.6)
for i,(x,z,hh,ry) in enumerate(((0,0,3.25,0.),(-2.55,-.35,2.95,.20),(2.55,-.35,2.95,-.20))):
    y=h(x,z)-.1; beam((x,y,z),(x,y+hh,z),.105,w1,i); c,s=math.cos(ry),math.sin(ry); yb=y+hh-.42; beam((x-1.0*c,yb,z+.16+1.0*s),(x+1.0*c,yb,z+.16-1.0*s),.085,w2,i+7)
    for k in range(5): tube('rope',[(x+(.13+.006*k)*math.cos(a),yb-.08+.036*k+.05*math.sin(a+.7),z+.08+(.2)*math.sin(a)) for a in np.linspace(0,2*math.pi,14)],[.013]*14,rp,5,.8)
    if i==0: box('titulus',(x,y+hh-.02,z+.13),(.62,.24,.03),bd,.006,.006,cut=1,weight=2.)
    for k in range(6): a=k*1.05+i; prop('stone_01',(x+.24*math.cos(a),y+.05,z+.24*math.sin(a)),1.5+.5*(k%3),a,220,.8)
for n,x,z,s,r in(('namaqualand_boulder_05',-4.4,.9,1.08,.3),('namaqualand_boulder_05',4.2,1.0,0.92,2.),('namaqualand_boulder_03',-3.7,-1.7,.9,1.)): prop(n,(x,h(x,z)-.1,z),s,r,1200,.8)
occluder(-.05); bake('hill',1024,max(8,SPP//2),1.05,'COLOR'); print(json.dumps([[x,round(h(x,z),3),z] for x,z in((0,0),(-2.55,-.35),(2.55,-.35))]))
