# pack.py <work folder> [names…] : turns the finished pictures into what the game loads, public/assets/shots: a picture, its depth, and shots.json (where to look, what can be touched, which clips exist).
# <work folder>/plate/<name>.png -> <name>.webp (sharpened by Real-ESRGAN general x4v3, BSD-3) + <name>_z.webp (Depth-Anything-V2-Small, Apache-2.0)
import sys, os, json, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from points import POINTS
W = sys.argv[1]; names = sys.argv[2:]; OUT = os.path.join(H, '../../public/assets/shots'); os.makedirs(OUT, exist_ok=True); torch.set_num_threads(int(os.environ.get('THREADS', 4))); SIZE = (1920, 1080)
class Net(nn.Module): # SRVGGNetCompact, 32 convolutions
    def __init__(s, n=64, c=32, k=4):
        super().__init__(); b = [nn.Conv2d(3, n, 3, 1, 1), nn.PReLU(n)]
        for _ in range(c): b += [nn.Conv2d(n, n, 3, 1, 1), nn.PReLU(n)]
        s.body = nn.ModuleList(b + [nn.Conv2d(n, 3 * k * k, 3, 1, 1)]); s.up = nn.PixelShuffle(k); s.k = k
    def forward(s, x):
        o = x
        for l in s.body: o = l(o)
        return s.up(o) + F.interpolate(x, scale_factor=s.k, mode='nearest')
def join(im, up): # the sharpener makes skin look painted. So it only draws the edges (hair, lashes, folds); skin, stone and sky keep the texture and grain they were made with
    soft = torch.from_numpy(np.asarray(im.resize(SIZE, Image.LANCZOS)).copy()).permute(2, 0, 1)[None].float() / 255; up = F.interpolate(up, size=SIZE[::-1], mode='area').clamp(0, 1)
    l = (up * torch.tensor([.299, .587, .114]).view(1, 3, 1, 1)).sum(1, keepdim=True); g = torch.hypot(F.pad(l[..., 1:] - l[..., :-1], (0, 1)), F.pad(l[..., 1:, :] - l[..., :-1, :], (0, 0, 0, 1)))
    m = F.avg_pool2d(F.pad(F.max_pool2d(g, 5, 1, 2), (3,) * 4, mode='replicate'), 7, 1); m = ((m - .035) / .09).clamp(0, 1); fine = soft - F.avg_pool2d(F.pad(soft, (2,) * 4, mode='replicate'), 5, 1)
    return (soft + fine * .35 * (1 - m) + (up - soft) * m * .8).clamp(0, 1)[0]
def sharp():
    a, b = (torch.load(f'{W}/up/{f}.pth', map_location='cpu', weights_only=True)['params'] for f in ('realesr-general-x4v3', 'realesr-general-wdn-x4v3')); k = 0.35 # keep most of the film grain: it is what skin and stone look real by
    m = Net(); m.load_state_dict({n: a[n] * k + b[n] * (1 - k) for n in a}); return m.eval()
def main():
    todo = names or [n for n in POINTS if os.path.exists(f'{W}/plate/{n}.png')]; todo = [n for n in todo if not os.path.exists(f'{OUT}/{n}.webp') or os.path.getmtime(f'{OUT}/{n}.webp') < os.path.getmtime(f'{W}/plate/{n}.png')]
    if todo:
        from transformers import AutoImageProcessor, AutoModelForDepthEstimation
        up = sharp(); ip = AutoImageProcessor.from_pretrained(f'{W}/depth'); dm = AutoModelForDepthEstimation.from_pretrained(f'{W}/depth').eval()
    for n in todo:
        t = time.time(); im = Image.open(f'{W}/plate/{n}.png').convert('RGB'); x = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)[None].float() / 255
        with torch.inference_mode():
            y = join(im, up(x))
            d = dm(**ip(images=im, return_tensors='pt')).predicted_depth[None]
            d = F.interpolate(d, size=(180, 320), mode='bicubic', align_corners=False); lo, hi = torch.quantile(d, 0.01), torch.quantile(d, 0.99); d = ((d - lo) / (hi - lo)).clamp(0, 1)
            d = F.max_pool2d(d, 5, 1, 2); d = F.avg_pool2d(F.pad(d, (3,) * 4, mode='replicate'), 7, 1); d = F.avg_pool2d(F.pad(d, (2,) * 4, mode='replicate'), 5, 1)[0, 0] # near things grow a little, then soften: no torn edges
        Image.fromarray((y.permute(1, 2, 0).numpy() * 255).round().astype('uint8')).save(f'{OUT}/{n}.webp', quality=84, method=6); Image.fromarray((d.numpy() * 255).round().astype('uint8')).convert('RGB').save(f'{OUT}/{n}_z.webp', quality=72, method=6)
        print(n, os.path.getsize(f'{OUT}/{n}.webp') // 1024, 'KB', round(time.time() - t, 1), 's', flush=True)
    book = {}
    for n, p in POINTS.items():
        if not os.path.exists(f'{OUT}/{n}.webp'): continue
        b = book[n] = {k: v for k, v in p.items()}
        for k in 'is':
            if os.path.exists(f'{OUT}/{n}_{k}.webm'): b[k] = {'e': 'webm'}
    json.dump(book, open(f'{OUT}/shots.json', 'w'), separators=(',', ':')); print(len(book), 'shots')
main()
