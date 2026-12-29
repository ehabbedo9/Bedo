# films.py WORK [w h frames] > jobs.json : the list for film.py, the moments that matter most first.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import MOTION, LONG
FIRST = '9e 5a 8b 2f 6h 7b ac ad 4i 6i 9f 9d 7j 6g ae aa t f1 f3 f2 f4 3e 3d 4b 4h 2h 2g 6c 6j 6a 7c 1k 1j 1h 1g 8d 8c 8h 5c 5d 2j 3c 4e 3a 2b 2c 1f 7h 7i 7e 6d 6e 8f 3f'.split()
W = sys.argv[1]; w, h, n = (int(x) for x in (sys.argv[2:] or [960, 544, 49])); names = FIRST + [x for x in MOTION if x not in FIRST]
print(json.dumps([dict(img=f'{W}/plate/{x}.png', p=MOTION[x][k], out=f'{W}/film/{x}_{k}.mp4', w=w, h=h, n=73 if x in LONG else n, seed=1) for x in names for k in 'si' if k in MOTION[x]]))
