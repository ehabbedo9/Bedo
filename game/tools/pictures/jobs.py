# jobs.py <folder with ref/ and plate/> <width> <height> [name …] : writes the painter's job list for the pictures of the film
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import SHOTS, STYLE, PLAIN, EMPTY, wear
S, w, h, only = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ref = lambda n: f"{S}/{n}.png" if '/' in n else f"{S}/ref/{'jesus_34' if n == 'jesus' else n}.png"
json.dump([dict(out=f'{S}/plate/{n}.png', p=p + wear(n, who) + (PLAIN if n in EMPTY else STYLE), w=w, h=h, seed=seed, refs=[ref(x) for x in who]) for n, (who, p, seed) in SHOTS.items() if not only or n in only], open(f"{S}/{'some' if only else 'plates'}.json", 'w'))
