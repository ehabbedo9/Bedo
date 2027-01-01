# eight moments of a flying dragon
import numpy as np,math; from PIL import Image,ImageDraw
CW,CH=512,576; K=2; s=Image.new('RGB',(CW*4,CH*2),(236,238,240))
for f in range(8):
    im=Image.new('RGB',(CW*K,CH*K),(236,238,240)); d=ImageDraw.Draw(im); w=2*math.pi*f/8; P=lambda x,y:(x*K,y*K); a=math.cos(w); Y=300
    cen=[(70+i*9.2, Y-14*a+ (26-i*.55)*math.sin(i*.17-w)+ (0 if i<30 else -(i-30)*3.4)) for i in range(40)]
    def wing(ox,c,k): r=(cen[26][0]+ox,cen[26][1]-10); tip=(r[0]-150,r[1]-170*a*k-20); mid=(r[0]-20,r[1]-120*a*k-30); d.polygon([P(*r),P(*mid),P(*tip),P(r[0]-110,r[1]-60*a*k+10),P(r[0]-60,r[1]-20*a*k+16)],fill=c); d.line([P(*r),P(*mid),P(*tip)],fill=(90,96,110),width=9*K)
    wing(26,(140,148,164),.9)
    for i,(x,y) in enumerate(cen): r=6+34*math.sin(min(1,i/27)*math.pi/2)**1.6*(1 if i<27 else 1-(i-27)*.035); d.ellipse([*P(x-r,y-r),*P(x+r,y+r)],fill=(196,202,212))
    hx,hy=cen[-1]; d.polygon([P(hx-20,hy-26),P(hx+20,hy-22),P(hx+66,hy+6),P(hx+58,hy+20),P(hx,hy+22)],fill=(196,202,212)); d.polygon([P(hx-14,hy-22),P(hx+2,hy-24),P(hx-44,hy-62)],fill=(232,180,90)); d.ellipse([*P(hx+14,hy-10),*P(hx+24,hy)],fill=(30,30,40))
    for lx,ph in ((15,0),(28,1.2)): x,y=cen[lx]; d.line([P(x,y+20),P(x-10,y+52),P(x-34+6*math.sin(w+ph),y+70)],fill=(150,158,172),width=15*K,joint='curve')
    wing(0,(172,180,196),1); s.paste(im.resize((CW,CH),3).resize((440,495),3),((f%4)*CW+40,(f//4)*CH+40))
s.save('ref/guide2.png')
