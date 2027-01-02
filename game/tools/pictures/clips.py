# clips.py WORK : every film in WORK/film becomes a clip without a seam in public/assets/shots.
# People go there and back again, so no one ever jumps. What only runs one way (fire, water, rain, birds, steps) melts from its end into its beginning.
import os, sys, glob, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../public/assets/shots')
sys.path.insert(0, HERE); from motion import LONG; W = sys.argv[1]; only = sys.argv[2:]
for f in sorted(glob.glob(f'{W}/film/*.mp4')):
    name = os.path.basename(f)[:-4]; o = f'{OUT}/{name}.webm'; n = int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f]).strip().strip(b','))
    if (only and name not in only) or (os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f)): continue
    if name.split('_')[0] in LONG:
        k = n // 4; fl = f"[0]split[a][b];[a]trim=start_frame={k},setpts=PTS-STARTPTS[x];[b]trim=end_frame={k},setpts=PTS-STARTPTS[y];[x][y]xfade=transition=fade:duration={k / 24:.4f}:offset={(n - 2 * k) / 24:.4f}[v]"
    else: fl = f"[0]split[a][b];[b]reverse,trim=start_frame=1:end_frame={n - 1},setpts=PTS-STARTPTS[r];[a][r]concat=n=2:v=1[v]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-filter_complex', fl, '-map', '[v]', '-an', '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '35', '-g', '48', '-row-mt', '1', '-tile-columns', '1', '-deadline', 'good', '-cpu-used', '2', '-pix_fmt', 'yuv420p', o], check=True); print(name, n, os.path.getsize(o) // 1024, 'KB', flush=True)
p = f'{OUT}/shots.json'; book = json.load(open(p))
for n, b in book.items():
    for k in 'is': b.pop(k, 0); os.path.exists(f'{OUT}/{n}_{k}.webm') and b.update({k: {'e': 'webm'}})
json.dump(book, open(p, 'w'), separators=(',', ':')); print(sum(k in b for b in book.values() for k in 'is'), 'clips')
