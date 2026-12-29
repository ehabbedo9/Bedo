"""Score notation -> performance -> mix.   Tokens: note/beats, r/beats rest, [D3 A3]/2 chord, '|' bar check.
prefix ~ portamento into the note, ^ new bow; {Bb4 C5}A4/1 grace notes; suffix , breath after, + - louder/softer, ! accent.
Lines are legato by default. dyn strings are 'beat:level ...' relative to the start of the line."""
import re, json, zlib
import numpy as np
from engine import *

DYN = dict(ppp=.14, pp=.24, p=.35, mp=.46, mf=.58, f=.72, ff=.86, n=.03)
TOK = re.compile(r"([~^]*)(\{[^}]*\})?(\[[^\]]*\]|r|[A-G][#b]?\d)/([\d.:]+)([+\-!,]*)")
def num(s): a = s.split(":"); return float(a[0])/(float(a[1]) if len(a)>1 else 1)
def curve(s):
    if isinstance(s,(int,float)): return [(0.,float(s))]
    if s in DYN: return [(0.,DYN[s])]
    if ":" not in s: return [(0.,float(s))]
    r = []
    for w in s.split(): b,v = w.split(":"); r.append((float(b), DYN.get(v) if v in DYN else float(v)))
    return r

def parse(text, at, meter, where=""):
    out = []; b = at
    for w in re.findall(r"\||[~^]*(?:\{[^}]*\})?(?:\[[^\]]*\]|r|[A-G][#b]?\d)/[\d.:]+[+\-!,]*|\S+", text):
        if w=="|":
            if abs((b/meter)-round(b/meter))>1e-3: raise ValueError(f"{where}: bar line at beat {b} (bar {b/meter+1:.3f})")
            continue
        m = TOK.fullmatch(w)
        if not m: raise ValueError(f"{where}: cannot read '{w}'")
        d = num(m[4]); ps = [] if m[3]=="r" else [midi(x) for x in m[3].strip("[]").split()]
        out.append(dict(b=b, d=d, p=ps, port="~" in m[1], bow="^" in m[1], gr=[midi(x) for x in (m[2] or "{}")[1:-1].split()],
                        acc=.05*m[5].count("+")-.05*m[5].count("-")+.10*m[5].count("!"), br="," in m[5]))
        b += d
    return out, b

