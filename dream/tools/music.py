# score.py <world 1-6> : one melody that grows up with the hero. Everything is circular, so each piece loops without a seam.
import sys,subprocess,os,numpy as np,mido,pyloudnorm,soundfile as sf
from scipy.signal import butter,sosfiltfilt,sosfilt
W=int(sys.argv[1]); SR=44100; BPM=124; beat=60/BPM; BARS=32; N=int(round(BARS*4*beat*SR)); rng=np.random.default_rng(W)
KEY={1:61,2:63,3:65,4:58,5:56,6:60}[W]; MAJ=[0,2,4,5,7,9,11]
def deg(d): d-=1; return KEY+MAJ[d%7]+12*(d//7)
# chords as scale degrees (bass first), one a bar
A={1:[(4,6,8,10),(1,5,8,10),(6,8,10,12),(5,8,9,12)],2:[(4,6,8,12),(6,8,10,12),(1,3,5,9),(5,7,9,12)],3:[(4,6,8,10),(5,7,9,12),(6,8,10,12),(3,5,8,10)],4:[(6,8,10,13),(4,8,11,13),(1,8,10,12),(5,7,9,12)],5:[(4,6,8,12),(5,8,9,12),(3,5,7,9),(6,8,10,12)],6:[(4,6,8,10),(1,5,8,10),(6,8,10,12),(5,7,9,12)]}[W]
B=[(4,6,8,10),(5,7,9,11),(6,8,10,12),(3,5,8,10),(4,6,8,10),(5,7,9,12),(6,8,10,13),(5,8,9,12)]
CH=(A*4)+(B*2)
M1=[(0,5,1.5),(1.5,6,.5),(2,8,2),(4,7,1),(5,5,1),(6,3,2),(8,3,1.5),(9.5,5,.5),(10,6,1),(11,8,1),(12,7,3),(15,5,1),(16,6,1.5),(17.5,8,.5),(18,10,2),(20,9,1),(21,8,1),(22,5,2),(24,6,1),(25,8,1),(26,9,1),(27,10,1),(28,9,4)]
M2=[(0,10,2),(2,12,1),(3,10,1),(4,9,3),(7,8,1),(8,8,1),(9,10,1),(10,13,2),(12,12,3),(15,10,1),(16,13,1.5),(17.5,12,.5),(18,10,1),(19,8,1),(20,9,2),(22,11,1),(23,12,1),(24,10,4),(28,9,2),(30,7,2)]
if W==4: M1=[(0,6,.75),(.75,6,.75),(1.5,8,.5),(2,10,2),(4,8,.75),(4.75,8,.75),(5.5,10,.5),(6,11,2),(8,10,.75),(8.75,10,.75),(9.5,12,.5),(10,10,1),(11,8,1),(12,9,3),(15,7,1),(16,6,.75),(16.75,8,.75),(17.5,10,.5),(18,13,2),(20,11,1),(21,10,1),(22,8,2),(24,10,1),(25,12,1),(26,13,1),(27,12,1),(28,12,2),(30,9,2)]
mel=[(t+o,d,l,0) for o in (0,32) for t,d,l in M1]+[(t+o,d,l,1) for o in (64,96) for t,d,l in M2]
def hz(m): return 440*2**((m-69)/12)
TB={}
def saw(ph,f):
    k=max(1,int(16000/f)); k=min(k,400); k=int(2**np.floor(np.log2(k)*2/1)**1) if k<1 else k
    if k not in TB:
        x=np.zeros(2049,complex); x[1:k+1]=-1j/np.arange(1,k+1)*np.sinc(np.arange(1,k+1)/(k+1)); t=np.fft.irfft(x,4096)*4096/3.4; TB[k]=np.append(t,t[0])
    p=(ph%1)*4096; i=p.astype(int); r=p-i; t=TB[k]; return t[i]*(1-r)+t[i+1]*r
def add(buf,s,t):
    i=int(round(t*beat*SR))%N; n=s.shape[1]; k=min(n,N-i); buf[:,i:i+k]+=s[:,:k]; r=s[:,k:]; buf[:,:r.shape[1]]+=r
def env(n,a,d,s,r,hold): # seconds
    t=np.arange(n)/SR; e=np.where(t<a,t/a,s+(1-s)*np.exp(-(t-a)/d)); return e*np.where(t>hold,np.exp(-(t-hold)/r*4),1)
def sup(m,l,a=.01,d=.3,s=.8,r=.3,voices=7,det=.11,wid=.9,vib=0):
    n=int((l+r*1.4)*SR); t=np.arange(n)/SR; o=np.zeros((2,n)); f=hz(m)
    vb=vib*np.sin(2*np.pi*5.1*t)*np.clip((t-.25)*3,0,1)/12 if vib else 0
    for v in range(voices):
        x=(v/(voices-1)*2-1) if voices>1 else 0; fr=f*2**((x*det)/12); ph=rng.random()+(np.cumsum(np.full(n,fr)*2**vb)/SR if vib else fr*t); w=saw(ph,fr); p=(x*wid*(1 if v%2 else -1)+1)/2; o[0]+=w*np.cos(p*np.pi/2); o[1]+=w*np.sin(p*np.pi/2)
    return o*env(n,a,d,s,r,l)/np.sqrt(voices)
def flt(x,lo=None,hi=None,o=2):
    y=np.concatenate([x[:,-20000:],x,x[:,:20000]],1)
    if hi: y=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),y)
    if lo: y=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),y)
    return y[:,20000:20000+N]
