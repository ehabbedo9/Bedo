"""Measurements that stand in for ears: loudness shape, clicks, tuning of the solos, chroma vs. written notes, spectral balance."""
import numpy as np
from engine import *
from scipy.signal import spectrogram, stft

def ste(x, w=.4, h=.1):
    """K-weighted-ish short term level (dB)"""
    y = shelf(hp(x,60,2), 1500, 4); n=int(h*SR); e=np.add.reduceat((y**2).sum(1), np.arange(0,len(y),n))/n; k=int(w/h)
    return 10*np.log10(np.convolve(e,np.ones(k)/k,"same")+1e-9)-.7

def clicks(x, thr=9.):
    """broadband impulses: 1 ms energy above 9 kHz far over its 60 ms neighbourhood on both sides"""
    y = hp(x.mean(1), 9000, 4); h=44; e=np.sqrt(np.add.reduceat(y**2,np.arange(0,len(y),h))/h)+3e-6
    from scipy.ndimage import median_filter
    m = median_filter(e, 61); r = e/m; i = np.where((r>thr)&(e>1.2e-4))[0]; out=[]
    for k in i:
        if not out or k*h/SR-out[-1][0]>.05: out.append((round(k*h/SR,2), round(float(r[k]),1)))
    return out

def f0track(x, m, t0, t1):
    """median pitch (cents off the written note) in the middle of a sustained note"""
    seg = x[int((t0+(t1-t0)*.35)*SR):int((t0+(t1-t0)*.85)*SR)].mean(1).astype(np.float64)
    if len(seg)<4000: return None
    f=440*2**((m-69)/12); n=1<<int(np.ceil(np.log2(len(seg)*4))); S=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n)); fr=np.fft.rfftfreq(n,1/SR); num=den=0
    for h in (1,2,3):
        w=(fr>f*h*2**(-.7/12))&(fr<f*h*2**(.7/12)); s=S[w]**2
        if s.sum()<=0: continue
        c=(1200*np.log2(fr[w]/(f*h))*s).sum()/s.sum(); num+=c*s.sum(); den+=s.sum()
    return num/den

