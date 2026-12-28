"""python3 -I tools/assets/shrink.py public/assets/people   Halves the pictures of everyone but the lead, so a crowded scene fits a phone's memory.
Hair and skin relief for all of them; the skin colour too for the crowd (_lo). Safe to run again: it only touches pictures still at full size."""
import glob, io, json, struct, sys
from PIL import Image
for f in sorted(glob.glob(sys.argv[1] + '/*.glb')):
    name = f.split('/')[-1][:-4]
    if name == 'jesus' or name.startswith('moves_'): continue
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n; views = j['bufferViews']
    data = [b[o + v.get('byteOffset', 0):o + v.get('byteOffset', 0) + v['byteLength']] for v in views]; done = []
    for i in j['images']:
        lim = {'hair': 1024, 'skin_n': 512, 'skin': 512 if name.endswith('_lo') else 1024}.get(i['name'])
        im = Image.open(io.BytesIO(data[i['bufferView']]))
        if not lim or im.width <= lim: continue
        w = io.BytesIO(); im.resize((lim, im.height * lim // im.width), Image.LANCZOS).save(w, 'WEBP', quality=88, method=6, exact=True); data[i['bufferView']] = w.getvalue(); done.append(f"{i['name']} {im.size}->{lim}")
    if not done: continue
    out = bytearray()
    for v, d in zip(views, data): out += b'\0' * (-len(out) % 4); v['byteOffset'] = len(out); v['byteLength'] = len(d); out += d
    out += b'\0' * (-len(out) % 4); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4)
    open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + out); print(name, '; '.join(done), len(b), '->', 28 + len(t) + len(out))
