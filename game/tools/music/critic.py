"""python critic.py piece ... : reads the score back as harmony and voice-leading (chord, bass, melody per half bar + warnings)"""
import sys, itertools, collections
import numpy as np, score
from engine import *
NM = "C C# D Eb E F F# G Ab A Bb B".split()
nn = lambda m: NM[m%12]+str(m//12-1)
CH = {"":(0,4,7),"m":(0,3,7),"maj7":(0,4,7,11),"7":(0,4,7,10),"m7":(0,3,7,10),"sus4":(0,5,7),"7sus":(0,5,7,10),"ø":(0,3,6,10),"°7":(0,3,6,9),"°":(0,3,6),"m6":(0,3,7,9),"add9":(0,2,4,7),"m9":(0,2,3,7,10),"maj9":(0,2,4,7,11),"madd9":(0,2,3,7),"5":(0,7),"7b9":(0,1,4,7,10),"9":(0,2,4,7,10),"6":(0,4,7,9),"9sus":(0,2,5,7,10),"maj7#11":(0,4,6,7,11)}
def name(w, bass):
    best=None
    for r in range(12):
        for q,t in CH.items():
            s=set((r+x)%12 for x in t); inn=sum(w[i] for i in s); out=sum(w)-inn; miss=sum(1 for i in s if w[i]<=0)
            v=inn-1.4*out-.22*sum(w)*miss*.9-.01*len(t)+(.10*sum(w) if r==bass%12 else 0)
            if best is None or v>best[0]: best=(v,NM[r]+q+("" if r==bass%12 else "/"+NM[bass%12]))
    return best[1]
def notes(p):
    L=[]
    for stem,g,k,a,b in p.ev:
        if k not in ("sus","hit") or b is None or stem.endswith("_h") or stem[:3]=="vox": continue
        t0=a["t0"]; t1=t0+a["dur"] if k=="sus" else a["tend"]
        L.append((stem,k,a["m"],float(b),float(p.beat(t1)),a.get("inst")))
    return L
def report(n, verbose=True):
    p=(score.PIECES.get(n) or score.STINGS[n])(); L=notes(p); end=max(x[3] for x in L)+1; M=p.meter; warn=[]; h=M/2 if M==4 else M
    leads=[s for s in ("violin","cello","flute","flute_x","vn","piano","chime","violin2","horn") if any(x[0]==s for x in L)]
    row=[]
    for b in np.arange(0,end,h):
        S=[(s,k,m,max(b,a),min(b+h,e if k=="sus" else min(e,a+3.5))) for s,k,m,a,e,i in L if a<b+h-.01 and e>b+.05]
        S=[x for x in S if x[4]-x[3]>.2]
        if not S: row.append((b,"-","")); continue
        w=np.zeros(12); 
        for s,k,m,a,e in S: w[m%12]+=(e-a)*(1.2 if m<52 else 1)
        bass=min(m for s,k,m,a,e in S); mel=[]
        for l in leads:
            z=" ".join(nn(m) for s,k,m,a,e,i in sorted(L,key=lambda x:x[3]) if s==l and b-.01<=a<b+h-.01)
            if z: mel.append(l[:5]+":"+z)
        row.append((b,name(w,bass),"  ".join(mel)))
        # rubs: two held notes a semitone / minor ninth apart in different voices for > .9 beat, and cross relations
        for (s1,k1,m1,a1,e1),(s2,k2,m2,a2,e2) in itertools.combinations(S,2):
            o=min(e1,e2)-max(a1,a2); d=abs(m1-m2)
            if o>.9 and s1!=s2 and d in (1,13) and k1==k2=="sus": warn.append(f"bar {b/M+1:.1f}: {s1} {nn(m1)} x {s2} {nn(m2)} ({o:.1f} beats)")
            if o>.4 and {m1%12,m2%12} in ({0,1},{10,11},{5,6}) and d not in (11,): warn.append(f"bar {b/M+1:.1f}: cross-relation {s1} {nn(m1)} / {s2} {nn(m2)}")
    # parallels between real voices
    V={s:sorted([(a,e,m) for t,k,m,a,e,i in L if t==s and k=="sus"]) for s in ("vn","vn2","va","vc","cb","violin","cello","cello2","horn")}
    V={s:v for s,v in V.items() if v}; at=lambda v,b: next((m for a,e,m in v if a-.02<=b<e-.05),None)
    for s1,s2 in itertools.combinations(V,2):
        if {s1,s2}=={"vn","violin2"}: continue
        run=0
        for b in np.arange(0,end-.5,.5):
            x1,x2,y1,y2=at(V[s1],b),at(V[s2],b),at(V[s1],b+.5),at(V[s2],b+.5)
            if None in (x1,x2,y1,y2) or x1==y1 or x2==y2: continue
            if abs(x1-x2)%12==7 and abs(y1-y2)%12==7 and (y1-x1)*(y2-x2)>0: warn.append(f"bar {(b+.5)/M+1:.2f}: parallel 5ths {s1} {nn(x1)}-{nn(y1)} / {s2} {nn(x2)}-{nn(y2)}")
            if abs(x1-x2)%12==0 and abs(y1-y2)%12==0 and (y1-x1)*(y2-x2)>0: warn.append(f"bar {(b+.5)/M+1:.2f}: parallel 8ves {s1} {nn(x1)}-{nn(y1)} / {s2} {nn(x2)}-{nn(y2)}")
    for s in ("vn2","va"):
        if s in V:
            for (a,e,m),(a2,e2,m2) in zip(V[s],V[s][1:]):
                if abs(m2-m)>7 and a2-e<1: warn.append(f"bar {a2/M+1:.1f}: {s} leaps {nn(m)}-{nn(m2)}")
    print(f"=== {n}")
    if verbose:
        for b,c,m in row: print(f"{b/M+1:5.1f} {c:10s} {m}")
    seen=set()
    for w in warn:
        if w not in seen: print("  !",w); seen.add(w)
if __name__=="__main__":
    q="-q" in sys.argv
    for n in [a for a in sys.argv[1:] if a!="-q"] or score.PIECES: report(n, not q)
