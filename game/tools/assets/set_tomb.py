"""A rock-cut tomb in a low cliff: doorway, chamber with a bench, folded linen, and the round stone rolled aside."""
from setlib import *
rk=tex('rock_boulder_dry',4.2,(.95,.82,.64)); cut=tex('plastered_wall_04',1.5,(.66,.55,.41),bump=2.); st=tex('rock_boulder_dry',1.7,(.88,.78,.64)); ln=tex('rough_linen',.35,(.96,.92,.84)); gr=tex('rock_ground_02',1.8,(1.5,1.25,.98)); DW,DH=.55,1.42
def sd(x,y): return max(abs(x)-DW,y-DH)     # distance outside the doorway
def cliff(u,v):
    x=-9+18*u; y=-.25+6.6*v; top=5.2+.9*fbm((x*.22,2.,0),3)-.045*x*x*.55; y=min(y,top+.12*fbm((x*2,y,1))); d=max(0,sd(x,y)); k=min(1,d/1.1)**1.3
    n=1.05*fbm((x*.33,y*.42,7.),4)+.42*abs(fbm((x*.9,y*1.1,3.),4))+.10*fbm((x*3.4,y*3.4,1.),3); z=-.55*k*n-.16*max(0,y-1.2)**1.35*.5-.03*x*x*.35*(-1); return (x,y,z*1.0-.05*k-(max(0,y-top+.02)*6))
def keep(u,v): return sd(-9+18*u,-.25+6.6*v)>.0
grid('cliff',cliff,150,62,rk,.8,False,keep)
# dressed frame round the door, passage and chamber
for sx in(-1,1): box('jamb',(sx*(DW+.13),DH/2-.05,.0),(.26,DH+.2,.42),cut,.025,.018,cut=3,seed=sx,weight=1.8)
box('lintel',(0,DH+.14,.0),(2*DW+.62,.30,.46),cut,.03,.02,cut=3,seed=5,weight=1.8); box('sill',(0,-.03,.05),(2*DW+.1,.1,.5),cut,.02,.015,cut=2)
CW,CD,CH=1.45,2.7,1.9; und=lambda a,b:.05*fbm((a*2,b*2,6))
grid('cb',lambda u,v:(-CW+2*CW*u,CH*v,-.35-CD+und(u*3,v*2)),16,12,cut); grid('cl',lambda u,v:(-CW+und(u*3+5,v*2),CH*v,-.35-CD*u),16,12,cut,1.,True); grid('cr',lambda u,v:(CW-und(u*3+9,v*2),CH*v,-.35-CD*u),16,12,cut); grid('cc',lambda u,v:(-CW+2*CW*u,CH-und(u*3,v*3),-.35-CD*v),12,12,cut,1.,True); grid('cfl',lambda u,v:(-CW+2*CW*u,.02+und(u*3,v*4)*.3,.25-(CD+.65)*v),14,14,cut)
for sx in(-1,1): grid('cf',lambda u,v,sx=sx:(sx*(DW+(CW-DW)*u),CH*v,-.33),6,8,cut,1.,sx>0)
grid('cft',lambda u,v:(-DW+2*DW*u,DH+(CH-DH)*v,-.33),6,3,cut,1.,True)
box('bench',(0,.30,-2.62),(2.7,.60,.80),cut,.03,.02,cut=4,weight=1.6)
grid('shroud',lambda u,v:(-.95+1.7*u,.605+.025*abs(math.sin(u*14+v*3))*math.sin(math.pi*v)+.02*fbm((u*9,v*5,1)),-2.86+.46*v),40,14,ln,2.2)
for k in range(3): box('napkin',(1.05,.625+k*.022,-2.6),(.26-.01*k,.022,.22),ln,.008,.006,cut=2,seed=k,weight=2.4)
# the stone, standing in its groove
q=bmesh.new(); R,TH=.98,.30; rows=[]; N=56
for r,z in[(0,.5),(.35,.52),(.75,.5),(.93,.46),(1.,.3),(1.01,0),(1.,-.3),(.93,-.46),(.75,-.5),(.35,-.5),(0,-.5)]: rows.append([q.verts.new((R*r*math.cos(a)*(1+.02*math.sin(5*a)+.012*math.sin(11*a+1)),R*r*math.sin(a)*(1+.02*math.sin(5*a)),z*TH+.018*fbm((r*math.cos(a)*3,r*math.sin(a)*3,z*2)))) for a in np.linspace(0,2*math.pi,N,endpoint=False)])
for a,b in zip(rows,rows[1:]):
    for i in range(N): q.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
bmesh.ops.remove_doubles(q,verts=q.verts[:],dist=1e-4); bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); M=Matrix.Rotation(math.pi/2,4,'X')
for v in q.verts: p=M@v.co; v.co=V((p.x,p.y,p.z))+B(1.78,R-.04,.50)
add('stone',q,st,True,1.6); box('groove',(.6,-.02,.50),(4.4,.10,.52),cut,.03,.03,cut=3)
grid('apron',lambda u,v:(-5+10*u,(.035+.05*fbm((u*9,v*5,3)))*math.sin(math.pi*min(1,max(0,u)))**.5*(1-v)-.03*v,.1+2.6*v),50,14,gr,.7)
for n,x,z,s,r in(('namaqualand_boulder_05',-2.3,.75,0.70,.3),('namaqualand_boulder_05',-3.2,1.1,1.08,2.),('namaqualand_boulder_05',3.4,1.0,0.92,4.),('namaqualand_boulder_03',-5.4,1.3,1.0,1.),('namaqualand_boulder_05',5.6,1.5,.9,.4),('stone_01',-1.4,.95,2.,1.),('stone_01',2.6,1.35,2.6,3.)): prop(n,(x,-.08,z),s,r,1300,.8)
occluder(-.02); bake('tomb',2048,max(8,SPP//2),1.05,'COLOR')
