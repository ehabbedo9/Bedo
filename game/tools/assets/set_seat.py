"""One flat field stone, low enough to sit on."""
from setlib import *
o=prop('namaqualand_boulder_05',(0,-.03,0),.62,.6,900,1.); print('top',max(v.co.z for v in o.data.vertices) if hasattr(o,'data') else '')
occluder(-.02); bake('seat',512,max(8,SPP//2),1.05,'COLOR')