def analyze(p, y, png=None):
    st = ste(y); t = np.arange(len(st))*.1; act = st[st>st.max()-45]; res = {}
    L,smax,pk,lra,curve = ebu(y); mono = np.repeat(y.mean(1,keepdims=True),2,1); mdrop = loud(mono)-L                      # what a one-speaker phone loses
    ph = sosfilt(butter(4,(300,5000),"band",fs=SR,output="sos"), mono, axis=0); phone = loud(ph)-loud(mono)
    if p.peak is not None:                                                                                        # the written arrival must be the measured one: within 1.5 LU of the loudest three seconds that follow it
        at = lambda s_: float(curve[int(np.clip((s_-1.5)*10,0,len(curve)-1))]); near = max(at(p.peak+q) for q in np.arange(0,3.1,.5)); print(f"  rise {p.rise:.2f}s ({at(p.rise):.1f} LUFS)  climax written {p.peak:.2f}s ({near:.1f}), measured loudest 3 s around {pk:.1f}s ({smax:.1f})")
    tp = 20*np.log10(truepeak(y)); dc = float(np.abs(y.mean(0)).max())
    f,_,S = spectrogram(y.mean(1), SR, nperseg=8192, noverlap=0); P = S.mean(1); T = P.sum()
    band = lambda a,b: 10*np.log10(P[(f>=a)&(f<b)].sum()/T+1e-12)
    bands = [band(*b) for b in ((0,60),(60,150),(150,300),(300,800),(800,2000),(2000,5000),(5000,10000),(10000,20000))]
    # chroma against the score, bar by bar
    ev = [(e[3]["t0"], e[3]["t0"]+e[3]["dur"] if e[2]=="sus" else min(e[3]["tend"],e[3]["t0"]+4), e[3]["m"], e[2]) for e in p.ev if e[2] in ("sus","hit") and not e[3]["inst"].startswith("timp")]
    ff,tt,Z = stft(y.mean(1), SR, nperseg=16384, noverlap=12288); A=np.abs(Z)**2; C=np.zeros((12,A.shape[1])); bad=[]; cs=[]
    pk_ = (A[1:-1]>A[:-2])&(A[1:-1]>=A[2:])&(ff[1:-1]>70)[:,None]&(ff[1:-1]<1400)[:,None]          # refined spectral peaks only
    i,j = np.nonzero(pk_); i+=1; la,lb,lc = (np.log(A[i+d,j]+1e-20) for d in (-1,0,1)); fq=(i+.5*(la-lc)/(la-2*lb+lc-1e-12))*SR/16384
    np.add.at(C, (np.round(69+12*np.log2(fq/440)).astype(int)%12, j), A[i,j])
    end = p.beat(len(y)/SR-p.tail)
    for b in np.arange(0, end-1, p.meter/2):
        a0,a1 = p.T(b)+.15, p.T(b+p.meter/2)+.1; w=(tt>=a0)&(tt<a1); want=np.zeros(12)
        for s,e,m,kd in ev:
            o=max(0,min(e,a1)-max(s,a0-(.6 if kd=="hit" else .3)))
            if o>0: want[m%12]+=o; want[(m+7)%12]+=.12*o; want[(m+4)%12]+=.04*o
        if want.sum()<.3 or not w.any(): continue
        c=C[:,w].mean(1); q=float(np.sqrt(c)@np.sqrt(want)/np.sqrt(c.sum()*want.sum()+1e-12)); cs.append(q)
        off = c[want<=1e-6].sum()/c.sum()
        if off>.12: bad.append((round(float(b/p.meter+1),1), round(float(off),2), "".join("C C# D Eb E F F# G Ab A Bb B".split()[i]+" " for i in np.argsort(-c*(want<=1e-6))[:2]).strip()))
    tun=[]
    for stem in ("cello","violin","flute","flute_x","horn","horns","chS","chA","chT","chB","chD"):
        if stem not in p.rep: continue
        d=p.rep[stem][0]
        for e in p.ev:
            if e[0]==stem and e[3]["dur"]>.9 and e[4] is not None:
                c=f0track(d,e[3]["m"],e[3]["t0"],e[3]["t0"]+e[3]["dur"])
                if c is not None: tun.append((stem,e[3]["m"],round(c)))
    offt=[x for x in tun if abs(x[2])>14]; med=np.median([x[2] for x in tun]) if tun else 0
    dyn = np.percentile(act,95)-np.percentile(act,10)
    ck=clicks(y)
    print(f"  dur {len(y)/SR:.1f}s  {L:.1f} LUFS  TP {tp:.1f} dBTP  dc {dc:.1e}  ST max {smax:.1f}  LRA {lra:.1f}  mono {mdrop:+.1f} phone band {phone:+.1f} LU  first/last 0.5 s {st[:5].mean():.0f}/{st[-5:].mean():.0f}")
    print("  bands dB <60 60-150 -300 -800 -2k -5k -10k 10k+:", " ".join(f"{b:.0f}" for b in bands), f"| chroma match mean {np.mean(cs):.3f} min {min(cs):.2f}; off-score energy bars {bad[:8]}")
    print(f"  solo tuning median {med:+.0f}c, n={len(tun)}, >14c: {offt[:8]} | clicks {ck[:8]}")
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig,ax=plt.subplots(3,1,figsize=(17,12),gridspec_kw=dict(height_ratios=[1.1,1.4,2]))
        ax[0].plot(t,st,c="k",lw=2,label="mix"); 
        for i,(k,(d,w)) in enumerate(p.rep.items()): ax[0].plot(t[:len(ste(d))],ste(d)+L-p.raw,lw=1.6 if k[:2]=="ch" else .9,c=plt.cm.tab20(i%20),label=k)
        ax[0].set_ylim(-62,-8); ax[0].legend(ncol=10,fontsize=7,loc="lower center"); ax[0].set_xlim(0,t[-1]); ax[0].grid(alpha=.3); ax[0].set_title(p.name)
        cols={k:plt.cm.tab20(i%20) for i,k in enumerate(p.rep)}
        for e in p.ev:
            if e[2]=="shot" or e[4] is None: continue
            a=e[3]; d=a["dur"] if e[2]=="sus" else min(a["tend"]-a["t0"],3)
            ax[1].plot([a["t0"],a["t0"]+d],[a["m"]]*2,c=cols[e[0]],lw=2.2,solid_capstyle="butt")
        for b in range(1,int(end/p.meter)+2): ax[1].axvline(p.T(p.bar(b)),c="#ccc",lw=.6); ax[1].text(p.T(p.bar(b)),100,str(b),fontsize=7)
        ax[1].set_xlim(0,t[-1]); ax[1].set_ylim(24,104); ax[1].set_yticks(range(26,104,12))
        f,tt,S=spectrogram(y.mean(1),SR,nperseg=4096,noverlap=2048); m=f<6000; ax[2].pcolormesh(tt,f[m],10*np.log10(S[m]+1e-13),vmin=-118,vmax=-45,cmap="magma",shading="auto"); ax[2].set_yscale("symlog",linthresh=500); ax[2].set_ylim(30,6000)
        ax[0].plot(np.arange(len(curve))*.1+1.5, curve, c="r", lw=1.5, ls="--")
        plt.tight_layout(); plt.savefig(png,dpi=58); plt.close()
    return dict(dur=len(y)/SR, lufs=L, tp=tp, lra=lra, st=smax, peakAt=pk if p.peak is None else p.peak, rise=p.rise, bands=bands, clicks=ck, chroma=float(np.mean(cs)))
