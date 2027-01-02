# eight moments of a gallop, as a plain clay horse: the painter follows the poses
import numpy as np,math; from PIL import Image,ImageDraw
CW,CH=512,576; K=2
def ik(hip,foot,a,b,bend):
    d=np.hypot(*(foot-hip)); d=min(d,(a+b)*.995); u=(foot-hip)/max(np.hypot(*(foot-hip)),1e-6); x=(a*a-b*b+d*d)/(2*d); h=math.sqrt(max(0,a*a-x*x)); return hip+u*x+np.array([-u[1],u[0]])*h*bend, hip+u*d
def path(p,x0,front): # foot place for phase p: first the push on the ground, then the swing forward
    p%=1; st=.30
    if p<st: k=p/st; return np.array([x0+92-190*k,0.])
    k=(p-st)/(1-st); e=k*k*(3-2*k); lift=(96 if front else 84)*math.sin(math.pi*k)**.8; return np.array([x0-98+190*e+ (22 if front else 12)*math.sin(math.pi*k),-lift])
def horse(f):
    im=Image.new('RGB',(CW*K,CH*K),(236,238,240)); d=ImageDraw.Draw(im); p=f/8; G=CH-96; sw=2*math.pi*p; air=10*math.sin(sw+2.6); pit=.07*math.sin(sw+.6)
    C=np.array([250.,G-212-air]); rot=lambda v:C+np.array([v[0]*math.cos(pit)-v[1]*math.sin(pit),v[0]*math.sin(pit)+v[1]*math.cos(pit)]); hip,sho=rot((-88,-6)),rot((70,4)); P=lambda v:tuple((np.array(v)*K).tolist())
    def limb(pts,ws,c):
        for a,b,w in zip(pts,pts[1:],ws): d.line([P(a),P(b)],fill=c,width=int(w*K)); [d.ellipse([q[0]*K-w*K/2,q[1]*K-w*K/2,q[0]*K+w*K/2,q[1]*K+w*K/2],fill=c) for q in (a,b)]
    def leg(front,ph,c):
        h=(sho if front else hip)+np.array([0,26]); ft=path(p+ph,sho[0]+6 if front else hip[0]-2,front); ft=np.array([ft[0],G+ft[1]]); up=np.clip(-(ft[1]-G)/90,0,1)
        fet=ft+np.array([-16-16*up,-26+10*up]); kn,fe=ik(h,fet,88,92,-1 if front else 1) if front else ik(h,fet,92,98,1)
        if not front: kn,fe=ik(h,fet,94,100,1)
        limb([h,kn,fe,ft],[40 if front else 56,24,19],c); d.polygon([P(ft+np.array(v)) for v in((-12,-12),(10,-12),(18,6),(-14,6))],fill=(60,60,66))
    far,near=(150,158,172),(196,202,212); leg(0,.02,far); leg(1,.50,far)
    limb([hip+np.array([-46,-18]),hip+np.array([-92,-10-14*math.sin(sw)]),hip+np.array([-150,18-22*math.sin(sw+.6)])],[18,26],(120,126,140))
    limb([hip,rot((0,8)),sho],[116,104],near); d.ellipse([*(P(sho+np.array([-58,-60]))),*(P(sho+np.array([60,66])))],fill=near)
    nk=sho+np.array([78,-92+10*math.sin(sw+1)]); limb([sho+np.array([14,-22]),sho+np.array([48,-62]),nk],[84,58],near); hd=nk+np.array([58,38]); limb([nk,hd],[52],near); limb([hd,hd+np.array([14,10])],[34],near)
    d.polygon([P(nk+np.array(v)) for v in((-6,-22),(12,-22),(6,-54))],fill=near); d.polygon([P(nk+np.array(v)) for v in((20,-22),(34,-14),(74,-88))],fill=(232,180,90)); d.ellipse([*(P(nk+np.array([20,-4]))),*(P(nk+np.array([30,6])))],fill=(30,30,40)); limb([nk+np.array([-16,-18]),sho+np.array([14,-74]),sho+np.array([-24,-66])],[22,20],(120,126,140))
    leg(0,.13,near); leg(1,.62,near); return im.resize((CW,CH),3)
s=Image.new('RGB',(CW*4,CH*2),(236,238,240)); [s.paste(horse(f).resize((430,484),3),((f%4)*CW+50,(f//4)*CH+58)) for f in range(8)]; s.save('ref/guide.png'); print(s.size)
