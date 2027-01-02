# cuts.py <folder with the composer's mp3 files> <out folder>
# The score: orchestral pieces by Scott Buckley (www.scottbuckley.com.au, CC BY 4.0). Each is cut to the part the story needs, evened in loudness and measured,
# so that the game can let a piece arrive at its highest point on the very moment.
import sys, json, subprocess, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
SRC, OUT = sys.argv[1:3]
CUTS = { # name: piece, from, to, loudness
 'title': ('golden-hour', 0, 262, -18), 'home': ('hiraeth', 0, 172, -20.5), 'night': ('adrift-among-infinite-stars', 0, 200, -20), 'wonder': ('victor-lux', 0, 202, -16), 'birth': ('first-snow', 0, 212, -18.5), 'river': ('there-was-a-time', 95, 313, -18.5),
 'storm': ('uprising', 0, 205, -17), 'calm': ('cirrus', 236, 417, -19), 'hill': ('with-these-hands', 0, 252, -18.5), 'dark': ('unraveling', 0, 168, -21), 'light': ('resolutions', 156, 327, -16.5), 'supper': ('at-the-end-of-all-things', 0, 214, -19.5),
 'garden': ('the-long-dark', 236, 439, -20), 'yard': ('signal-to-noise', 158, 352, -19), 'cross': ('echoes', 128, 363, -18.5), 'lament': ('what-we-dont-say', 0, 214, -20.5), 'dawn': ('wayfarer', 64, 221, -16.5), 'shore': ('i-walk-with-ghosts', 268, 483, -19), 'finale': ('where-stars-fall', 92, 270, -16),
}
def one(n):
    f, a, b, L = CUTS[n]; src = f'{SRC}/{f}.mp3'; r = 44100
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-ac', '2', '-ar', str(r), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    end = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip(); cut = b < float(end) - 4
    k = int((2.5 if a else 0.02) * r); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2; k = int((7 if cut else 1.5) * r); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2
    m = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(r), '-ac', '2', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.tobytes(), capture_output=True).stderr.decode(); I = float(m.rsplit('I:', 1)[1].split()[0]); lra = float(m.rsplit('LRA:', 1)[1].split()[0])
    x *= 10 ** ((L - I) / 20); pk = np.abs(x).max(); lim = 0.89
    if pk > lim: x = np.where(np.abs(x) > 0.6, np.sign(x) * (0.6 + (lim - 0.6) * np.tanh((np.abs(x) - 0.6) / (lim - 0.6))), x).astype(np.float32) # only the few highest crests are rounded
    w = r // 2; e = (x[:len(x) // w * w].reshape(-1, w * 2) ** 2).mean(1); s = np.convolve(e, np.ones(7) / 7, 'same'); top = float(np.argmax(s)) / 2; q = 10 * np.log10(s + 1e-9)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(r), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '112k', '-joint_stereo', '1', '-map_metadata', '-1', '-metadata', f'title={f}', '-metadata', 'artist=Scott Buckley (CC BY 4.0)', f'{OUT}/{n}.mp3'], input=x.tobytes(), check=True)
    return n, dict(file=f'{n}.mp3', piece=f, dur=round(len(x) / r, 2), loop=n != 'finale', loopIn=0.0, lufs=L, peakAt=round(top, 2), lra=lra), f'{n:8s}{f:30s}{len(x)/r:6.0f}s peak {top:6.1f} crest {pk:.2f} lra {lra:4.1f}  ' + ''.join('▁▂▃▄▅▆▇█'[int(np.clip((v - q.max() + 28) / 4, 0, 7))] for v in q[::12])
os.makedirs(OUT, exist_ok=True); old = json.load(open(f'{OUT}/music.json')) if os.path.exists(f'{OUT}/music.json') else {}
with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, CUTS))
IN = dict(title=16, night=8, birth=8, storm=56, hill=40, dark=24, supper=16, yard=24) # where the melody is already there, past a long quiet beginning
json.dump({**{n: {**d, **({'in': IN[n]} if n in IN else {})} for n, d, _ in R}, 'stings': old.get('stings', {})}, open(f'{OUT}/music.json', 'w'), ensure_ascii=False); print('\n'.join(x[2] for x in R))
