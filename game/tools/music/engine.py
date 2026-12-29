"""Offline sampler + concert hall + mix bus. Everything musical lives in score.py.

Notes are played from recorded samples: every sustained note gets its own dynamic curve, bow/breath
shape, legato join, portamento and (for the non-vibrato cello) a performed vibrato; every struck note
gets velocity layer, brightness and pedal. Stems are then seated in one synthetic hall."""
import json, os, re, zlib
import numpy as np, soundfile as sf
from numba import njit
from scipy.signal import oaconvolve, sosfilt, butter, fftconvolve

SR = 44100
CR = 64                                    # control-rate hop
SMP = os.environ.get("SMP", "smp")
IDX = os.environ.get("IDX", "index.json")
PC = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}

def midi(n):
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", n)
    if not m: raise ValueError("bad note "+n)
    return PC[m[1]] + (m[2]=="#") - (m[2]=="b") + 12*(int(m[3])+1)
def db(x): return 10**(x/20)

# ---------------------------------------------------------------- numba kernels
TAPS, PH = 16, 512
_t = np.arange(-TAPS//2+1, TAPS//2+1)[None,:] - np.arange(PH+1)[:,None]/PH
SINC = (np.sinc(_t*.94)*.94*np.kaiser(2*4096+1, 7.5)[np.clip((_t/(TAPS/2)*4096+4096).round().astype(int),0,8192)]).astype(np.float32)
SINC /= SINC.sum(1, keepdims=True)

@njit(cache=True, fastmath=True, nogil=True)
def resamp(x, pos, sinc):
    n, N = len(pos), x.shape[0]; out = np.zeros((n,2), np.float32)
    for i in range(n):
        p = pos[i]; k = int(np.floor(p)); f = (p-k)*512; j = int(f); w = f-j
        if k < 8 or k > N-10: continue
        a = 0.; b = 0.
        for q in range(16):
            c = sinc[j,q]*(1-w)+sinc[j+1,q]*w
            a += c*x[k-7+q,0]; b += c*x[k-7+q,1]
        out[i,0] = a; out[i,1] = b
    return out

@njit(cache=True, fastmath=True, nogil=True)
def tvlp(x, fc, sr):
    """two cascaded one-pole low-passes with a time-varying cutoff (brightness follows dynamics)"""
    a0=a1=b0=b1=0.; n=len(x)
    for i in range(n):
        g = 1-np.exp(-2*np.pi*fc[i]/sr)
        a0 += g*(x[i,0]-a0); a1 += g*(a0-a1); x[i,0] = a1
        b0 += g*(x[i,1]-b0); b1 += g*(b0-b1); x[i,1] = b1
    return x

@njit(cache=True, fastmath=True, nogil=True)
def limiter(x, ceil, look, rel):
    n=len(x); g=np.ones(n+look, np.float32); cur=1.
    pk=np.maximum(np.abs(x[:,0]),np.abs(x[:,1]))
    need=np.ones(n, np.float32)
    for i in range(n):
        if pk[i]>ceil: need[i]=ceil/pk[i]
    m=np.ones(n, np.float32)                       # sliding minimum over the look-ahead
    dq=np.zeros(n+1, np.int64); h=0; t=0
    for i in range(n+look):
        if i<n:
            while t>h and need[dq[t-1]]>=need[i]: t-=1
            dq[t]=i; t+=1
        j=i-look
        if j>=0:
            while dq[h]<j: h+=1
            m[j]=need[dq[h]]
    for i in range(n):
        cur = min(m[i], cur+(1-cur)*rel); g[i]=cur
    w=look; s=np.ones(n, np.float32)                 # trailing mean keeps the gain smooth (no clicks)
    acc=float(w)
    for i in range(n):
        acc += g[i] - (g[i-w] if i>=w else 1.)
        s[i]=acc/w
    return s

# ---------------------------------------------------------------- sample bank
class Bank:
    def __init__(s):
        s.by = {}; s.c = {}; s.l = {}
        for r in json.load(open(IDX)):
            if r["conf"] < .4 and r["inst"] in ("piano","harp"): continue        # mis-detected extremes
            if r["inst"]=="harp" and r["layer"]<2: continue                             # only a few strings were recorded that softly: the filter makes the pp
            if r["inst"]=="chime" and r["dur"]<4.2: continue
            if r["inst"]=="piano" and r["dur"]<8 and r["midi"]<80: continue
            s.by.setdefault(r["inst"],[]).append(r)
        for q in s.by.values(): q.sort(key=lambda r:(r["midi"], r["file"]))
    def data(s, r):
        f = r["file"]
        if f not in s.c:
            x, sr = sf.read(f"{SMP}/{f}", always_2d=True, dtype="float32")
            x = x - x.mean(0)
            if x.shape[1]==1: x = np.repeat(x,2,1)
            on = max(0, int((r["on"]-.012)*sr)); x = x[on:]
            x = np.concatenate([np.zeros((16,2),np.float32), x*np.minimum(1,np.arange(len(x))/(.003*sr))[:,None].astype(np.float32)])
            if r["inst"] in ("violin","cb","horn","chf","chm","horns","tbn","tuba"):                                   # even out the player's own swells: the score shapes the note
                h = int(.04*sr); e = np.sqrt(np.add.reduceat((x**2).mean(1), np.arange(0,len(x),h))/h)+1e-7; e = np.convolve(np.pad(e,2,"edge"), np.hanning(7)[1:-1]/np.hanning(7).sum(), "valid")
                a, b = int((r["at"]+.12)*sr/h), max(4,int(min(r["end"],r["dur"]-.3)*sr/h)); g = np.ones(len(e))
                if b-a > 8: g[a:b] = np.clip((np.median(e[a:b])/e[a:b])**.65, .5, 2.); g[:a] = g[a]; g[b:] = g[b-1]; x = x*np.interp(np.arange(len(x)), (np.arange(len(g))+.5)*h, g)[:,None].astype(np.float32)
            s.c[f] = (x*(.1/max(r["lev"],1e-5))).astype(np.float32), sr
        return s.c[f]
    def pick(s, inst, m, layer, rr=0, alt=0):
        """nearest sample of that layer; rr alternates bow directions/doubles; alt=1 borrows the neighbour"""
        q = [r for r in s.by[inst] if r["layer"]==layer]; d = min(abs(r["midi"]-m) for r in q); e = min(s.by[inst], key=lambda r:abs(r["midi"]-m))
        if d > abs(e["midi"]-m)+1.5 and d > 2.6: q = [r for r in s.by[inst] if r["layer"]==e["layer"]]     # a hole in this layer: another layer's own note beats a far transposition
        ds = sorted({round(r["midi"]*2)/2 for r in q}, key=lambda k: abs(k-m)); k = ds[0]
        alt = min(alt,len(ds)-1)
        if alt and abs(ds[alt]-m) < 3.6: k = ds[alt]
        q = [r for r in q if round(r["midi"]*2)/2==k]
        return q[rr % len(q)]
    def layers(s, inst): return sorted({r["layer"] for r in s.by[inst]})
    def extend(s, r, need, xf, rng):
        """make the sustain at least `need` source samples long by jumping back to the best-matching
        earlier point (waveform correlation) with a cross-fade; the point varies so no loop is audible"""
        x, sr = s.data(r); n = len(x); f = r["file"]
        if f not in s.l:
            h = int(.02*sr); e = np.sqrt(np.add.reduceat((x**2).mean(1), np.arange(0,n,h))/h)
            s0 = int(min(max(r["at"]+.5, .9), n/sr*.35)*sr); med = np.median(e[s0//h:max(s0//h+5,int(n*.75)//h)])
            ok = np.where(e > med*.55)[0]; s1 = min(ok[-1]*h if len(ok) else n, n) - int(.35*sr)
            w = 25; es = np.convolve(e, np.ones(w)/w, "same")
            s.l[f] = s0, max(s1, s0+int(1.1*sr)), es, h
        s0, s1, es, h = s.l[f]; s1 = min(s1, n-200)
        if need < s1: return x
        w = min(int(xf*sr), (s1-s0)//3); parts = [x[:s1-w]]; tot = s1-w; m = x.mean(1)
        tail = s1-w
        while tot < need+2000:
            ref = m[tail:tail+w]; hay = m[s0:max(s0+w+100, s1-w-int(.8*sr))+w]
            c = fftconvolve(hay, ref[::-1], "valid"); E = np.cumsum(np.concatenate([[0],hay**2]))
            q = c/np.sqrt((E[w:w+len(c)]-E[:len(c)])*(ref**2).sum()+1e-12)
            top = np.argsort(q)[-60:]; top = top[q[top] > q.max()-.08]; j = int(rng.choice(top)); cc = max(0., float(q[j]))
            a = s0+j; t = np.linspace(0,1,w)[:,None]; fi, fo = np.sin(t*np.pi/2), np.cos(t*np.pi/2)
            g = 1/np.sqrt(fi**2+fo**2+2*fi*fo*cc)                       # constant power whatever the correlation
            seg = ((x[tail:tail+w]*fo + x[a:a+w]*fi)*g).astype(np.float32)
            lv = np.clip(es[min(len(es)-1,(tail)//h)]/max(1e-9,es[min(len(es)-1,a//h)]), .7, 1.4)   # match level, ease back
            body = x[a+w:s1-w]*(1+(lv-1)*np.exp(-np.arange(s1-w-a-w)/(1.2*sr)))[:,None].astype(np.float32)
            parts += [seg, body.astype(np.float32)]; tot += w+len(body)
        return np.concatenate(parts)

BANK = None
def bank():
    global BANK
    if BANK is None: BANK = Bank()
    return BANK

# ---------------------------------------------------------------- playing styles
# solo=True: one layer per note (no doubled player), brightness via filter; sections cross-fade layers
STYLE = {
 "cello":  dict(solo=1, rng=30, fc=(2000,8500), vib=(5.35,.17), port=.13, xf=.09, lay=(.30,.46,.68)),
 "violin": dict(solo=1, rng=30, fc=(2900,9500), vib=(5.7,.085),  port=.11, xf=.12, lay=(.60,)),
 "flute":  dict(solo=1, rng=24, fc=(3000,9000), vib=None,       port=.05, xf=.08, lay=()),
 "flute_x":dict(solo=1, rng=24, fc=(3000,9000), vib=None,       port=.05, xf=.08, lay=()),
 "horn":   dict(solo=1, rng=28, fc=(900,5500),  vib=None,       port=.04, xf=.10, lay=(.36,.56,.80)),
 "cb":     dict(solo=1, rng=28, fc=(700,3500),  vib=None,       port=.08, xf=.12, lay=(.60,)),
 "vn":     dict(solo=0, rng=30, fc=(3300,10500), vib=None, port=.06, xf=.40),
 "va":     dict(solo=0, rng=30, fc=(2800,9500), vib=None, port=.06, xf=.40),
 "vc":     dict(solo=0, rng=30, fc=(2200,8000), vib=None, port=.06, xf=.40),
 "vn_tr":  dict(solo=0, rng=30, fc=(2400,9000), vib=None, port=0, xf=.35),
 "va_tr":  dict(solo=0, rng=30, fc=(2200,8000), vib=None, port=0, xf=.35),
 "vc_tr":  dict(solo=0, rng=30, fc=(1800,7000), vib=None, port=0, xf=.35),
 "glass":  dict(solo=1, rng=26, fc=(3000,7000), vib=None, port=0, xf=.50, lay=(.6,)),
 "vox":    dict(solo=1, src="cello", rng=26, fc=(1500,4200), vib=(5.1,.20), port=.22, xf=.30, lay=(.80,), wob=.055, xfd=.6),   # a far choir, see vowels()
 # the recorded choir: women and men, always several samples deep, opening from a covered "oo" to a bright "ah" with the dynamics
 "chf":    dict(solo=0, rng=27, fc=(1500,11000), vib=None, port=.08, xf=.60, lay=(), wob=.030, xfd=.55),
 "chm":    dict(solo=0, rng=27, fc=(1200,10000), vib=None, port=.08, xf=.60, lay=(), wob=.030, xfd=.55),
 "horns":  dict(solo=0, rng=29, fc=(750,7000),   vib=None, port=.04, xf=.35, lay=(), wob=.014, xfd=.16),
 "tbn":    dict(solo=0, rng=30, fc=(500,4200),   vib=None, port=.04, xf=.30, lay=(), wob=.014, xfd=.16),
 "tuba":   dict(solo=0, rng=28, fc=(400,2600),   vib=None, port=0,   xf=.30, lay=(), wob=.010, xfd=.14),
 "harm":   dict(solo=0, src="vn",    rng=26, fc=(150,420),   vib=None, port=.05, xf=.50, xfd=.7),                             # flautando harmonics
}
# long, soft attacks and releases: nothing in this score starts with an edge
ATT = {"vn":.34,"va":.32,"vc":.30,"glass":.9,"violin":.13,"cello":.09,"flute":.10,"flute_x":.12,"horn":.18,"cb":.20,
       "vn_tr":.30,"va_tr":.30,"vc_tr":.28,"vox":.95,"harm":1.3,"chf":.55,"chm":.55,"horns":.20,"tbn":.24,"tuba":.22}
REL = {"vn":.75,"va":.75,"vc":.80,"glass":1.8,"violin":.36,"cello":.36,"flute":.24,"flute_x":.28,"horn":.40,"cb":.7,
       "vn_tr":.6,"va_tr":.6,"vc_tr":.6,"vox":1.6,"harm":1.8,"chf":1.3,"chm":1.3,"horns":.50,"tbn":.50,"tuba":.50}

def smooth(t): t = np.clip(t,0,1); return t*t*(3-2*t)

def sustain(inst, m, t0, dur, dyn, rng, li=None, lo=None, port=False, pout=False, rr=0, alt=0, att=None, rel=None, swell=1., vibs=1., det=0., skip=0., flip=False):
    """one bowed/blown note. dyn: function(time array)->0..1. li/lo: pitch of the note tied in/out by legato.
    returns (start time, stereo array)"""
    S = STYLE[inst]; src = S.get("src",inst); B = bank(); att = att or ATT[inst]; rel = rel or REL[inst]
    xfd = min(S.get("xfd", .12 if S["solo"] else .34), dur*.35)                        # legato overlap
    dmid = float(np.max(dyn(t0+dur*np.array([.15,.4,.6]))))
    if "lay" in S:
        lay = [sum(dmid > k for k in S["lay"])]; have = B.layers(src); lay = [min(have, key=lambda k:abs(k-lay[0]))]
    else: lay = [0,1]
    r0 = B.pick(src, m, lay[0], rr, alt)
    lat = min(r0["at"], .5)*(.75 if li is None else 0)                   # start early so the note *speaks* on the beat
    pre = (xfd/2 if li is not None else lat); n = int((pre+dur+(xfd/2 if lo is not None else rel*2.2))*SR)
    tc = np.arange(0, n+CR, CR)/SR - pre                                 # control time, 0 = written onset
    # --- pitch: slow drift, scoop or portamento, vibrato
    dr = np.interp(tc, np.arange(-1,dur+4,.35), rng.normal(0,S.get("wob",.018 if S["solo"] else .01),int((dur+5)/.35)+1)[:len(np.arange(-1,dur+4,.35))])
    p = dr + det
    pt = S["port"]*(1.7 if port else .55)
    if li is not None and S["port"]:
        d = np.clip(li-m, -4, 4)*(.85 if port else .30); p = p + d*(1-smooth((tc+pt*.5)/pt))
    elif S["solo"] and S["port"]: p = p - (.16+.1*rng.random())*np.exp(-np.maximum(0,tc+pre)/.055)
    if lo is not None and S["port"]:
        d = np.clip(lo-m, -4, 4)*(.50 if pout else .16); p = p + d*smooth((tc-(dur-pt*.6))/pt)
    trem = 0
    if S["vib"]:
        rate, dep = S["vib"]; dep = dep*vibs*(.55+.75*dmid)*(1 if dur>.75 else .55)
        fr = rate*(1+.05*rng.normal())*(1+np.interp(tc,np.arange(-1,dur+4,.5),rng.normal(0,.05,int((dur+5)/.5)+2)[:len(np.arange(-1,dur+4,.5))]))
        dl = min(.42, dur*.28)*(.6 if li is not None else 1)*(.8+.4*rng.random())
        e = smooth((tc-dl*.4)/(dl+.25)); e = e*(1-.45*smooth((tc-dur*.75)/(dur*.3+.05)))*(1+.18*np.sin(2*np.pi*.7*tc+rng.random()*6))
        ph = 2*np.pi*np.cumsum(fr)*CR/SR + rng.random()*6
        p = p + dep*e*np.sin(ph); trem = e*np.sin(ph+.9)*.055*vibs     # bow pressure moves with the hand
    # --- loudness shape (dyn units): every note breathes
    d = dyn(t0+tc)
    k = min(1, dur/1.4)*swell
    if S["solo"]:
        tp = dur*(.42+.1*rng.random()); a0 = (.10 if li is not None else .22)*k; a1 = (.09 if lo is not None else .20)*k
        d = d - a0*(1-smooth(tc/max(tp,.05))) - a1*smooth((tc-tp)/max(dur-tp,.05)) + .05*k
        d = d + np.interp(tc,np.arange(-1,dur+4,.22),rng.normal(0,.010,int((dur+5)/.22)+2)[:len(np.arange(-1,dur+4,.22))])
    else:
        tp = dur*.5; d = d - .08*k*(1-smooth(tc/max(tp,.05))) - .08*k*smooth((tc-tp)/max(dur-tp,.05)) + .035*k
    g = db(-S["rng"]*(1-np.clip(d,.02,1.05))) * (1+trem)
    # --- edges
    if li is not None: g = g*np.sin(np.pi/2*np.clip((tc+pre)/max(xfd,.02),0,1))
    else: g = g*smooth((tc+pre)/att)
    if lo is not None: g = g*np.cos(np.pi/2*np.clip((tc-(dur-xfd/2))/max(xfd,.02),0,1))
    else: g = g*np.where(tc<dur,1,np.exp(-np.maximum(0,tc-dur)/(rel/2.6)))*(1-smooth((tc-dur-rel*1.6)/(rel*.6)))
    ts = np.arange(n); tcs = np.arange(len(tc))*CR
    out = np.zeros((n,2), np.float32); G = np.interp(ts, tcs, g).astype(np.float32)
    dd = np.clip(d,0,1)
    for q, L in enumerate(lay):
        r = B.pick(src, m, L, rr, alt); sr = r["sr"]
        rate = 2**((m+p-r["midi"])/12)*sr/SR
        off = (min(max(r["at"]*1.1,.16), .7) if li is not None else skip)*sr + 16
        pos = off + np.concatenate([[0],np.cumsum(np.interp(ts, tcs, rate))[:-1]])
        x = B.extend(r, int(pos[-1])+64, S["xf"], rng); y = resamp(x, pos, SINC)
        if flip: y = y[:,::-1].copy()                                          # the same singers seen from the other side: width without a chorus effect
        if len(lay) > 1:
            mix = smooth((dd-.34)/.42); w = np.cos(mix*np.pi/2) if q==0 else np.sin(mix*np.pi/2)
            y *= np.interp(ts, tcs, w).astype(np.float32)[:,None]
        out += y
    lo_f, hi_f = S["fc"]; fc = lo_f*(hi_f/lo_f)**np.clip((dd-.1)/.75,0,1) + 1.2*440*2**((m-69)/12)
    out = tvlp(out, np.interp(ts, tcs, np.minimum(fc,16000)).astype(np.float64), SR)
    return t0-pre, out*G[:,None]

HIT = {  # rng dB, brightness (soft, loud) Hz, layer thresholds, damper tau, sustain lift
 "piano": dict(rng=33, fc=(1500,7500), lay=(.62,.90), rel=.60, lift=1.0, slope=-.06, felt=(.016,.45), ring=(1.6,5)),
 "harp":  dict(rng=29, fc=(2500,8000),  lay=(0,0,.82), rel=.9, lift=.0, slope=-.03, felt=(.006,.25), ring=(1.2,3)),
 "glock": dict(rng=30, fc=(3000,8000), lay=(.45,.8), rel=1.4, lift=0, slope=-.12, felt=(.010,.5)),
 "chime": dict(rng=28, fc=(2200,7000),  lay=(), rel=1.2, lift=0, slope=-.08, felt=(.010,.3)),
 "timp":  dict(rng=34, fc=(260,1500),   lay=(.4,.72), rel=.5, lift=0, slope=0),
 "timp_r":dict(rng=34, fc=(260,1500),   lay=(.3,.5,.75), rel=.5, lift=0, slope=0),
 "vc_sp": dict(rng=28, fc=(700,3200),  lay=(.75,), rel=.28, lift=0, slope=0),
 "va_sp": dict(rng=28, fc=(900,3600),  lay=(.75,), rel=.28, lift=0, slope=0),
 "cb_sp": dict(rng=28, fc=(450,2200),   lay=(.75,), rel=.30, lift=0, slope=0),
}
def hit(inst, m, t0, tend, v, rng, rr=0):
    H = HIT[inst]; B = bank(); L = sum(v > k for k in H["lay"]); have = B.layers(inst); L = min(have, key=lambda k:abs(k-L))
    r = B.pick(inst, m, L, rr, 0); x, sr = B.data(r); dur = max(.05, tend-t0); tau = H["rel"]*(1+max(0,(60-m)/40))
    n = int(min((len(x)-20)/sr*2**((r["midi"]-m)/12), dur+tau*7)*SR); ts = np.arange(n)/SR
    y = resamp(x, 16+np.arange(n)*2**((m+rng.normal(0,.012)-r["midi"])/12)*sr/SR, SINC)
    lo, hi = H["fc"]; fc = lo*(hi/lo)**np.clip((v-.12)/.75,0,1)+1.5*440*2**((m-69)/12)
    y = tvlp(y, np.full(n, min(fc,17000.)), SR)
    g = db(-H["rng"]*(1-v) + H["slope"]*(m-60))*(1+H["lift"]*(1-np.exp(-ts/.7)))
    g = g*np.where(ts<dur, 1, np.exp(-np.maximum(0,ts-dur)/tau))
    if "ring" in H: g = g*db(np.minimum(ts*H["ring"][0], H["ring"][1])*np.clip((m-43)/22,0,1))                             # held open: the string sings longer than it would
    if "felt" in H: a, c = H["felt"]; g = g*smooth(ts/a)*(1-c*np.exp(-ts/.035))                  # felt between hammer and string
    k = min(n, int(.4*SR)); g[-k:] *= np.linspace(1,0,k)**1.5
    return t0-(r["at"]*.8 if inst[-3:]=="_sp" else 0), y*g[:,None].astype(np.float32)

def oneshot(path, t0, gain, sr_ratio=1., fc=None, fade=None, rev=False):
    x, sr = sf.read(f"{SMP}/{path}", always_2d=True, dtype="float32"); x = x-x.mean(0)
    if x.shape[1]==1: x = np.repeat(x,2,1)
    n = int((len(x)-20)/sr/sr_ratio*SR); y = resamp(x, 8+np.arange(n)*sr_ratio*sr/SR, SINC)
    y /= np.abs(y).max()+1e-9
    if fc: y = tvlp(y.copy(), np.full(n, float(fc)), SR)
    if fade: k = int(fade*SR); y = y[:k]*np.linspace(1,0,min(k,n))[:,None]**1.3
    if rev: y = y[::-1].copy()
    return t0, (y*gain).astype(np.float32)

# ---------------------------------------------------------------- the hall
def _tail(rt=3.1, seed=7):
    n = int((rt+.5)*SR); rng = np.random.default_rng(seed); W = rng.normal(size=(n,2)); t = np.arange(n)/SR
    F = np.fft.rfft(W, axis=0); f = np.fft.rfftfreq(n, 1/SR); out = np.zeros((n,2))
    cs = [63,125,250,500,1000,2000,4000,8000,16000]; rts = [.95,1.0,.98,.95,.88,.74,.52,.30,.16]; lv = [-9,-4,-1,0,0,-1.5,-4.5,-10,-20]
    lf = np.log2(np.maximum(f,20)/1000)
    for i,(c,r,l) in enumerate(zip(cs,rts,lv)):
        x = lf-np.log2(c/1000); m = np.cos(np.clip(x,-1,1)*np.pi/2)**2
        if i==0: m = np.where(x<0,1,m)
        if i==len(cs)-1: m = np.where(x>0,1,m)
        out += np.fft.irfft(F*np.sqrt(m)[:,None]*db(l), n, axis=0)*np.exp(-6.91*t/(rt*r))[:,None]
    lo = sosfilt(butter(2,220,fs=SR,output="sos"), out.mean(1)); hi = out-sosfilt(butter(2,220,fs=SR,output="sos"),out,axis=0)
    out = hi + (lo*.8)[:,None]*np.array([1,1]) + .45*(sosfilt(butter(2,220,fs=SR,output="sos"),out,axis=0))
    out *= smooth(t/.055)[:,None]                                          # diffuse field builds up after the early part
    out = np.concatenate([np.zeros((int(.022*SR),2)), out]); return (out/np.sqrt((out**2).sum(0).mean())).astype(np.float32)

def _early(x, y, seed=3):
    """image-source early reflections of a 24x34x13 m hall, two outward-angled cardioids, each reflection diffused"""
    Lx,Ly,Lz = 24.,34.,13.; mic = np.array([12.,15.,3.4]); src = np.array([12+x, 15+y, 1.3]); rng = np.random.default_rng(seed)
    n = int(.11*SR); out = np.zeros((n,2)); d0 = np.linalg.norm(src-mic)
    for i in range(-2,3):
        for j in range(-2,3):
            for k in range(-1,2):
                for a in (0,1):
                    for b in (0,1):
                        for c in (0,1):
                            o = abs(2*i-a)+abs(2*j-b)+abs(2*k-c)
                            if o==0 or o>4: continue
                            v = np.array([(1-2*a)*src[0]+2*i*Lx,(1-2*b)*src[1]+2*j*Ly,(1-2*c)*src[2]+2*k*Lz])-mic; r = np.linalg.norm(v)
                            t = (r-d0)/343; s = int(t*SR)
                            if s<1 or s>n-400: continue
                            az = np.arctan2(v[0],v[1]); g = d0/r*.80**o
                            L = int(SR*(.0007+.0011*o)); bl = rng.normal(size=L)*np.hanning(L); bl /= np.sqrt((bl**2).sum())
                            for ch,sg in ((0,-1),(1,1)): out[s+ch*int(4*np.sin(az)):,ch][:L] += bl*g*(.55+.45*np.cos(az-sg*.95))
    out = sosfilt(butter(1,5200,fs=SR,output="sos"), out, axis=0); out = sosfilt(butter(1,140,"high",fs=SR,output="sos"), out, axis=0)
    return out.astype(np.float32)

TAIL = None
# seat: x (m, + = right), y (m in front of the mics), width of the recorded stereo image
SEAT = {"piano":(-1.2,4.5,.75),"harp":(-6,11,.8),"cello":(1.6,4.2,.5),"violin":(-1.8,4.2,.5),"flute":(1.2,7.5,.4),"flute_x":(1.2,7.5,.4),"horn":(-4.5,10,.6),"cb":(5.6,7.5,.5),"vn":(-4.2,6,.8),"vn2":(-2.2,7,.8),"va":(2.0,7,.8),"vc":(4.2,6,.8),"va_sp":(2,7,.8),"vc_sp":(4.2,6,.8),"cb_sp":(5.6,7.5,.5),
 "vn_tr":(-4.2,6,.8),"va_tr":(2,7,.8),"vc_tr":(4.2,6,.8),"glass":(0,8,1.),"glock":(-5,16,1.),"chime":(4,13,1.),"vox":(0,15,1.3),"voxh":(0,16,1.3),"harm":(-1,14,1.3),"chS":(-5.5,15,.62),"chA":(-2,16,.62),"chT":(2.6,16,.62),"chB":(5.5,15,.55),"chD":(0,20,.8),"horns":(-5.5,12,.55),"tbn":(4.5,13,.55),"tuba":(6,13,.4),"wind":(0,14,1.2),"rev":(0,9,1.3),
 "timp":(2,15,.8),"timp_r":(2,16,.8),"perc":(0,16,1.)}

def seat(st, x, y, width, wet):
    """dry stereo stem -> (direct+early, reverb send)"""
    mid, side = st.mean(1), (st[:,0]-st[:,1])/2*width; az = np.arctan2(x,y)
    pan = np.clip(az/1.0,-1,1); gl, gr = np.cos((pan+1)*np.pi/4)*1.414, np.sin((pan+1)*np.pi/4)*1.414
    s = np.stack([(mid+side)*gl,(mid-side)*gr],1); k = int(abs(np.sin(az))*.00035*SR)
    if k: ch = 1 if az<0 else 0; s[k:,ch] = s[:-k,ch].copy()
    s = sosfilt(butter(1, 17000/(1+.05*np.hypot(x,y)), fs=SR, output="sos"), s, axis=0).astype(np.float32)
    er = _early(x,y); e = np.stack([oaconvolve(mid, er[:,c])[:len(mid)] for c in (0,1)],1)
    near = 4.4/max(3.,np.hypot(x,y))
    return s*(.55+.45*near) + e*.62*(.5+.5*wet), s*wet

def hall(send):
    global TAIL
    if TAIL is None: TAIL = _tail()
    s = sosfilt(butter(2,95,"high",fs=SR,output="sos"), send, axis=0)
    x = s*.86 + s[:,::-1]*.14
    return np.stack([oaconvolve(x[:,c], TAIL[:,c])[:len(x)] for c in (0,1)],1)

def _nave(rt=7.4, pre=.080, seed=11):
    """the cathedral: a very long, wide, dark nave that only answers after ~80 ms, so the note itself stays clear"""
    n = int(rt*1.05*SR); rng = np.random.default_rng(seed); t = np.arange(n)/SR; out = np.zeros((n,2))
    F = np.fft.rfft(rng.normal(size=(n,2)), axis=0); f = np.maximum(np.fft.rfftfreq(n,1/SR),20); lf = np.log2(f/1000)
    for c,r,l in ((125,.72,-9),(250,.88,-3.5),(500,1.,-.5),(1000,1.,0),(2000,.80,-2),(4000,.50,-7),(8000,.27,-14)):
        m = np.cos(np.clip(lf-np.log2(c/1000),-1,1)*np.pi/2)**2
        out += np.fft.irfft(F*np.sqrt(m)[:,None]*db(l), n, axis=0)*np.exp(-6.91*t/(rt*r))[:,None]
    out *= smooth(t/.30)[:,None]**.7; out = np.concatenate([np.zeros((int(pre*SR),2)), out])          # blooms instead of striking
    return (out/np.sqrt((out**2).sum(0).mean())).astype(np.float32)
NAVE = None
def nave(send, drift=True):
    global NAVE
    if NAVE is None: NAVE = _nave()
    s = sosfilt(butter(2,150,"high",fs=SR,output="sos"), send, axis=0); s = s*.7+s[:,::-1]*.3
    y = np.stack([oaconvolve(s[:,c], NAVE[:,c])[:len(s)] for c in (0,1)],1); return wow(y, 7, .23, 5) if drift else y

def octave_up(x, L=.15, seed=2):
    """grains read at double speed: the same chord an octave higher, already blurred"""
    L = int(L*SR)//4*4; h = L//4; w = np.hanning(L)[:,None]; rng = np.random.default_rng(seed); out = np.zeros_like(x); k = np.arange(L)
    for i in range(L+500, len(x)-L-500, h): out[i:i+L] += w*x[i-L+2*k+int(rng.integers(-300,300))]*.5
    return out
def shimmer(tail):
    """light above the loud chords only: octave-up of the cathedral's own answer, sent through the nave a second time"""
    y = octave_up(tail); y = sosfilt(butter(2,(700,5200),"band",fs=SR,output="sos"), y, axis=0); e = 10*np.log10(np.convolve((tail[::441]**2).mean(1), np.hanning(201)/100, "same")+1e-12)
    g = smooth((e-e.max()+13)/11); return nave(y*np.interp(np.arange(len(y)), np.arange(len(g))*441, g)[:,None], False)
def swellroom(room, dry, depth=3.):
    """the room steps back while the music speaks and blooms when it breathes"""
    e = 10*np.log10(np.convolve((dry[::441]**2).mean(1), np.hanning(81)/40, "same")+1e-12); r = np.percentile(e, 90)
    g = db(-depth*smooth((e-r+16)/16)); return room*np.interp(np.arange(len(room)), np.arange(len(g))*441, g)[:,None]

def wow(x, cents=3.2, rate=.41, seed=1, flutter=.5):
    """tape: slow periodic wow, slower random drift, a trace of flutter (peak deviation about 2 x `cents`)"""
    n = len(x); t = np.arange(0,n+64,64)/SR; rng = np.random.default_rng(seed); k = np.arange(0,t[-1]+4,2.3)
    c = cents*np.sin(2*np.pi*rate*t+rng.random()*6) + np.interp(t,k,rng.normal(0,cents*.55,len(k))) + flutter*np.sin(2*np.pi*6.3*t)
    c -= c.mean(); d = np.cumsum(2**(c/1200)-1)*64; d -= np.linspace(d[0],d[-1],len(d))
    pos = np.arange(n)+np.interp(np.arange(n), t*SR, d)+16
    return resamp(np.concatenate([np.zeros((16,2)),x,np.zeros((64,2))]).astype(np.float32), pos, SINC)

def vowels(x, high=False):
    """bowed strings -> voices: two singers' vocal tracts (left/right slightly different), 'oo' when soft opening to 'ah' when it swells"""
    e = np.sqrt(np.convolve((x[::64]**2).mean(1), np.hanning(400)/200, "same")+1e-12); ref = np.percentile(e, 97)+1e-9
    a = np.interp(np.arange(len(x)), np.arange(len(e))*64, smooth((20*np.log10(e/ref)+15)/15))[:,None]; out = np.zeros_like(x)
    def res(y,f,bw): w=2*np.pi*f/SR; al=np.sin(w)*bw/f/2; return sosfilt(np.array([[al,0,-al,1+al,-2*np.cos(w),1-al]])/(1+al), y, axis=0)
    f1 = 1.75 if high else 1.
    for ch,k in ((0,1.),(1,1.07)):
        y = x[:,ch:ch+1]
        oo = res(y,340*k*f1,170*f1)+.40*res(y,830*k*f1**.5,150)+.05*res(y,2650*k,300)
        ah = .85*res(y,690*k*f1**.4,180)+.55*res(y,1130*k*f1**.3,170)+.20*res(y,2800*k,320)+.08*res(y,3600*k,400)
        out[:,ch:ch+1] = oo*(1-a)+ah*a+.04*y+.22*sosfilt(butter(1,430*f1,fs=SR,output="sos"), y, axis=0)
    return out.astype(np.float32)

# ---------------------------------------------------------------- eq + master
def shelf(x, f, g, high=True, q=.7):
    A=10**(g/40); w=2*np.pi*f/SR; c,s=np.cos(w),np.sin(w); al=s/(2*q); r=2*np.sqrt(A)*al; k=1 if high else -1
    b=[A*((A+1)+k*(A-1)*c+r),-2*k*A*((A-1)+k*(A+1)*c),A*((A+1)+k*(A-1)*c-r)]; a=[(A+1)-k*(A-1)*c+r,2*k*((A-1)-k*(A+1)*c),(A+1)-k*(A-1)*c-r]
    return sosfilt(np.array([[*b,*a]])/a[0], x, axis=0)
def bell(x, f, g, q=1.):
    A=10**(g/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); c=np.cos(w); a0=1+al/A
    return sosfilt(np.array([[1+al*A,-2*c,1-al*A,a0,-2*c,1-al/A]])/a0, x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o,f,"high",fs=SR,output="sos"), x, axis=0)

def loud(x):
    import pyloudnorm; return pyloudnorm.Meter(SR).integrated_loudness(x)
def truepeak(x):
    from scipy.signal import resample_poly
    return max(np.abs(resample_poly(x[i:i+SR*10+200],4,1,axis=0)).max() for i in range(0,len(x),SR*10))
def ebu(x):
    """EBU R128 / Tech 3342: integrated, maximum short-term (3 s), its centre in seconds, loudness range, and the short-term curve (every .1 s, centred)"""
    import pyloudnorm; y = np.asarray(x, np.float64)
    for f in pyloudnorm.Meter(SR)._filters.values(): y = np.stack([f.apply_filter(y[:,c]) for c in (0,1)],1)
    h = SR//10; e = np.add.reduceat((y**2).sum(1), np.arange(0,len(y)//h*h,h))/h; c = np.concatenate([[0],np.cumsum(e)]); L = lambda v: -.691+10*np.log10(v+1e-12)
    m = (c[4:]-c[:-4])/4; g = m[L(m)>-70]; I = L(g[L(g)>L(g.mean())-10].mean()); st = (c[30:]-c[:-30])/30
    q = st[L(st)>-70]; q = L(q[L(q)>L(q.mean())-20]); return float(I), float(L(st.max())), float((np.argmax(st)+15)*.1), float(np.percentile(q,95)-np.percentile(q,10)), L(st)

def ride(x, tl):
    """mix automation: a slow hand (~5 s) brings the short-term loudness towards the written plan, tl = (times, LUFS). It never moves fast enough to pump"""
    c = ebu(x)[4]; t = np.arange(len(c))*.1+1.5; w = np.hanning(53); w /= w.sum(); g = np.clip(.9*(np.interp(t, *tl)-c), -12, 14)
    q = c > c.max()-46; g = np.interp(t, t[q], g[q]); g = np.convolve(np.pad(g,26,"edge"), w, "valid"); return x*db(np.interp(np.arange(len(x))/SR, t, g))[:,None]

def master(x, lufs=None, st=None, plan=None, ceil=-1.7):
    """real dynamics: the loudest three seconds are set to `st`, everything else follows the score and the written loudness plan. The only
    other processing is a true-peak limiter that catches a few strokes.  (lufs: one-shots)"""
    x = hp(x, 30, 3); low = sosfilt(butter(1,120,fs=SR,output="sos"), x, axis=0); x = x-low*.7+low.mean(1,keepdims=True)*.7               # basses to the centre
    if st is None: x = x*db(lufs-loud(x))
    else:
        x = x*db(st-ebu(x)[1])
        if plan is not None:
            for _ in range(2): x = ride(x, plan)
        x = x*db(st-ebu(x)[1])
    info = {}
    for _ in range(2):
        s = limiter(x.astype(np.float32), db(ceil-.25), int(.006*SR), 1-np.exp(-1/(.20*SR))); y = x*s[:,None]
        x = x*db((lufs-loud(y)) if st is None else (st-ebu(y)[1]))
    g = -20*np.log10(np.minimum.reduceat(s, np.arange(0,len(s),4410))); info.update(limit_max=round(float(g.max()),1), limit_over1=round(float((g>1).mean()*100),1)); y = x*s[:,None]
    tp = truepeak(y)
    if tp > db(ceil): y = y*(db(ceil)/tp)
    return y.astype(np.float32), info