def verb(x,sec=3.2,lo=250,hi=7000,pre=.02):
    n=int(sec*1.6*SR); r=np.random.default_rng(7).normal(size=(2,n))*10**(-3*np.arange(n)/SR/sec); r=sosfilt(butter(1,hi,'low',fs=SR,output='sos'),r); r=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),r); r=np.pad(r,((0,0),(int(pre*SR),0))); r/=np.sqrt((r**2).sum(1,keepdims=True))
    return np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(r,N),N)
def echo(x,b=.75,fb=.45,n=5):
    o=np.zeros_like(x); s=x.copy()
    for k in range(1,n+1): s=s[::-1]*fb if k>1 else s*fb; o+=np.roll(s,int(k*b*beat*SR),1)
    return flt(o,300,5200,1)
def new(): return np.zeros((2,N))
T={}; Z=lambda: new()
# ---- made instruments
def pad(g,cut,a=.5,oct=0,v=7,det=.14):
    b=new()
    for i,c in enumerate(CH):
        for d in c[1:]: add(b,sup(deg(d)+oct,4*beat,a,1,.9,.9,v,det),i*4)
    return flt(b,160,cut)*g
def arp(g,pat,step,oct,bright,l=.16,dec=.11,every=1):
    b,c2=new(),new(); n=int(BARS*4/step)
    for i in range(n):
        p=pat[i%len(pat)]
        if p is None: continue
        c=CH[int(i*step//4)%BARS]; d=c[p%len(c)]+7*(p//len(c)); s=sup(deg(d)+oct,l,.002,dec,.0,.12,3,.07,.7); v=.75+.25*((i%4)==0); add(b,s*v,i*step)
        k=min(s.shape[1],int(.05*SR)); add(c2,s[:,:k]*v*np.linspace(1,0,k)**2,i*step)
    return (flt(b,200,bright*.35)+flt(c2,500,bright)*.8)*g
def bass(g,pat,cut,sub=.9,drive=1):
    b=new(); s2=new()
    for i,c in enumerate(CH):
        m=deg(c[0]); m-=12*((m-33)//12) 
        for t,l,o in pat:
            L=l*beat; add(b,sup(m+o,L*.9,.004,.25,.55,.05,3,.05,.25),i*4+t); n=int(L*SR); x=np.sin(2*np.pi*hz(m+o if m+o<48 else m)*np.arange(n)/SR)*np.minimum(1,np.minimum(np.arange(n)/200,(n-np.arange(n))/600)); add(s2,np.stack([x,x])*sub,i*4+t)
    x=flt(b,45,cut); return (np.tanh(x*drive*1.6)/1.6+s2*.8)*g
def lead(g,oct,cut,a=.02,v=5,vib=.18,part=None,rel=.25,det=.09):
    b=new()
    for t,d,l,p in mel:
        if part is not None and p!=part: continue
        add(b,sup(deg(d)+oct,l*beat*.96,a,.6,.8,rel,v,det,.55,vib),t)
    return flt(b,260,cut)*g
def voice(g,oct,part=None): # a sung "ah" shaped from a saw
    x=lead(1,oct,9000,.09,5,.3,part,.35,.07); o=np.zeros_like(x)
    for f,q,a in((780,110,1),(1180,130,.65),(2750,260,.4),(3600,320,.22)): y=sosfilt(butter(1,[f-q,f+q],'band',fs=SR,output='sos'),np.concatenate([x[:,-9000:],x],1))[:,9000:]; o+=y*a
    return o*g*2.4
def hit(kind):
    n=int({'k':.4,'s':.32,'c':.35,'h':.05,'o':.28,'cr':3.2,'t':.6,'tl':.8}[kind]*SR); t=np.arange(n)/SR; nz=rng.normal(size=(2,n))
    if kind=='k': x=np.sin(2*np.pi*(47*t+ (150/34)*(1-np.exp(-34*t))))*np.exp(-t*8.5)*1.1; x+=nz[0]*np.exp(-t*420)*.25; return np.stack([x,x])
    if kind in('t','tl'): f=78 if kind=='tl' else 120; x=np.sin(2*np.pi*(f*t+(f*.9/20)*(1-np.exp(-20*t))))*np.exp(-t*(5 if kind=='tl' else 7)); y=x+sosfilt(butter(1,[200,1500],'band',fs=SR,output='sos'),nz)*np.exp(-t*30)*.35; return y
    bp=lambda a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),nz)
    if kind=='c': e=sum(np.where(t>=d,np.exp(-(t-d)*(190 if d<.028 else 17)),0) for d in(0,.01,.02,.03)); return bp(900,7000,1)*e*.5
    if kind=='s': return bp(300,9000,1)*np.exp(-t*15)*.55+np.sin(2*np.pi*(185*t+2.2*(1-np.exp(-40*t))))*np.exp(-t*19)*.6
    if kind=='h': return bp(7500,15500)*np.exp(-t*95)*.6
    if kind=='o': return bp(7000,15000)*np.exp(-t*15)*.45
    if kind=='cr': return bp(3000,15500,1)*np.exp(-t*1.55)*np.minimum(1,t*300)*.35
HC={}
def drums(p):
    o={k:new() for k in p}
    for k,(g,ts) in p.items():
        for t in ts:
            if (k) not in HC or k in 'hoc': HC[k]=hit(k)
            add(o[k],HC[k]*g*(rng.uniform(.82,1) if k in'ho' else 1),t)
    return o
def every(step,off=0,a=0,b=BARS*4): return list(np.arange(a+off,b,step))
def riser(at,l,g=1):
    n=int(l*beat*SR); t=np.linspace(0,1,n); x=rng.normal(size=(2,n)); y=np.zeros_like(x); k=8; 
    for i in range(k): f=500*2**(i*.55); z=sosfilt(butter(1,[f,f*1.7],'band',fs=SR,output='sos'),x); y+=z*np.clip(1-abs(t*k-i)/1.6,0,1)
    b=new(); add(b,y*t**1.6*g*.5,at); return b
# ---- sampled instruments
def gm(prog,notes,g=1,ch=0,rev=False): # notes: (beat,midi,len,vel)
    f=f'mus/{W}_{prog}_{len(notes)}'; mf=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=int(round(60e6/BPM)))); tr.append(mido.Message('program_change',program=prog))
    ev=[]
    for t,m,l,v in notes: ev+= [(t,1,m,v),(t+l,0,m,0)]
    ev.sort(key=lambda e:(e[0],e[1])); c=0
    for t,on,m,v in ev: k=int(round(t*480)); tr.append(mido.Message('note_on' if on else 'note_off',note=int(m),velocity=int(v),time=k-c)); c=k
    tr.append(mido.Message('note_off',note=0,time=480*6)); mf.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.8','-r',str(SR),'-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x=sf.read(f+'.wav')[0].T; os.remove(f+'.wav'); os.remove(f+'.mid'); b=new(); b+=x[:,:N] if x.shape[1]>=N else np.pad(x,((0,0),(0,N-x.shape[1]))); q=x[:,N:2*N]; b[:,:q.shape[1]]+=q; return b*g
