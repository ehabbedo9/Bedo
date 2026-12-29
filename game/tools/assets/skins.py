"""python3 tools/assets/skins.py   Cuts the six CC0 skins down to what a robed person shows (head, neck, hands, feet) at full size, evens the tone between hands and face,
and draws relief and shine from them. Writes public/assets/skin/<key>.webp (colour) and <key>_n.webp (rg = relief, b = roughness, a unused)."""
import os, sys, numpy as np
W, H = 1024, 1664
# source rectangle on the 2048 px skin (x0, y0 from the bottom, x1, y1) -> place on the new picture (x, y from the bottom) and scale. Left hand, foot and ear share the right one's place.
RECTS = [((1305, 297, 2043, 1683), (0, 278), .9785), ((372, 1627, 1188, 2002), (0, 0), .74), ((732, 16, 1141, 411), (724, 278), .7335), ((1160, 15, 1571, 410), (724, 278), .7335), ((40, 12, 399, 355), (724, 570), .8), ((398, 12, 758, 355), (724, 570), .8),
         ((1545, 17, 1899, 286), (724, 846), .8), ((16, 1113, 165, 1304), (724, 1064), 1.), ((168, 1113, 318, 1304), (873, 1064), 1.), ((251, 275, 520, 500), (724, 1258), .8), ((1039, 275, 1308, 500), (724, 1258), .8), ((11, 1607, 141, 1778), (724, 1440), 1.), ((1417, 1607, 1548, 1778), (724, 1440), 1.)]
FLIP = {3, 5, 10, 12}
def soft(a, r, wrap=False):
    """three quick box blurs, close to a gaussian of radius r"""
    k = max(1, int(round(r * .9))); a = a.astype(np.float32)
    for ax in (0, 1):
        for _ in range(3):
            p = np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); n = 2 * k + 1; a = ((c[n:] - c[:-n]) if ax == 0 else (c[:, n:] - c[:, :-n])).astype(np.float32) / n
    return a
KIND = dict(hand=(2, 3, 11, 12), foot=(4, 5, 9, 10), head=(0, 1, 6, 7, 8))
def remap(uv, kind):
    """uv: (n,2) for one face, all corners in the same rectangle"""
    c = uv.mean(0) * 2048
    for i in KIND[kind]:
        (a, b, d, e), (x, y), s = RECTS[i]
        if a <= c[0] <= d and b <= c[1] <= e: p = uv * 2048 - (a, b); p = np.stack([(d - a) - p[:, 0], p[:, 1]], 1) if i in FLIP else p; return (p * s + (x, y)) / (W, H)
    return uv * 0 + .5
if __name__ == '__main__':
    from PIL import Image
    S = os.environ['ASSET_DIR'] + '/packs/hm08-mh_system_CC0/assets/skins/'; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../../public/assets/skin/'; os.makedirs(OUT, exist_ok=True)
    SRC = dict(mm='middleage_caucasian_male', ym='young_caucasian_male', ym2='young_caucasian_male2', yf='young_caucasian_female', mf='middleage_caucasian_female', om='old_caucasian_male')
    lin = lambda a: a ** 2.2; bl = soft
    for k, d in SRC.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        f = [x for x in sorted(os.listdir(S + d)) if 'diffuse' in x][0]; a = np.array(Image.open(S + d + '/' + f).convert('RGB').resize((2048, 2048), Image.LANCZOS), np.float32) / 255; T = np.zeros((H, W, 3), np.float32) + .5
        for i, ((x0, y0, x1, y1), (x, y), s) in enumerate(RECTS):
            if i in FLIP: continue
            c = Image.fromarray((a[2048 - y1:2048 - y0, x0:x1] * 255).astype(np.uint8)); w, h = min(round((x1 - x0) * s), W - x), min(round((y1 - y0) * s), H - y); T[H - y - h:H - y, x:x + w] = np.array(c.resize((w, h), Image.LANCZOS), np.float32) / 255
        L = lin(T); face = L[H - 278 - 560:H - 278 - 330, 420:560].reshape(-1, 3); face = np.median(face, 0)
        for (x, y, w, h) in ((724, 278, 300, 292), (724, 570, 300, 276), (0, 0, 604, 278), (724, 1258, 216, 182), (724, 1440, 132, 172)):
            r = L[H - y - h:H - y, x:x + w]; m = np.median(r.reshape(-1, 3), 0); L[H - y - h:H - y, x:x + w] = r * ((face * .93 / m) ** .8)
        g = L @ np.array([.3, .6, .1]); L = L * (np.median(g) / np.maximum(bl(g, 90), .02))[..., None] ** .35 # take out light that was baked into the photograph
        o = np.clip(L, 0, 1) ** (1 / 2.2); Image.fromarray((o * 255).astype(np.uint8)).save(OUT + k + '.webp', quality=86, method=6)
        g = o @ np.array([.3, .6, .1]); hp = g - bl(g, 7); hp2 = g - bl(g, 2.2); q = hp * .8 + hp2 * .7; sx, sy = (np.roll(q, 1, 1) - np.roll(q, -1, 1)) * 3.4, (np.roll(q, 1, 0) - np.roll(q, -1, 0)) * 3.4; red = o[..., 0] - o[..., 1]; ro = np.clip(.56 - (bl(g, 9) - np.median(g)) * .35 - hp * .8, .36, .8)
        n = np.dstack([sx * .5 + .5, sy * .5 + .5, ro]).clip(0, 1); Image.fromarray((n * 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + k + '_n.webp', quality=88, method=6); print(k, np.round(face, 3), os.path.getsize(OUT + k + '.webp'), os.path.getsize(OUT + k + '_n.webp'), flush=True)
