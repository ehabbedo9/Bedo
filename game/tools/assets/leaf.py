# olive leaf atlas: four twigs, 1024 px, drawn from scratch
import sys,math,random; from PIL import Image,ImageDraw,ImageFilter
N=2048; im=Image.new('RGBA',(N,N),(92,104,70,0)); random.seed(4)
def leaf(d,x,y,a,l,w,c):
    p=[];n=14
    for s in(1,-1):
        for i in(range(n+1) if s>0 else range(n,-1,-1)):
            t=i/n; r=w*math.sin(math.pi*t**.85)**.9*s; bx=.10*l*math.sin(math.pi*t); p.append((x+math.cos(a)*l*t-math.sin(a)*(r+bx*.3),y+math.sin(a)*l*t+math.cos(a)*(r+bx*.3)))
    d.polygon(p,fill=c); k=tuple(min(255,int(v*1.22)) for v in c[:3])+(255,); d.line([(x+math.cos(a)*l*t-math.sin(a)*.03*l*math.sin(math.pi*t),y+math.sin(a)*l*t+math.cos(a)*.03*l*math.sin(math.pi*t)) for t in[i/8 for i in range(9)]],fill=k,width=4)
for q in range(4):
    tile=Image.new('RGBA',(N//2,N//2),(92,104,70,0)); d=ImageDraw.Draw(tile); H=N//2
    for br in range(3):
        a0=[-.42,.0,.45][br]+random.uniform(-.08,.08); x,y=30,H/2; L=H*.93*[.82,1,.84][br]; P=[]
        for i in range(24): t=i/23; P.append((x+math.cos(a0+.25*t*(br-1))*L*t,y+math.sin(a0+.25*t*(br-1))*L*t+12*math.sin(t*5+q)))
        d.line(P,fill=(86,74,52,255),width=9)
        for i in range(3,24):
            for s in(1,-1):
                g=random.random(); c=(int(82+34*g),int(96+36*g),int(58+34*g),255) if random.random()>.3 else (int(140+24*g),int(150+22*g),int(126+24*g),255)
                leaf(d,P[i][0],P[i][1],a0+s*random.uniform(.45,1.0)*(1-.5*i/24),random.uniform(120,185)*(1-.25*i/24),random.uniform(13,20),c)
    im.paste(tile,((q%2)*N//2,(1-q//2)*N//2))
im=im.resize((1024,1024),Image.LANCZOS); r,g,b,a=im.split(); bg=Image.new('RGB',im.size,(92,104,70)); bg.paste(im.convert('RGB'),mask=a); out=bg.convert('RGBA'); out.putalpha(a); out.save(sys.argv[1],quality=86,exact=True)