def chordsgm(oct,vel,ln=3.95,top=True): return [(i*4,deg(d)+oct,ln,vel) for i,c in enumerate(CH) for d in (c[1:] if top else c)]
def melgm(oct,vel,part=None): return [(t,deg(d)+oct,l*.97,vel+(6 if t%4==0 else 0)) for t,d,l,p in mel if part is None or p==part]
def harp(oct,vel,step=.5,pat=(0,1,2,3,4,3,2,1)): return [(i*step,deg(CH[int(i*step//4)][pat[i%len(pat)]%4]+7*(pat[i%len(pat)]//4))+oct,step*2.2,vel-8*(i%2)+int(rng.integers(-4,5))) for i in range(int(BARS*4/step))]
stem,wet,dly={},{},{}
def put(n,x,w=.2,e=0,duck=0): stem[n]=(x,w,e,duck)
four=every(1); fills=[t+o for t in(28,60,92,124) for o in(2,2.5,3,3.25,3.5,3.75)]
if W==1:
    put('pad',pad(.10,1500,1.1,-12),.45); put('piano',gm(0,harp(0,62),1.5),.35,.15); put('pm',gm(0,melgm(12,76),1.5),.4,.2); put('cel',gm(8,melgm(24,58,1),1.3),.5,.35); put('str',gm(48,chordsgm(0,44),.9),.5)
    b=[(i*4,deg(c[0])-24 if deg(c[0])>55 else deg(c[0])-12,3.9,60) for i,c in enumerate(CH)]; put('bas',gm(32,b,1.6),.1)
    d=drums({'k':(.42,every(4)+every(4,2.5,64)),'h':(.16,every(.5,.5,64))}); put('k',d['k'],.05); put('h',d['h'],.3)
if W==2:
    put('pad',pad(.13,2400,.6,-12),.4,0,.35); put('arp',arp(.20,[0,1,2,3,4,3,2,1],.5,0,6500),.3,.4,.2); put('arp2',arp(.09,[4,None,6,5,None,7,6,None],.25,12,8000),.4,.4,.2); put('bas',bass(.26,[(0,1.5,0),(1.5,1,0),(2.5,1.5,12)],520),.04,0,.3)
    put('ld',lead(.12,0,3600,.05),.4,.35); put('bell',gm(14,melgm(12,52,1),.9),.5,.3); put('str',gm(48,chordsgm(0,54),.9),.45)
    d=drums({'k':(.75,every(4)+every(4,2.5)),'s':(.34,every(4,2)),'h':(.26,every(.5)),'o':(.18,every(4,3.5)),'cr':(.5,[0,64])}); [put('d'+k,v,.16 if k!='k' else .03) for k,v in d.items()]
if W==3:
    put('pad',pad(.13,3200,.3,0),.35,0,.45); put('str',gm(48,chordsgm(0,76)+melgm(12,82),1.25),.45); put('cho',gm(52,chordsgm(0,70),1.1),.5); put('ld',lead(.13,0,5200,.02),.35,.3); put('arp',arp(.15,[0,2,1,3,2,4,3,5],.25,0,8000),.3,.35,.35)
    put('bas',bass(.30,[(.5,.45,0),(1.5,.45,0),(2.5,.45,0),(3,.45,12),(3.5,.45,0)],800),.03,0,.3); put('hrp',gm(46,harp(12,70),1.1),.4,.2); put('hn',gm(60,melgm(0,72,1),1.1),.4)
    d=drums({'k':(.9,four),'c':(.42,every(2,1)),'h':(.26,every(.25)),'o':(.30,every(1,.5)),'cr':(.6,[0,32,64,96]),'t':(.35,fills)}); [put('d'+k,v,.16 if k!='k' else .02) for k,v in d.items()]; put('ris',riser(56,8)+riser(120,8),.3)
if W==4:
    put('pad',pad(.14,2200,.2,-12),.3,0,.4); put('cho',gm(52,chordsgm(-12,84)+chordsgm(0,72),1.2),.5); put('str',gm(48,melgm(12,90)+melgm(0,84),1.25),.35); put('br',gm(61,melgm(0,84,1)+chordsgm(-12,70,1.2),1.0),.35)
    put('bas',bass(.33,[(i*.25,.23,12 if i%4==3 else 0) for i in range(16)],1100,.7,1.9),.02,0,.5); put('ld',lead(.14,0,5600,.008,7,.15),.3,.3); put('arp',arp(.11,[4,3,2,1,0,1,2,3],.25,12,8500),.3,.35,.35); put('spi',gm(48,[(i*.5,deg(CH[int(i*.5//4)][0])-12,.3,96-22*(i%2)) for i in range(256)],.8),.2)
    d=drums({'k':(.95,four),'s':(.46,every(2,1)),'h':(.28,every(.25)),'o':(.28,every(1,.5)),'cr':(.62,[0,32,64,96]),'tl':(.55,every(4,0)+every(4,1.5)+every(4,3)),'t':(.45,fills+every(8,7.5))}); [put('d'+k,v,.18 if k!='k' else .02) for k,v in d.items()]; put('ris',riser(60,4,1.2)+riser(124,4,1.2),.3)
if W==5:
    put('pad',pad(.17,2600,.9,0,7,.2)+pad(.07,1400,.9,-12),.5,0,.5); put('vox',voice(.55,0),.55,.4); put('cho',gm(53,chordsgm(0,70),1.0),.6); put('arp',arp(.20,[0,3,2,4,1,5,3,6],.25,0,9000,.18,.14),.35,.5,.35); put('pl',arp(.13,[7,None,None,6,None,None,5,None],.25,12,9500),.5,.55,.2)
    put('bas',bass(.33,[(0,.7,0),(.75,.7,0),(1.5,.95,12),(2.5,.7,0),(3.25,.7,0)],650,1),.03,0,.4); put('pn',gm(0,melgm(12,74,1)+harp(0,54,1),1.3),.45,.3); put('str',gm(49,chordsgm(12,60),.9),.5)
    d=drums({'k':(.9,every(4)+every(4,1.5)+every(4,2.5,64)+every(4,2,0,64)),'s':(.42,every(4,1)+every(4,3)),'h':(.27,every(.25)),'o':(.26,every(2,1.5)),'cr':(.6,[0,32,64,96]),'t':(.35,fills)}); [put('d'+k,v,.2 if k!='k' else .02) for k,v in d.items()]; put('ris',riser(56,8)+riser(120,8),.35)
if W==6:
    gate=new(); G=[(0,.45),(.75,.4),(1.5,.4),(2,.45),(2.75,.4),(3.5,.45)]
    for i,c in enumerate(CH):
        for t,l in G:
            for d in c[1:]: add(gate,sup(deg(d),l*beat,.004,.3,.8,.12,7,.16),i*4+t)
    put('gate',flt(gate,220,9500)*.13,.3,.12,.55); put('pad',pad(.10,3600,.2,0),.4,0,.5); put('ld',lead(.15,12,8500,.008,7,.14)+lead(.10,0,6000,.008,7,.14),.35,.35); put('vox',voice(.5,0),.5,.3); put('cho',gm(52,chordsgm(0,90)+melgm(12,84),1.2),.5); put('str',gm(48,melgm(12,100)+chordsgm(0,80),1.2),.4); put('hn',gm(60,melgm(0,96,1)+chordsgm(-12,76),1.1),.35)
    put('arp',arp(.13,[0,1,2,3,4,5,6,7,6,5,4,3],.25,12,11000),.3,.35,.4); put('bas',bass(.34,[(.25+i,.22,0) for i in range(4)]+[(.5+i,.22,0) for i in range(4)]+[(.75+i,.22,12) for i in range(4)],1000,.95,1.5),.02,0,.45); put('bel',gm(14,melgm(12,76),.8),.5,.3); put('hrp',gm(46,harp(12,84),1.0),.4)
    d=drums({'k':(1.0,four),'c':(.44,every(2,1)),'s':(.34,every(2,1)),'h':(.28,every(.25)),'o':(.32,every(1,.5)),'cr':(.7,[0,16,32,48,64,80,96,112]),'tl':(.5,every(8,0)+every(8,7)+every(8,7.5)),'t':(.45,fills)}); [put('d'+k,v,.18 if k!='k' else .02) for k,v in d.items()]; put('ris',riser(56,8,1.2)+riser(120,8,1.2),.35)
# ---- mix
LV=dict(pad=-23,arp=-25,arp2=-28,pl=-27,bas=-18,ld=-19.5,bell=-27,bel=-26,pn=-22,str=-23,cho=-22,vox=-21,hrp=-28,hn=-24,br=-23,spi=-24,gate=-19.5,ris=-31,dk=-14,ds=-24,dc=-25,dh=-30,do=-29,dcr=-31,dtl=-22,dt=-26)
if W==1: LV=dict(pad=-24,piano=-20,pm=-19,cel=-25,str=-27,bas=-25,k=-24,h=-38)
if W==2: LV.update(dk=-18,ld=-21,bas=-20)
for n,(x,w,e,dk) in list(stem.items()): stem[n]=(x*10**((LV[n]-20*np.log10(np.sqrt((x**2).mean())+1e-9))/20),w,e,dk)
ph=(np.arange(N)/SR/beat)%1; pump=1-np.exp(-ph*5.2)*.95; mix=new(); vs=new(); es=new(); rep=[]
for n,(x,w,e,dk) in stem.items():
    x=x*(1-dk+dk*pump) if dk else x; rep.append((n,20*np.log10(np.sqrt((x**2).mean())+1e-9))); mix+=x; vs+=x*w; es+=x*e
ec=echo(es); mix+=ec+verb(vs+ec*.3)*.9
mix=flt(mix,32,None); mix=mix+flt(mix,2600,None,1)*.45; m=pyloudnorm.Meter(SR); tgt={1:-18,2:-16.5,3:-15.5,4:-15,5:-15,6:-14}[W]
for _ in range(2):
    mix*=10**((tgt+1-m.integrated_loudness(mix.T))/20); a=np.abs(mix); mix=np.where(a>.6,np.sign(mix)*(.6+.33*np.tanh((a-.6)/.33)),mix)
mix*=10**((tgt-m.integrated_loudness(mix.T))/20); pk=np.abs(mix).max(); mix*=min(1,.95/pk)
pre=int(.25*SR); out=np.concatenate([mix[:,-pre:],mix,mix[:,:pre]],1); sf.write(f'mus/w{W}.wav',out.T,SR,subtype='PCM_16')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'mus/w{W}.wav','-c:a','libmp3lame','-b:a','160k',f'mus/w{W}.mp3'],check=True)
F=np.abs(np.fft.rfft(mix.mean(0)))**2; fr=np.fft.rfftfreq(N,1/SR); tot=F.sum(); bd=[10*np.log10(F[(fr>=a)&(fr<b)].sum()/tot) for a,b in((30,120),(120,400),(400,2000),(2000,6000),(6000,16000))]
print(W,'LUFS %.1f peak %.2f'%(m.integrated_loudness(mix.T),np.abs(mix).max()),'bands',[round(float(b),1) for b in bd],'stems',' '.join(f'{n}{v:.0f}' for n,v in rep),flush=True)
