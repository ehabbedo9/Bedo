"""The music of the game: 16 pieces and 7 one-shots, played offline from recorded instruments and a recorded choir.

  score.py  the music itself (text notation, see band.py)      engine.py  sampler, voices, hall and cathedral, shimmer, tape, master
  band.py   notation -> performance -> mix                      check.py   measurements after every render
  critic.py reads the score back as chords and voice-leading    index_samples.py  measures the true pitch of every sample

REBUILD (about 25 min in one process, some 5 GB of memory; samples are not committed)
  1. python -m venv venv; venv/bin/pip install numpy scipy numba soundfile pyloudnorm matplotlib     (ffmpeg with libmp3lame on PATH)
  2. in one folder `smp/` (git clone --filter=blob:none, then check out only the folders in index_samples.py)
     CC0 1.0:
       smp/vsco   github.com/sgossner/VSCO-2-CE                       (commit 52ceb823)  sections, solo violin, contrabass, horn, flute
       smp/vcsl   github.com/sgossner/VCSL                            (commit 7f9e4b50)  Steinway B, harp, wine glasses, glockenspiel, hand chimes,
                  timpani; plus the folders Bass Drum 2, Suspended Cymbal 1, Ocean Drum, Gong 1
       smp/cello  github.com/sfzinstruments/karoryfer-bigcat.cello    (commit 6fd75fbf)  solo cello, also the raw material of the far voices
     Creative Commons Sampling Plus 1.0 - credit required, not for use in advertising:
       smp/sso    github.com/peastman/sso, Sonatina Symphonic Orchestra (commit 825e240)  Samples-looped/ Chorus, Horns, Trombones, Tuba
  3. export SMP=smp IDX=index.json OUT=out;  python index_samples.py index.json
  4. python build.py [name ...]               render WAV + analysis picture into $OUT (default: everything)
     python build.py --pack DIR [name ...]    encode $OUT/*.wav to MP3 in DIR (game/public/assets/music) and update music.json:
       loopIn, rise and peakAt in seconds (rise = the build begins, peakAt = the downbeat on which the climax lands), lufs = integrated, lra in LU"""
import sys, os, time, json, subprocess
import numpy as np, soundfile as sf
import engine, score, check
from engine import truepeak, ebu
OUT = os.environ.get("OUT","out")
FILES = {"blink1":"sting_blink1","blink2":"sting_blink2","blink3":"sting_blink3","blink4":"sting_blink4","memory":"sting_memory","opening":"sting_open","low":"sting_low"}

def build(n):
    t=time.time(); f = score.PIECES.get(n) or score.STINGS[n]; p = f(); y = p.render(); out = FILES.get(n, n)
    sf.write(f"{OUT}/{out}.wav", y, 44100, subtype="PCM_24"); r = check.analyze(p, y, f"{OUT}/{out}.png")
    json.dump({"dur":round(r["dur"],2),"loop":p.loop,"loopIn":round(float(p.loopIn),2),"lufs":round(r["lufs"],1),"rise":round(float(p.rise or 0),2),"peakAt":round(float(r["peakAt"]),2),"lra":round(r["lra"],1),"kbps":p.kbps}, open(f"{OUT}/{out}.json","w"))
    print(f"   {n}: {time.time()-t:.0f}s", flush=True)
    engine.BANK = None                                          # samples take a lot of memory: start each piece fresh

def pack(d, names=None):
    """encode, then measure what will really be played (the decoded MP3). Without names: everything; with names: only those, the rest of music.json stays"""
    os.makedirs(d, exist_ok=True); j = f"{d}/music.json"; man = json.load(open(j)) if os.path.exists(j) else {}; st = man.pop("stings",{})
    def enc(n, k):
        f = f"{d}/{n}.mp3"; gain = .42                        # LAME scales its input by .95
        for _ in range(4):
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{OUT}/{n}.wav","-af",f"volume={gain:.2f}dB","-ar","44100","-ac","2","-c:a","libmp3lame","-b:a",f"{k}k","-joint_stereo","1","-map_metadata","-1",f+".tmp.mp3"], check=True)
            raw = subprocess.run(["ffmpeg","-loglevel","error","-i",f+".tmp.mp3","-f","f32le","-ac","2","-ar","44100","-"], check=True, capture_output=True).stdout
            x = np.frombuffer(raw, np.float32).reshape(-1,2); tp = 20*np.log10(truepeak(x)+1e-9)
            if tp <= -1.5: break
            gain -= tp+1.6
        os.replace(f+".tmp.mp3", f); I,smax,_,lra,_ = ebu(x)
        print(f"{n:13s} {len(x)/44100:6.1f}s {k}k {os.path.getsize(f)/1e6:5.2f} MB  integrated {I:6.1f}  short-term max {smax:6.1f} LUFS  LRA {lra:4.1f}  TP {tp:5.1f} dBTP", flush=True)
        return len(x)/44100, I, lra
    for n in names or [*score.PIECES, *score.STINGS]:
        if n in score.PIECES:
            m = json.load(open(f"{OUT}/{n}.json")); t,l,r = enc(n, m.pop("kbps")); man[n] = {"file":n+".mp3", **m, "dur":round(t,2), "lufs":round(l,1), "lra":round(r,1)}
        else: o = FILES[n]; t,_,_ = enc(o, 96); st[o[6:]] = {"file":o+".mp3","dur":round(t,2)}
    man = {n:man[n] for n in score.PIECES if n in man}; man["stings"] = st; json.dump(man, open(j,"w"), indent=1)
    print(f"{len(man)-1} pieces + {len(st)} stings, {sum(os.path.getsize(f'{d}/{f}') for f in os.listdir(d) if f.endswith('.mp3'))/1e6:.2f} MB")

if __name__=="__main__":
    a = sys.argv[1:]; os.makedirs(OUT, exist_ok=True)
    if a and a[0]=="--pack": pack(a[1], a[2:])
    else:
        for n in a or [*score.PIECES, *score.STINGS]: build(n)