class Piece:
    def __init__(s, name, bpm, meter=4, lufs=-20, lead=.25, end=None, breaths=(), tempo=None, arc=None, loop=True, loopIn=0, kbps=96, tail=3.2, comp=1.6, wet=1., dream=.42, veil=None, ride=0.):
        s.name, s.meter, s.lufs, s.lead, s.loop, s.kbps, s.tail, s.comp, s.wet = name, meter, lufs, lead, loop, kbps, tail, comp, wet
        s.dream, s.veil, s.ride = dream, veil, ride; s.rng = np.random.default_rng(zlib.crc32(name.encode())); s.ev = []; s.mixd = {}; s.arc = arc or [(0,0)]; s.end = end; s.loopIn = loopIn
        N = 1200; q = np.arange(0, N, .125); t = [(0,bpm)]+[tuple(x) for x in (tempo or [])]
        v = np.interp(q, [a for a,_ in t], [c for _,c in t])
        for x in breaths:                                    # (beat, depth, width): the music leans back into a phrase end
            b,dep,w = (x if isinstance(x,tuple) else (x,.10,1.3)); dep *= 1.25; v *= 1-dep*np.exp(-((q-b)/w)**2*np.where(q>b,3.2,1.))
        k = np.interp(q, np.arange(0,N,3), s.rng.normal(0,.012,N//3)[:len(np.arange(0,N,3))]); v *= 1+k
        s._q, s._t = q, np.concatenate([[0],np.cumsum(.125*60/v)[:-1]])
    def bar(s, n, beat=0): return (n-1)*s.meter+beat
    def T(s, b): return s.lead+np.interp(b, s._q, s._t)
    def beat(s, t): return np.interp(np.asarray(t)-s.lead, s._t, s._q)
    def dynf(s, at, d):
        c = curve(d); bs = [at+b for b,_ in c]; vs = [v for _,v in c]; ab = [s.bar(b) for b,_ in s.arc]; av = [v for _,v in s.arc]
        def f(t): b = s.beat(t); return np.interp(b, bs, vs)+np.interp(b, ab, av)
        return f
    def mix(s, **k):                                          # stem=(gain dB, wet)
        for a,v in k.items(): s.mixd[a] = v
    def line(s, inst, bar, text, dyn="p", stem=None, thick=1, halo=None, vibs=1., swell=1., gain=0., late=0., leg=True, jit=None, att=None, rel=None, det=0., beat=0):
        at = s.bar(bar, beat); ns,_ = parse(text, at, s.meter, f"{s.name}/{inst}@{bar}"); f = s.dynf(at, dyn); rng = s.rng
        solo = STYLE[inst]["solo"] and inst!="vox"; j = jit if jit is not None else (.011 if solo else .015); stem = stem or inst; rr = int(rng.integers(0,2))
        # expand graces, find onsets
        L = []
        for i,n in enumerate(ns):
            if not n["p"]: L.append(None); continue
            t0 = s.T(n["b"])+rng.normal(0,j)*(.5 if i==0 else 1)+late; t1 = s.T(n["b"]+n["d"])+late
            if n["gr"]:
                g = .085; tt = t0-g*len(n["gr"])*.7
                for k,p in enumerate(n["gr"]): L.append(dict(p=[p],t0=tt+k*g,t1=tt+(k+1)*g,acc=-.05,port=False,bow=False,br=False,b=n["b"],grace=1))
                t0 = tt+len(n["gr"])*g
            L.append(dict(p=n["p"],t0=t0,t1=t1,acc=n["acc"],port=n["port"],bow=n["bow"],br=n["br"],b=n["b"]))
        for i,n in enumerate(L):
            if n is None: continue
            nx = L[i+1] if i+1<len(L) else None; pv = L[i-1] if i else None
            mono = len(n["p"])==1
            tie = lambda a,b: leg and a is not None and b is not None and len(a["p"])==len(b["p"])==1 and a["p"]!=b["p"] and not b["bow"] and not a["br"]
            li = pv["p"][0] if tie(pv,n) else None; lo = nx["p"][0] if tie(n,nx) else None
            t1 = nx["t0"] if nx else n["t1"]
            if n["br"]: t1 -= min(.38,.26*(t1-n["t0"]))
            elif lo is None and nx: t1 -= (.03 if solo else -.05)
            if li is None: rr += 1
            ff = (lambda t,a=n["acc"]: f(t)+a)
            for p in n["p"]:
                a = dict(inst=inst, m=p, t0=n["t0"], dur=max(.07,t1-n["t0"]), dyn=ff, li=li, lo=lo, port=n["port"], pout=bool(nx and nx["port"]), rr=rr, swell=swell, vibs=vibs, att=att, rel=rel, det=det)
                if inst=="vox": stem = "voxh" if p>=66 else "vox"
                s.ev.append((stem, gain, "sus", a, n["b"]))
                for k in range(1,thick): s.ev.append((stem, gain-2.5, "sus", {**a, "alt":1, "rr":rr+k, "t0":a["t0"]+(.012+.01*rng.random() if inst!="vox" else .25*rng.random()), "det":det+(.045 if inst!="vox" else .05+.03*k)*(-1)**k}, None))
                if halo: s.ev.append((halo[0]+"_h", halo[1], "sus", {**a, "inst":halo[0], "t0":a["t0"]+.01, "swell":.6}, None))
    def keys(s, inst, bar, text, dyn="p", ped="bar", stem=None, roll=.022, gain=0., voice=0., late=0., jit=.008, top=.05, beat=0, finger=False, wave=None):
        """struck/plucked. ped: 'bar', 'half', 'ring', None or list of absolute pedal-change beats"""
        at = s.bar(bar,beat); ns,end = parse(text, at, s.meter, f"{s.name}/{inst}@{bar}"); f = s.dynf(at, dyn); rng = s.rng; stem = stem or inst
        if ped=="bar": P = np.arange(0, end+s.meter*2, s.meter)
        elif ped=="half": P = np.arange(0, end+s.meter*2, s.meter/2)
        elif isinstance(ped,(list,tuple,np.ndarray)): P = np.array(sorted(ped)+[1e9])
        else: P = None
        for n in ns:
            if not n["p"]: continue
            t0 = s.T(n["b"])+rng.normal(0,jit)+late; v = float(f(np.array([t0]))[0])+n["acc"]+voice+(wave[1]*np.sin(2*np.pi*(n["b"]-at)/wave[0]-.6) if wave else 0)
            e = n["b"]+n["d"]
            if ped=="ring": t1 = t0+30
            elif P is None: t1 = s.T(e)
            else: k = P[P>n["b"]+.02]; t1 = s.T(max(e if finger else 0, k[0] if len(k) else e))+.05
            for k,g in enumerate(n["gr"]): s.ev.append((stem,gain,"hit",dict(inst=inst,m=g,t0=t0-.075*(len(n["gr"])-k),tend=t1,v=v-.10,rr=k),n["b"]))
            ps = sorted(n["p"]); q = len(ps)
            for k,p in enumerate(ps):
                r = roll*(k/(q-1))*max(1,(q-1)/2) if q>1 else 0
                vv = v+(top if k==q-1 and q>1 else (-.03 if q>1 else 0))+rng.normal(0,.014)
                s.ev.append((stem,gain,"hit",dict(inst=inst,m=p,t0=t0+r+(rng.normal(0,.003) if q>1 else 0),tend=t1,v=float(np.clip(vv,.05,1)),rr=int(rng.integers(0,2))),n["b"]))
    def shot(s, stem, path, bar, beat=0, gain=0., **k):
        s.ev.append((stem, gain, "shot", dict(path=path, t0=s.T(s.bar(bar,beat)), **k), None))

    def rev(s, bar, chord, dur=2.6, gain=0., beat=0):
        """a chord's reverberation played backwards: a breath drawn in, ending exactly where the phrase begins"""
        s.ev.append(("rev", gain, "rev", dict(ms=[midi(c) for c in chord.split()], t1=s.T(s.bar(bar,beat)), dur=dur), None))
    # ------------------------------------------------------------ render
    def stems(s):
        tend = s.T(s.end if s.end is not None else max(e[4] or 0 for e in s.ev)+s.meter)+s.tail
        if s.loop: tend = min(tend, max(a["t0"]+a["dur"] for st,_,k,a,b in s.ev if k=="sus" and b is not None)+2.6)       # the last chord is still in the air when the loop's cross-fade begins
        N = int(tend*SR); out = {}
        for stem,g,kind,a,_ in s.ev:
            a = dict(a)
            if kind=="sus": t,y = sustain(a.pop("inst"), a.pop("m"), a.pop("t0"), a.pop("dur"), a.pop("dyn"), s.rng, **a)
            elif kind=="hit": t,y = hit(rng=s.rng, **a)
            elif kind=="rev": t,y = backwards(s.rng, **a)
            else: t,y = oneshot(a.pop("path"), a.pop("t0"), 10**(0/20), **a)
            i = int(round(t*SR)); o = out.setdefault(stem, np.zeros((N,2),np.float32))
            if i<0: y = y[-i:]; i = 0
            y = y[:max(0,N-i)]; o[i:i+len(y)] += y*db(g)
        return out
    def render(s, report=True):
        st = s.stems(); N = len(next(iter(st.values()))); dryb = np.zeros((N,2)); send = np.zeros((N,2)); far = np.zeros((N,2)); s.rep = {}
        for k,x in st.items():
            base = k[:-2] if k.endswith("_h") else k; g,w = s.mixd.get(k, s.mixd.get(base,(0,1.)))
            chair = ALIAS.get(base, base); x = eq(chair, x)*db(g); sx,sy,wd = SEAT.get(chair, SEAT["perc"]); d,e = seat(x, sx, sy, wd, w*s.wet); dryb += d; send += e; far += e/max(w*s.wet,.05)*DREAM.get(base,.4)
            s.rep[k] = (d, w)
        x = wow(dryb+hall(send)*WET+plume(far)*s.dream, 2.6); n0 = N-int((.7 if s.loop else 1.8)*SR); x[n0:] *= (1-smooth(np.arange(N-n0)/(N-n0)))[:,None]     # soft end: melts into the loop start
        x = tone(x); x = shelf(x, s.veil, -9.) if s.veil else x; raw = loud(x); y = master(x, s.lufs, comp=s.comp, ride=s.ride); s.raw = raw
        if report:
            print(f"{s.name}: {N/SR:.1f}s raw {raw:.1f} LUFS; stems (LU rel. to mix):", " ".join(f"{k}:{loud(d)-raw:.0f}" for k,(d,w) in s.rep.items()))
        return y

WET = .60
ALIAS = {"pianol":"piano","harpm":"harp","cello2":"cello","violin2":"violin","violin0":"violin"}     # second parts for the same chair
# how much of each voice drifts into the long plate: melody some, bells and voices most, lows hardly any
DREAM = {"piano":.55,"pianol":.40,"harp":.75,"harpm":.8,"glock":1.3,"chime":1.0,"cello":.45,"cello2":.4,"violin":.60,"violin2":.5,"violin0":1.,"flute":.75,"flute_x":.85,"horn":.55,"vn":.55,"vn2":.55,"va":.45,
         "vc":.25,"cb":.06,"vox":1.0,"voxh":1.1,"harm":1.2,"glass":1.1,"rev":.9,"timp":.35,"timp_r":.4,"perc":.35,"vc_sp":.3,"va_sp":.35,"cb_sp":.12,"vc_tr":.4,"va_tr":.6,"vn_tr":.7,"wind":.6}
def backwards(rng, ms, t1, dur):
    n = int((dur+1.2)*SR); x = np.zeros((n,2),np.float32)
    for i,m in enumerate(ms):
        for inst,v in (("piano",.45),("harp",.50)):
            t,y = hit(inst, m, .02*i, 9., v, rng); y = y[:n-int(t*SR)]; x[int(t*SR):int(t*SR)+len(y)] += y
    y = plume(x)[int(.12*SR):]; k = int(dur*SR); y = y[:k][::-1]*(np.linspace(0,1,min(k,len(y)))[:,None]**1.4)
    y[-int(.05*SR):] *= np.cos(np.linspace(0,np.pi/2,int(.05*SR)))[:,None]; y *= .014/(np.sqrt((y[-int(.8*SR):]**2).mean())+1e-9)
    return t1-dur+.03, y.astype(np.float32)
def eq(k, x):
    """corrective eq per instrument: tame harsh bow/hammer bands, clear mud, leave room for the voice"""
    if k in ("vn","vn2","vn_tr"): return shelf(bell(hp(x,170), 3100,-3.0,.9), 7000,-4)
    if k in ("va","va_tr","va_sp"): return shelf(bell(hp(x,110), 2600,-2.5,.8), 6500,-4)
    if k in ("vc","vc_tr","vc_sp"): return shelf(bell(hp(x,48), 260,-1.5,.8), 5500,-4)
    if k=="violin": return shelf(bell(bell(hp(x,170), 3000,-3.,1.), 1200,-1.,1.), 7000,-4)
    if k=="cello": return shelf(bell(bell(hp(x,55), 230,-1.5,.9), 2300,-2.,1.), 6000,-3)
    if k in ("cb","cb_sp"): return shelf(hp(x,34), 2500,-6)
    if k=="piano": return shelf(bell(bell(hp(x,38), 240,-2.5,.8), 2800,-1.5,.8), 7500,-2.5)
    if k in ("vox","voxh"): return bell(hp(vowels(x, k=="voxh"),150), 480,-1.5,.8)
    if k=="harm": return hp(x,420)
    if k=="rev": return shelf(hp(x,240), 4500,-5)
    if k=="harp": return shelf(bell(hp(x,62), 300,-2.,.8), 6000,-1)*.8
    if k in ("flute","flute_x"): return shelf(hp(x,220), 6000,-4)
    if k=="horn": return bell(hp(x,70), 420,-1.5,.9)
    if k=="glass": return shelf(hp(x,250), 5000,-3)
    if k in ("glock","chime"): return shelf(hp(x,400), 8000,-3)
    return hp(x,30)
def tone(x): return shelf(shelf(bell(x, 1700,-1.2,.6), 6500,2.), 110,-.5,high=False)   # hall air; dip where the narrator speaks
