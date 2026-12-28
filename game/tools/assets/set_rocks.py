"""The seat on the hillside: one boulder with a flat top and a few stones."""
from setlib import *
for n,x,z,s,r in(('namaqualand_boulder_05',.05,-3.75,1.15,.15),('namaqualand_boulder_03',-3.9,-6.4,.8,1.),('namaqualand_boulder_05',4.9,-6.6,1.3,2.),('stone_01',.95,-3.2,1.8,.4),('stone_01',-.9,-3.0,2.2,2.),('namaqualand_boulder_05',-1.35,-4.6,.5,1.2)): prop(n,(x,-.08,z),s,r,1800,1.)
occluder(-.02); bake('rocks',1024,max(8,SPP//2),1.05,'COLOR')
