"""Measure every sample we use (true pitch, level, attack latency, noise) -> index.json.
File names in the libraries follow three different octave conventions, so the name only gives the
pitch class; octave and cents come from the audio."""
import sys, os, re, json, glob
import numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor

ROOT = os.environ.get("SMP", "smp")
V, C, K = f"{ROOT}/vsco/", f"{ROOT}/vcsl/", f"{ROOT}/cello/"
S = f"{ROOT}/sso/Sonatina Symphonic Orchestra/Samples-looped/"                                  # not Samples/Horns: those carry another licence
# instrument -> (glob, regex giving note + layer, layer order soft->loud, midi search range)
SETS = {
 "cello":  (K+"Samples/sus/*.wav",                       r"/([A-G]b?)\d_(\w+)_([dg])\.wav", ["p","mp","mf","f"], (34,82)),
 "vc":     (V+"Strings/Cello Section/susvib/*.wav",       r"_([A-G]#?)\d_(v\d)",  ["v1","v3"], (34,72)),
 "vc_tr":  (V+"Strings/Cello Section/trem/*.wav",         r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (34,72)),
 "va":     (V+"Strings/Viola Section/susvib/*.wav",       r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (46,88)),
 "va_tr":  (V+"Strings/Viola Section/trem/*.wav",         r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (46,88)),
 "vn":     (V+"Strings/Violin Section/susVib/*.wav",      r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (53,100)),
 "vn_tr":  (V+"Strings/Violin Section/Trem/*.wav",        r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (53,100)),
 "violin": (V+"Strings/Solo Violin/Arco Vib/*.wav",       r"_([A-G]#?)\d_([pf])", ["p","f"], (53,103)),
 "cb":     (V+"Strings/Solo Contrabass/SusVib/*.wav",     r"_([A-G]#?)\d_(v\d)",  ["v1","v3"], (22,62)),
 "horn":   (V+"Brass/F Horn/sus/*.wav",                   r"_([A-G]#?)\d_(v\d)",  ["v1","v2","v3","v4"], (30,80)),
 "flute":  (V+"Woodwinds/Flute/susvib/*.wav",             r"_([A-G]#?)\d_(v\d)",  ["v1"], (57,100)),
 "flute_x":(V+"Woodwinds/Flute/expvib/*.wav",             r"_([A-G]#?)\d_(v\d)",  ["v1"], (57,100)),
 "piano":  (C+"Chordophones/Zithers/Grand Piano, Steinway B/Sus/*.wav", r"_([A-G]#?)\d_(vl\d)", ["vl2","vl3","vl4"], (20,110)),
 "harp":   (C+"Chordophones/Composite Chordophones/Concert Harp/*.wav", r"_([A-G]#?)\d_([a-z]+)", ["p","mp","mf","f"], (22,106)),
 "glass":  (C+"Idiophones/Friction Idiophones/Wine Glasses/Sustains/*/*.wav", r"_([A-G]#?)\d_(\w+?)_", ["Slow","Fast"], (55,90)),
 "glock":  (C+"Idiophones/Struck Idiophones/Glockenspiel/*.wav", r"_(soft|medium|loud)_([A-G]#?)\d", ["soft","medium","loud"], (76,112)),
 "chime":  (C+"Idiophones/Struck Idiophones/Hand Chimes/*.wav",  r"sus_([A-G]#?)\d_(r\d+)", ["r01"], (48,92)),
 "vc_sp":  (V+"Strings/Cello Section/spic/*.wav",         r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (34,72)),
 "va_sp":  (V+"Strings/Viola Section/spic/*.wav",         r"_([A-G]#?)\d_(v\d)",  ["v1","v2"], (46,88)),
 "cb_sp":  (V+"Strings/Solo Contrabass/Spic/*.wav",       r"_([A-G]#?)\d_(v\d)",  ["v1","v3"], (22,62)),
 "chf":    (S+"Chorus/chorus-female-*.wav",                r"-([a-g]#?)\d()\.wav", [""], (64,87)),
 "chm":    (S+"Chorus/chorus-male-*.wav",                  r"-([a-g]#?)\d()\.wav", [""], (40,69)),
 "horns":  (S+"Horns/horns-sus-*.wav",                     r"-([a-g]#?)\d()\.wav", [""], (38,72)),
 "tbn":    (S+"Trombones/trombones-sus-*.wav",             r"-([a-g]#?)\d()\.wav", [""], (38,78)),
 "tuba":   (S+"Tuba/tuba-sus-*.wav",                       r"-([a-g]#?)\d()\.wav", [""], (26,57)),
 "timp":   (C+"Membranophones/Struck Membranophones/Timpani 1/Hit/*.wav", r"Timpani(\d)_Hit_(v\d)", ["v2","v3","v4"], (34,62)),
 "timp_r": (C+"Membranophones/Struck Membranophones/Timpani 1/Roll/*.wav", r"Timpani(\d)_Roll_(v\d)", ["v2","v3","v4","v5"], (34,62)),
}
KETTLE = {1:(40.8,43),2:(46,48.2),3:(48.6,50.2),4:(51.5,53),5:(54,55.4)}                      # where the principal mode of each timpano lies
PC = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def pc(n): n = n[0].upper()+n[1:]; return (PC[n[0]] + (n[1:]=="#") - (n[1:]=="b")) % 12
def hz(m): return 440*2**((m-69)/12)

