# builds music/fx.mp3 from public domain (CC0) recordings of the FSD50K collection: name -> clip, from, to, level, filters
import numpy as np,soundfile as sf,json,subprocess,sys; from scipy import signal as sg
SR=44100; RAW=sys.argv[1]; OUT=sys.argv[2]
C=dict(
 neigh=('347036',1.38,3.4,-15,120),step=('197212',.33,.47,-17,70),growl=('399184',.1,1.0,-16,90),howl=('398430',1.05,4.1,-15,120),
 eagle=('39338',3.95,4.95,-16,500),hawk=('319619',.45,1.5,-16,500),lion=('410343',1.45,3.2,-13,45),lion2=('429124',.2,1.25,-14,70),
 dino=('401257',.15,1.05,-14,90),dragon=('320345',3.5,5.65,-13,60),dragon2=('185069',4.1,7.6,-13,45),beast=('326743',.3,1.7,-13,60),beast2=('341178',1.2,3.0,-14,60),
 breath=('323496',.2,2.3,-14,60),fireball=('267887',.02,.85,-13,50),flap=('240469',.02,.42,-17,90),flap2=('414671',.05,.5,-18,120),
 glass1=('203374',0,.6,-15,250),glass2=('203375',0,.6,-15,250),glass3=('203373',0,.45,-15,250),glass4=('389804',.28,.75,-15,250),shatter=('349905',.1,2.6,-15,200),
 thunder=('74892',1.45,4.6,-11,35),boom=('361592',.15,2.2,-11,35),burst=('401609',0,.5,-12,60),space=('394127',0,1.6,-11,30),whistle=('186933',0,.55,-20,400),rumble=('431390',.1,2.85,-13,28),
 harpup=('415438',.15,2.4,-15,120),harpdown=('415435',.15,3.0,-15,120),magic=('246253',.3,3.6,-15,120),power=('138491',0,.8,-17,120),chime=('415439',8.6,12.0,-20,400),
 choir=('394226',.55,3.5,-14,120),cheer=('182571',.5,4.6,-16,120),evil=('405613',7.0,9.0,-16,60),bark=('194301',.15,.55,-16,200),pop=('168861',.18,.5,-16,150),click=('414763',.17,.26,-17,300),
 a0=('379249',0,5.7,-26,900),a1=('425044',0,5.5,-24,90),a2=('424250',0,3.8,-27,250),a3=('363092',9.5,15.5,-24,300),a4=('217206',2,8.5,-24,150))
M={}; out=[]; t=0
for n,(i,a,b,L,hp) in C.items():
    x,sr=sf.read(f'{RAW}/{i}.wav'); x=x.mean(1) if x.ndim>1 else x; loop=n[0]=='a' and n[1:].isdigit(); x=x[int(a*sr):int(b*sr)]; x=sg.resample_poly(x,SR,sr) if sr!=SR else x; x=sg.sosfilt(sg.butter(2,hp,'hp',fs=SR,output='sos'),x)
    if loop: # fold the tail over the head so it goes round without a seam
        f=int(.6*SR); r=np.sin(np.linspace(0,np.pi/2,f)); h=x[:len(x)-f].copy(); h[:f]=h[:f]*r+x[-f:]*r[::-1]; x=h
    else:
        k=int(.004*SR); x[:k]*=np.linspace(0,1,k); e=min(len(x)//3,int(.25*SR)); x[-e:]*=np.linspace(1,0,e)**1.5
    w=int(.05*SR); rms=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); x=x*10**(L/20)/(np.percentile(rms,92)+1e-9); x=np.tanh(x*1.15)/1.15; x*=min(1,.89/np.abs(x).max())
    pad=.12 if loop else 0
    if loop: x=np.concatenate([x[-int(pad*SR):],x,x[:int(pad*SR)]])
    M[n]=[round(t+pad,3),round(len(x)/SR-2*pad,3)]; out+=[x,np.zeros(int(.12*SR))]; t+=(len(x)+int(.12*SR))/SR
y=np.concatenate(out); sf.write('fx.wav',y,SR,subtype='PCM_16'); subprocess.run(['ffmpeg','-v','error','-y','-i','fx.wav','-ac','1','-b:a','80k',OUT],check=True); json.dump(M,open('fx.json','w'),separators=(',',':')); print(len(M),round(t,1),'s'); print(json.dumps(M,separators=(',',':')))
