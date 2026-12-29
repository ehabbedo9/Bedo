# Where the eye rests in each picture (f), what can be touched (marks), and how a shot likes to be seen. Measured by eye in the finished pictures: x to the right, y down, 0 to 1.
# up: on tall phones the picture sits this much above the middle. par: how strongly depth opens when looking around. look: light and colour for this picture only.
from shots import SHOTS
POINTS = {n: {} for n in SHOTS}
def at(n, f=None, *marks, **o):
    p = POINTS[n]
    if f: p['f'] = list(f)
    if marks: p['marks'] = [list(m) for m in marks]
    p.update(o)
at('1b', None, (.426, .61), (.81, .59)); at('1g', None, (.38, .48), (.69, .35), (.486, .72)); at('2c', None, (.8, .4)); at('3a', None, (.12, .62), (.84, .84)); at('4a', None, (.13, .44), (.255, .5), (.78, .62), (.885, .3))
at('3c', None, (.35, .5)); at('6h', None, (.445, .6))
at('5a', None, (.8, .12), (.15, .6)); at('6b', None, (.636, .46), (.1, .42)); at('7g', None, (.727, .38)); at('9a', None, (.29, .6), (.58, .55))
at('f4', None, (.505, .7))
at('7d', look=dict(exposure=.72, tint=[.92, .96, 1.08])) # the sky came out too bright for that night