def salience(x, sr, f):
    """harmonic-sum salience of f0 candidates f (Hz) on a windowed frame"""
    n = 1<<int(np.ceil(np.log2(len(x)*4)))
    S = np.abs(np.fft.rfft(x*np.hanning(len(x)), n)); fr = sr/n
    out = np.zeros(len(f))
    for h in range(1, 13):
        b = f*h/fr; ok = b < len(S)-2; i = b[ok].astype(int); a = b[ok]-i
        out[ok] += (S[i]*(1-a)+S[i+1]*a)*0.86**(h-1)
        b2 = f*(h-.5)/fr; ok = b2 < len(S)-2; i = b2[ok].astype(int)
        out[ok] -= .45*S[i]*0.86**(h-1)          # energy between harmonics speaks against f (octave errors)
    return out

def f0_auto(x, sr, f):
    """refine around f by normalised autocorrelation with parabolic peak, +-60 cents"""
    n = len(x); F = np.fft.rfft(x, 2*n); r = np.fft.irfft(np.abs(F)**2)[:n]
    e = np.cumsum(x**2); tot = e[-1]
    k = max(1, int(min(6, (n*0.35)/(sr/f))))      # k-th period => finer
    lo, hi = int(k*sr/(f*2**(60/1200))), int(k*sr/(f*2**(-60/1200)))+2
    if hi >= n-2: return f, 0
    lags = np.arange(lo, hi)
    norm = np.sqrt((e[n-1-lags])*(tot-e[lags-1]+1e-20))
    q = r[lags]/norm; j = int(np.argmax(q))
    if 0 < j < len(q)-1:
        a,b,c = q[j-1:j+2]; d = .5*(a-c)/(a-2*b+c+1e-20)
    else: d = 0
    return k*sr/(lags[j]+d), float(q[j])

