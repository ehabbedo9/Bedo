# Where the eye rests in each picture (f), what can be touched (marks), and how a shot likes to be seen. Measured by eye in the finished pictures: x to the right, y down, 0 to 1.
# up: on tall phones the picture sits this much above the middle. par: how strongly depth opens when looking around. look: light and colour for this picture only.
from shots import SHOTS
POINTS = {n: {} for n in SHOTS}
def at(n, f=None, *marks, **o):
    p = POINTS[n]
    if f: p['f'] = list(f)
    if marks: p['marks'] = [list(m) for m in marks]
    p.update(o)
# where the eye rests: the face, or what matters
for line in '''f1 .59 .33 | f2 .49 .45 | f3 .5 .4 | f4 .54 .33 | f5 .5 .65 | 1a .5 .55 | 1b .43 .6 | 1c .49 .5 | 1d .48 .45 | 1e .5 .5 | 1f .5 .4 | 1g .5 .6 | 1h .51 .4 | 1i .53 .4 | 1j .45 .55 | 1k .51 .4 | 2a .51 .5 | 2b .54 .32 | 2c .52 .3 | 2d .5 .4 | 2e .5 .25 | 2f .52 .35 | 2g .5 .5 | 2h .57 .32 | 2i .5 .5 | 2j .51 .35 | 3a .54 .28 | 3b .55 .3 | 3c .37 .5 | 3d .57 .3 | 3e .5 .3 | 3f .5 .45 | 3g .5 .5 | 4a .55 .45 | 4b .66 .3 | 4c .6 .33 | 4d .49 .33 | 4e .5 .4 | 4f .5 .3 | 4g .52 .27 | 4h .55 .35 | 4i .52 .32 | 5a .5 .45 | 5b .5 .5 | 5c .505 .45 | 5d .515 .5 | 6a .51 .4 | 6b .5 .45 | 6c .52 .33 | 6d .5 .33 | 6e .46 .4 | 6f .49 .65 | 6g .51 .4 | 6h .53 .4 | 6i .52 .4 | 6j .56 .4 | 7a .57 .5 | 7b .5 .35 | 7c .62 .4 | 7d .5 .5 | 7e .49 .45 | 7f .5 .6 | 7g .55 .5 | 7h .52 .4 | 7i .49 .4 | 7j .52 .33 | 7k .5 .5 | 8a .5 .62 | 8b .5 .4 | 8c .49 .4 | 8d .5 .45 | 8e .5 .45 | 8f .49 .35 | 8g .5 .5 | 8h .49 .4 | 9a .5 .5 | 9b .55 .6 | 9c .5 .45 | 9d .65 .33 | 9e .5 .4 | 9f .5 .33 | aa .45 .45 | ab .5 .7 | ac .56 .33 | ad .67 .38 | ae .5 .35 | t .51 .5'''.split('|'): n, x, y = line.split(); POINTS[n]['f'] = [float(x), float(y)]
at('1b', None, (.426, .61), (.81, .59)); at('1g', None, (.38, .48), (.69, .35), (.486, .72)); at('2c', None, (.8, .4)); at('3a', None, (.12, .62), (.84, .84)); at('4a', None, (.13, .44), (.255, .5), (.78, .62), (.885, .3))
at('3c', None, (.35, .5)); at('6h', None, (.445, .6))
at('5a', None, (.85, .13), (.1, .45)); at('6b', None, (.636, .46), (.1, .42)); at('7g', None, (.727, .38)); at('9a', None, (.29, .6), (.58, .55))
at('f4', None, (.505, .7))
at('7d', look=dict(exposure=.72, tint=[.92, .96, 1.08])) # the sky came out too bright for that night
at('6f', None, (.476, .7)); at('7e', None, (.27, .6)); at('8c', None, (.47, .7)); at('8d', None, (.318, .74)); at('aa', None, (.36, .3)); at('ab', None, (.5, .8))
at('8b', look=dict(exposure=.78, sat=.82, tint=[.95, .98, 1.05])); at('8e', look=dict(exposure=.5, sat=.7, tint=[.92, .97, 1.08])) # one day, one weather
at('3f', z=1.0)
at('3f', (.29, .45), min=.5)
for n, w in dict([('1a', .58), ('1c', .52), ('1d', .6), ('1g', .52), ('2e', .52), ('4a', .6), ('6b', .56), ('7g', .54), ('8g', .54), ('9c', .58)]).items(): POINTS[n]['min'] = w # on a phone held upright, at least this much of the width is shown
at('7k', (.62, .58), min=.5) # the embers and the rooster
