"""The shepherds' night camp, and two sheep (exported apart so the game can instance them)."""
from setlib import *
which=sys.argv[2] if len(sys.argv)>2 else 'camp'; rng=np.random.default_rng(5)
if which=='camp':
    bark=tex('bark_brown_02',.5,(.34,.25,.18)); wl=tex('wool_boucle',.4,(.12,.075,.045)); wl2=tex('wool_boucle',.4,(.22,.17,.12)); ash=plain('ash',(.06,.055,.05))
    for k in range(11): a=k*.571; prop('stone_01' if k%3 else 'namaqualand_boulder_05',(.46*math.cos(a),-.03,.46*math.sin(a)),(2.3 if k%3 else .20)+(.4 if k%3 else .03)*rng.random(),a*3,420,1.)
    lathe('ash',(0,.0,0),[(0,.045),(.2,.035),(.36,.012),(.42,-.01)],ash,24)
    for k in range(7): a=k*.9+.3; tube('log',[(.33*math.cos(a),.03,.33*math.sin(a)),(.12*math.cos(a),.13,.12*math.sin(a)),(-.06*math.cos(a),.24,-.06*math.sin(a))],[.036,.032,.022],bark,8,1.6)
    for x,z,r,m in((-1.25,-.5,.5,wl),(1.3,-.35,-.4,wl2)): grid('mat',lambda u,v,x=x,z=z,r=r:((lambda p,q_:(x+p*math.cos(r)-q_*math.sin(r),.022+.016*fbm((p*3,q_*3,x)),z+p*math.sin(r)+q_*math.cos(r)))(-.42+.84*u,-.85+1.7*v)),14,24,m)
    jar(-.95,0,.35,.7); occluder(-.0); bake('camp',1024,max(8,SPP//2),1.05,'COLOR')
else:
    wool=tex('wool_boucle',.55,(.40,.34,.26)); face=plain('face',(.16,.12,.10)); lying=which=='sheep_lie'
    mb=bpy.data.metaballs.new('m'); mo=bpy.data.objects.new('m',mb); sc.collection.objects.link(mo); mb.resolution=.03; mb.threshold=.55
    def el(x,y,z,r,sx=1,sy=1,sz=1): e=mb.elements.new(type='ELLIPSOID'); e.co=B(x,y,z); e.radius=r; e.size_x,e.size_y,e.size_z=sx,sz,sy
    y0=.30 if lying else .62
    for z,r in((-.34,.36),(-.12,.38),(.12,.38),(.33,.35)): el(0,y0,z,r,1.0,.92,1.1)
    el(0,y0+.13,.52,.24); el(0,y0+.27,.60,.17); 
    if lying: el(.17,.13,.42,.17,1,.7,1.4); el(-.17,.13,.42,.17,1,.7,1.4); el(.2,.14,-.36,.2,1,.8,1.4); el(-.2,.14,-.36,.2,1,.8,1.4)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); q=bmesh.new(); q.from_mesh(me); bpy.data.objects.remove(mo); q.normal_update()
    for v in q.verts: v.co+=v.normal*(.030*noise.noise(v.co*13)+.018*noise.noise(v.co*29)+.03*noise.noise(v.co*4))
    b=add('body',q,wool,True,1.); md=b.modifiers.new('d','DECIMATE'); md.ratio=min(1,3600/max(1,len(b.data.polygons)*2)); bpy.context.view_layer.objects.active=b; b.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
    hy=y0+.40
    def head(u,v): a=u*2*math.pi; r=np.interp(v,[0,.12,.4,.75,.92,1],[0,.075,.088,.058,.045,0]); d=v*.27; return (r*.85*math.cos(a),hy+.05-d*.55+r*math.sin(a),.62+d*.9)
    grid('head',head,20,14,face,1.4)
    for sx in(-1,1): grid('ear',lambda u,v,sx=sx:(sx*(.06+.13*v),hy+.035-.05*v+.02*math.sin(math.pi*u),.66+(.035*math.sin(math.pi*min(1,v+.12)))*(u*2-1)),4,6,face)
    if not lying:
        for sx in(-1,1):
            for z in(-.32,.36): tube('leg',[(sx*.15,.42,z),(sx*.15,.22,z+.02),(sx*.15,.0,z)],[.05,.032,.034],face,8)
    occluder(-.0); bake(which,512,max(8,SPP//2),1.05,'COLOR')