def one(a):
    inst, path = a
    g, rx, layers, (mlo, mhi) = SETS[inst]
    x, sr = sf.read(path, always_2d=True); m = x.mean(1); m = m-m.mean()
    if np.sqrt((m**2).mean()) < .25*np.sqrt((x**2).mean()): m = x[:,0]-x[:,0].mean()
    M = re.search(rx, path.replace("\\","/")); a1, a2 = M.group(1), M.group(2)
    note, lay = (a2, a1) if inst=="glock" else (a1, a2)
    h = int(sr*.005); env = np.sqrt(np.add.reduceat(m**2, np.arange(0,len(m),h))/h)
    pk = env.max(); on = int(np.argmax(env > pk*.03)); on_t = on*h/sr
    st = inst in ("piano","harp","glock","chime","timp","vc_sp","va_sp","cb_sp")
    if st: a0, a1_ = on_t+.08, min(on_t+(.45 if inst in("glock",) else 1.0), len(m)/sr)
    else:  a0, a1_ = on_t+.6, min(on_t+(6. if inst in ("chf","chm") else 2.6), len(m)/sr-.2)
    if inst[-3:]=="_sp": a0, a1_ = on_t+.02, min(on_t+.4, len(m)/sr)
    seg = m[int(a0*sr):int(a1_*sr)]
    if len(seg) < 4000: seg = np.pad(seg, (0,4000-len(seg)))
    cand = np.arange(mlo, mhi+1) if inst.startswith("timp") else np.array([k for k in range(mlo,mhi+1) if k%12==pc(note)])
    best = None
    if inst.startswith("timp"):
        n=1<<18; S=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n)); f=np.arange(len(S))*sr/n
        lo,hi=KETTLE[int(note)]; w=(f>hz(lo))&(f<hz(hi)); F0=float((f[w]*S[w]**2).sum()/(S[w]**2).sum()); conf=1     # the fifth above is often louder: listen for the principal tone
    elif inst in ("glock","chime","glass"):          # inharmonic: strongest low partial near a candidate
        n=1<<18; S=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n)); f=np.arange(len(S))*sr/n
        sc=[]
        for c in cand:
            w=(f>hz(c-.6))&(f<hz(c+.6)); i=np.argmax(S[w]); sc.append((S[w][i],f[w][i]))
        F0=max(sc)[1]; conf=1
    else:
        W=int(sr*.35); s=np.zeros(len(cand))
        for st0 in range(0,max(1,len(seg)-W),W//2):
            v=salience(seg[st0:st0+W],sr,np.array([hz(c+d) for c in cand for d in(-.4,-.2,0,.2,.4)])).reshape(-1,5).max(1)
            s+=v/(np.abs(v).max()+1e-12)
        c=cand[int(np.argmax(s))]
        fs=[]; W=int(sr*max(.09, 8/hz(c)))
        for st0 in range(0,max(1,len(seg)-W),W//2):
            f,q=f0_auto(seg[st0:st0+W],sr,hz(c)); fs.append((f,q))
        fs=np.array(fs); w=fs[:,1]>np.percentile(fs[:,1],25)-1e-9
        F0=float(np.exp(np.median(np.log(fs[w,0])))); conf=float(np.median(fs[:,1]))
    midi=69+12*np.log2(F0/440)
    if inst in ("chf","chm"):                     # many singers, no single period: take the centre of gravity of the first partials
        W=int(.6*sr); q=[]; fr=np.arange((1<<17)+1)*sr/(1<<18)
        for a in range(0,len(seg)-W,W//2):
            P=np.abs(np.fft.rfft(seg[a:a+W]*np.hanning(W),1<<18))**2
            for h_ in (1,2,3): w=(fr>F0*h_*2**(-.8/12))&(fr<F0*h_*2**(.8/12)); q.append(((1200*np.log2(fr[w]/F0/h_)*P[w]).sum(),P[w].sum()))
        q=np.array(q); midi+=q[:,0].sum()/q[:,1].sum()/100
    # level: median rms of the sustained part (struck: rms of first 0.6 s)
    i0=int((on_t+(.0 if st else .5))*sr); lev=float(np.sqrt((m[i0:i0+int(sr*((.25 if inst[-3:]=='_sp' else .6) if st else 2))]**2).mean()))
    ref=float(np.median(env[int((on_t+.4)/.005):int((on_t+2)/.005)+1])) if not st else pk
    at=int(np.argmax(env>ref*.5))*.005                                 # time to -6 dB of the body
    end=len(env)-int(np.argmax(env[::-1]>ref*(.25 if not st else .002))); 
    noise=float(np.percentile(env[max(0,len(env)-40):],20)); pre=float(np.median(env[:max(1,on-2)])) if on>4 else 0.
    return dict(inst=inst,file=os.path.relpath(path,ROOT),name=note,layer=layers.index(lay) if lay in layers else -1,midi=round(float(midi),3),
      conf=round(conf,3),sr=sr,ch=x.shape[1],dur=round(len(m)/sr,3),on=round(on_t,3),at=round(at,3),end=round(end*.005,3),
      lev=lev,peak=float(np.abs(x).max()),tail=noise,dc=float(x.mean()))

def octaves(rows):
    """second opinion from the file name: within one struck instrument the naming convention is constant, so a
    sample that disagrees with the others was mis-heard (very high strings) -> look for its peak where it belongs"""
    name=lambda r: re.search(r"([A-G])([#b]?)(-?\d)", os.path.basename(r["file"])); out=[]
    for inst in ("piano","harp","glock","chime"):
        q=[r for r in rows if r["inst"]==inst]; want=[pc(name(r)[1]+name(r)[2])+12*(int(name(r)[3])+1) for r in q]
        off=12*round(float(np.median([r["midi"]-w for r,w in zip(q,want)]))/12)
        for r,w in zip(q,want):
            if abs(r["midi"]-w-off)<.7: continue
            x,sr=sf.read(os.path.join(ROOT,r["file"]),always_2d=True); a=int((r["on"]+.02)*sr); y=x[a:a+int(.8*sr)].mean(1); n=1<<18
            S=np.abs(np.fft.rfft(y*np.hanning(len(y)),n)); f=np.arange(len(S))*sr/n; k=(f>hz(w+off-.7))&(f<hz(w+off+.7)); was=r["midi"]
            r["midi"]=round(float(69+12*np.log2(f[k][np.argmax(S[k])]/440)),3); r["conf"]=1.; out.append((os.path.basename(r["file"]),was,r["midi"]))
    for r in rows:                               # lowest piano strings: tune by the 2nd and 3rd partial, which is what the ear hears there
        if r["inst"]!="piano" or r["midi"]>40: continue
        x,sr=sf.read(os.path.join(ROOT,r["file"]),always_2d=True); a=int((r["on"]+.1)*sr); y=x[a:a+int(1.6*sr)].mean(1); n=1<<19
        S=np.abs(np.fft.rfft(y*np.hanning(len(y)),n)); f=np.arange(len(S))*sr/n; d=[]
        for h in (2,3):
            c=1200*np.log2(np.maximum(f,1)/(hz(r["midi"])*h)); k=abs(c)<45; d.append(c[k][np.argmax(S[k])])
        r["midi"]=round(r["midi"]+float(np.mean(d))/100,3); out.append((os.path.basename(r["file"]),"retuned %+.0f c"%np.mean(d),r["midi"]))
    return out

if __name__=="__main__":
    jobs=[(i,f.replace("\\","/")) for i,s in SETS.items() for f in sorted(glob.glob(s[0]))]
    with ProcessPoolExecutor(2) as ex: r=list(ex.map(one,jobs,chunksize=6))
    print("re-heard:", *octaves(r), sep="\n  ")
    json.dump(r,open(sys.argv[1] if len(sys.argv)>1 else "index.json","w"))
    print(len(r))
