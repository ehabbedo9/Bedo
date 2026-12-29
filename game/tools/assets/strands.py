"""python3 tools/assets/strands.py   Draws the small pictures every face shares: locks of hair, one eye, pores. Writes public/assets/tex/{hair,eye,pores}.webp
hair.webp: r = light on each hair, g = which hair, b = how deep it lies, a = where hair is. Root at the bottom, tip at the top."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.dirname(os.path.abspath(__file__)) + '/../../public/assets/tex/'; rng = np.random.default_rng(11); SS = 3
LASH = os.environ['ASSET_DIR'] + '/packs/hm08-mh_system_CC0/assets/eyelashes/eyelashes02/eyelashes02.png'
def soft(a, r, wrap=False):
    """three quick box blurs, close to a gaussian of radius r"""
    k = max(1, int(round(r * .9))); a = a.astype(np.float32)
    for ax in (0, 1):
        for _ in range(3):
            p = np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); n = 2 * k + 1; a = ((c[n:] - c[:-n]) if ax == 0 else (c[:, n:] - c[:, :-n])).astype(np.float32) / n
    return a
def lock(w, h, n, wave, conv, thick, lo=.55, taper=.75, curl=0., spread=.92, back=.5, bell=0.):
    """one lock: n hairs that start side by side and drift together towards the tip"""
    im = Image.new('RGB', (w * SS, h * SS)); al = Image.new('L', (w * SS, h * SS)); d, a = ImageDraw.Draw(im), ImageDraw.Draw(al); t = np.linspace(0, 1, 60)
    ph, fr = rng.random(4) * 6.28, 1 + rng.random(4) * 2.2
    for i in range(n):
        z = i / n; x0 = (rng.random() - .5) * spread if rng.random() > bell else np.clip(rng.normal(0, spread * .21), -.46, .46); L = 1 - rng.random() ** 1.6 * (1 - lo) * (1 if z > .25 else .4); L = min(L, .985); r = rng.random()
        c = conv * (.4 + rng.random() * .9); x = x0 * (1 - c * t ** 1.4) + wave * (np.sin(t * fr[0] * 6.28 + ph[0]) * t ** .7 * .5 + .35 * np.sin(t * fr[1] * 9 + ph[1] + x0 * 3) * t) + (rng.random() - .5) * .07 * t + curl * np.sin(t * 9 + r * 1.5 + x0 * 4) * t * .22
        X = (np.clip(x, -.485, .485) + .5) * w * SS; Y = (1 - t * L * .995) * h * SS; s = int(255 * (.30 + .55 * z + .15 * rng.random())); g = int(255 * r); b = int(255 * (back + (1 - back) * z))
        wd = thick * SS * (.6 + .8 * rng.random())
        for k in range(59):
            q = max(1, wd * (1 - (k / 59) ** 2 * taper)); d.line([X[k], Y[k], X[k + 1], Y[k + 1]], fill=(s, g, b), width=round(q)); a.line([X[k], Y[k], X[k + 1], Y[k + 1]], fill=int(255 * min(1, q / 1.6)), width=round(q))
    al = al.resize((w, h), Image.LANCZOS); im = np.array(im, np.float32); m = (np.array(im).sum(2) > 0).astype(np.float32)
    # bleed colour outwards so no black fringe appears at the edges
    f = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BOX)); M = f(m); C = np.dstack([f(im[:, :, k]) for k in range(3)]) / np.maximum(M, 1e-3)[..., None]; k = M > .02; C[~k] = 0; K = k.astype(np.float32)
    for r in (1, 2, 4, 8, 16):
        G = lambda x: soft(x, r); w_ = G(K); N = np.dstack([G(C[:, :, c] * K) for c in range(3)]) / np.maximum(w_, 1e-4)[..., None]; u = (K < .5) & (w_ > 1e-3); C[u] = N[u]; K[u] = 1
    C[K < .5] = 110; return np.dstack([C, np.array(al, np.float32)])
W = H = 1024; T = np.zeros((H, W, 4), np.float32); T[..., :3] = 110
for i, (n, wv, cv, lo, sp) in enumerate([(84, .10, .25, .62, .97), (70, .16, .42, .50, .95), (70, .20, .55, .5, .85), (48, .24, .5, .45, .8), (26, .28, .5, .4, .7), (14, .32, .6, .4, .6)]): T[:, i * 128:(i + 1) * 128] = lock(128, 1024, n, wv, cv, 1.5, lo, spread=sp)
for i, (n, wv, cv, cu, th) in enumerate([(46, .16, .35, .9, 1.0), (30, .20, .40, 1.2, 1.0)]): T[H - (i + 1) * 256:H - i * 256, 768:896] = lock(128, 256, n, wv, cv, th, .25, curl=cu, taper=.80, bell=.85, spread=.96)
for i, (n, wv, cv, cu, th) in enumerate([(13, .10, .3, .2, 1.35), (24, .12, .4, .3, 1.05)]): T[H - (i + 1) * 256:H - i * 256, 896:1024] = lock(128, 256, n, wv, cv, th, .40, curl=cu, taper=.82, spread=.9, bell=.7)
l = np.array(Image.open(LASH).convert('RGBA').resize((256, 256), Image.LANCZOS), np.float32); T[:256, 768:, :3] = 60; T[:256, 768:, 3] = np.clip(l[..., 3] * 1.25, 0, 255)
Image.fromarray(T.clip(0, 255).astype(np.uint8), 'RGBA').save(OUT + 'hair.webp', quality=88, method=6, exact=True)
# ---------- one eye. centre .5,.5 ; the white fills radius .40 ; corners hold plain ivory and gum for the teeth
N = 512; y, x = np.mgrid[0:N, 0:N] / N - .5 + .5 / N; r = np.hypot(x, y); an = np.arctan2(y, x); st = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def noise(u, v, p=64, s=0):
    g = np.random.default_rng(100 + s).random((p, p)); i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); G = lambda p_, q: g[q % p, p_ % p]; return (G(i, j) * (1 - a) + G(i + 1, j) * a) * (1 - b) + (G(i, j + 1) * (1 - a) + G(i + 1, j + 1) * a) * b
R = .162; w = np.stack([.80 - .10 * st(.2, .4, r), .755 - .19 * st(.2, .4, r), .715 - .21 * st(.2, .4, r)], -1); ve = np.clip(1 - 9 * np.abs(noise(an * 14 / 6.283 * 3 + 2 * noise(x * 24 + 40, y * 24 + 40, s=3), r * 13, s=1) - .5), 0, 1) * st(.2, .36, r) * .28; w *= 1 - ve[..., None] * np.array([.10, .62, .62])
u = r / R; f1 = noise(an * 64 / 6.2832 * 2 + 128 + 1.5 * noise(x * 60 + 40, y * 60 + 40, s=9), u * 3, 128, 5); f2 = noise(an * 64 / 6.2832 * .7 + 64 + noise(x * 40 + 40, y * 40 + 40, s=8), u * 2.2, 64, 6); base = np.stack([.150 + .10 * f1 + .08 * f2, .080 + .055 * f1 + .040 * f2, .042 + .026 * f1 + .018 * f2], -1)
ring = st(.34, .52, u) * (1 - st(.52, .8, u)); base *= (1 + .55 * ring)[..., None]; base *= (1 - .78 * st(.80, 1.0, u))[..., None]; base *= (1 - .97 * (1 - st(.33, .39, u)))[..., None]; k = st(1.05, .93, u)[..., None]; e = w * (1 - k) + base * k
e[:40, :40] = (.72, .66, .55); e[:40, -40:] = (.36, .13, .12); Image.fromarray((e.clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5)).save(OUT + 'eye.webp', quality=90, method=6)
# ---------- pores and fine lines, tiling: rg = slope, b = height
N = 256; h = np.zeros((N, N)); yy, xx = np.mgrid[0:N, 0:N]
P = rng.random((420, 2)) * N
for px, py in P: dx, dy = (xx - px + N / 2) % N - N / 2, (yy - py + N / 2) % N - N / 2; s = 1.6 + rng.random() * 1.8; h -= np.exp(-(dx * dx + dy * dy) / (2 * s * s)) * (.5 + rng.random() * .6)
Q = rng.random((260, 2)) * N; D = np.sort(np.stack([((xx - a + N / 2) % N - N / 2) ** 2 + ((yy - b + N / 2) % N - N / 2) ** 2 for a, b in Q]), 0); h += .9 * np.clip((np.sqrt(D[1]) - np.sqrt(D[0])) / 5, 0, 1); h = (h - h.min()) / (h.max() - h.min())
gx, gy = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * 3.2, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 3.2; Image.fromarray((np.dstack([gx * .5 + .5, gy * .5 + .5, h]).clip(0, 1) * 255).astype(np.uint8)).save(OUT + 'pores.webp', quality=92, method=6)
for f in ('hair', 'eye', 'pores'): print(f, os.path.getsize(OUT + f + '.webp'))
