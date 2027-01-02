# python3 tools/voice/cut.py <folder with the takes> : cuts each take into its lines, evens the level, and writes public/assets/voice/<take>.mp3 (its lines one after another) + voice.json
# voice.json: line as shown on screen -> [take, first byte, bytes, seconds, mouth opening 25 times a second (0-9), start of each word in 1/100 s]
import json, subprocess, sys, os, re, glob
import numpy as np
raw, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '../../public/assets/voice'); os.makedirs(out, exist_ok=True); SR = 44100
batches = json.loads(subprocess.run(['node', os.path.join(here, 'takes.mjs')], capture_output=True, text=True, check=True).stdout)
takes = {}
for f in glob.glob(raw + '/*.json'):
    d = json.load(open(f)); takes[re.sub(r'\s+', ' ', d['prompt']).strip()] = (f[:-5] + '.mp3', d['words'])
bare = lambda s: re.sub(r'[\u064b-\u0652]', '', re.sub(r'\[[^\]]*\]', '', s)); clean = lambda s: re.sub(r'\s+', ' ', bare(s)).strip()
takes = {clean(k): v for k, v in takes.items()}
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
H = SR // 100
def level(x): n = len(x) // H; return 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-6)
# A take that came without word times: match its pauses to the punctuation by dynamic programming.
def align(x, lines):
    db = level(x); loud = db > np.percentile(db, 80) - 30; segs, i = [], 0
    while i < len(loud):
        if loud[i]:
            j = i
            while j < len(loud) and loud[j:j + 9].any(): j += 1
            if j - i > 5: segs.append((i, j))
            i = j
        else: i += 1
    parts = [(li, p) for li, l in enumerate(lines) for p in re.findall(r'[^.!؟…،:]+[.!؟…،:]*', bare(l)) if p.strip()]; w = np.array([len(p[1]) + 2.0 for p in parts]); d = np.array([b - a for a, b in segs], float); k = d.sum() / w.sum(); P, S = len(parts), len(segs)
    INF = 1e18; best = np.full((P + 1, S + 1), INF); best[0, 0] = 0; back = {}
    for p in range(1, P + 1):
        for s in range(1, S + 1):
            for n in range(1, 5): # n sounded pieces make one phrase
                if s >= n and best[p - 1, s - n] < INF:
                    inner = sum(segs[s - n + q + 1][0] - segs[s - n + q][1] for q in range(n - 1)); e = d[s - n:s].sum() - k * w[p - 1]; c = best[p - 1, s - n] + (e / (6 + k * w[p - 1]) * 3) ** 2 + inner * .06 + (0 if s == S else max(0, (45 if p < P and parts[p][0] != parts[p - 1][0] else 25) - (segs[s][0] - segs[s - 1][1])) * .05)
                    if c < best[p, s]: best[p, s] = c; back[p, s] = (p - 1, s - n)
            if p > 1: # two phrases said in one breath: give them one piece, split by length
                for m in (2, 3):
                    if p >= m and best[p - m, s - 1] < INF:
                        e = d[s - 1] - k * w[p - m:p].sum(); c = best[p - m, s - 1] + (e / (6 + k * w[p - m:p].sum()) * 3) ** 2 + 1.5 * m + (6 if parts[p - 1][0] != parts[p - m][0] else 0)
                        if c < best[p, s]: best[p, s] = c; back[p, s] = (p - m, s - 1)
    p, s = P, S; spans = [None] * P
    while p > 0:
        q, r = back[p, s]; a, b = segs[r][0], segs[s - 1][1]; tot = w[q:p].sum(); at = a
        for z in range(q, p): spans[z] = (at, at + (b - a) * w[z] / tot); at = spans[z][1]
        p, s = q, r
    print('   aligned by pauses, cost %.1f' % best[P, S]); words = []
    for (li, t), (a, b) in zip(parts, spans):
        ws = t.split(); n = sum(len(q) + 1 for q in ws); at = a
        for q in ws: words.append((li, q, at / 100, (at + (b - a) * (len(q) + 1) / n) / 100)); at += (b - a) * (len(q) + 1) / n
    return words
for f in glob.glob(out + '/*.mp3'): os.remove(f)
SLOW = {'jesus': .95, 'john': .97, 'heaven': .93}; manifest, total = {}, 0; tmp = raw.rstrip('/') + '_line.mp3'
for bid, who, items in batches:
    key = clean(' '.join(i['said'] for i in items)); 
    if key not in takes: print('missing take', bid); continue
    f, ws = takes[key]; x = load(f); db = level(x); words = []
    if ws:
        ws = [w for w in ws if not re.fullmatch(r'\[.*|.*\]', w['text'])]; n = 0
        for li, it in enumerate(items):
            for t in clean(it['said']).split(): assert bare(ws[n]['text']) == t, (bid, ws[n]['text'], t); words.append((li, t, ws[n]['start'], ws[n]['end'])); n += 1
    else: words = align(x, [i['said'] for i in items])
    by = [[w for w in words if w[0] == li] for li in range(len(items))]; edge = [0.0]
    for a, b in zip(by, by[1:]):
        lo, hi = a[-1][3] - .16, b[0][2] + .12; seg = db[int(lo * 100):max(int(hi * 100), int(lo * 100) + 3)]; q = np.flatnonzero(seg < seg.min() + 4); edge.append((int(lo * 100) + q[len(q) // 2]) / 100)
    edge.append(len(x) / SR); ref = np.percentile(db, 85); pack = open(f'{out}/{bid}.mp3', 'wb')
    for li, it in enumerate(items):
        a, b = edge[li], edge[li + 1]; seg = x[int(a * SR):int(b * SR)].copy(); l = level(seg); on = np.flatnonzero(l > ref - 34); s0, s1 = max(0, on[0] - 5), min(len(l), on[-1] + 14); seg = seg[s0 * H:s1 * H]; l = level(seg)
        r = np.percentile(l, 82); gain = (-21 - r) * .75 + (-21 - ref) * .25; gain = min(gain, 20 * np.log10(.89 / (abs(seg).max() + 1e-6)) + 5); seg = seg * 10 ** (gain / 20); fi, fo = int(.012 * SR), int(.09 * SR); seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo) ** 1.5
        k = SLOW.get(who, 1)
        flt = (f'atempo={k},' if k != 1 else '') + 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:makeup=1.5,alimiter=limit=0.89'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', flt, '-c:a', 'libmp3lame', '-b:a', '64k', tmp], input=seg.astype(np.float32).tobytes(), check=True)
        y = load(tmp); dur = len(y) / SR; n = int(dur * 25) + 1; e = np.array([np.sqrt((y[int(i / 25 * SR):int((i + 1) / 25 * SR)] ** 2).mean()) if int(i / 25 * SR) < len(y) - 9 else 0 for i in range(n)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** .75
        data = open(tmp, 'rb').read(); at = pack.tell(); pack.write(data); manifest[it['shown']] = [bid, at, len(data), round(dur, 2), ''.join(str(int(v * 9)) for v in e), [max(0, round(((w[2] - a) - s0 / 100) / k * 100)) for w in by[li]]]; total += dur
    pack.close()
os.remove(tmp); json.dump(manifest, open(out + '/voice.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(manifest), 'lines,', round(total), 's,', sum(os.path.getsize(f) for f in glob.glob(out + '/*.mp3')) // 1024, 'KB')
