R=lambda a,c,f:dict(asian=a,caucasian=c,african=f)
YM='young_caucasian_male/young_lightskinned_male_diffuse.png'; YM2='young_caucasian_male2/young_lightskinned_male_diffuse2.png'; YF='young_caucasian_female/young_lightskinned_female_diffuse.png'; MM='middleage_caucasian_male/middleage_lightskinned_male_diffuse.png'
MF='middleage_caucasian_female/middleage_lightskinned_female_diffuse.png'; OM='old_caucasian_male/old_lightskinned_male_diffuse.png'
import os
S_=os.environ['ASSET_DIR']+'/packs/hm08-mh_system_CC0/assets/skins/'
def sk(x):
    d,f=x.split('/'); return x if os.path.exists(S_+x) else d+'/'+[g for g in sorted(os.listdir(S_+d)) if 'diffuse' in g][0]
BLK=(.016,.010,.007); BRN=(.035,.018,.010); GRY=(.20,.18,.16); WHT=(.42,.40,.37)
T1=(.93,.77,.65); T2=(.82,.68,.56); T3=(.74,.58,.46)
SPECS={
 'jesus':dict(macro=dict(age=.56,height=.56,weight=.42,muscle=.5,race=R(.1,.7,.2)),face={'nose/nose-hump-incr':.35,'nose/nose-scale-vert-incr':.25,'head/head-rectangular':.25,'cheek/cheek-bones-incr':.3,'eyes/eye-scale-incr':.32,'cheek/cheek-volume-decr':.2,'chin/chin-width-incr':.15},skin=MM,hair='long01',hair_len=.115,wave=.15,hair_n=1.05,beard_n=1.1,hair_rgb=(.032,.017,.009),beard_len=.6,mantle=True,lod=.8),
 'baptist':dict(macro=dict(age=.56,height=.6,weight=.3,muscle=.68,race=R(.05,.6,.35)),face={'nose/nose-curve-convex':.6,'nose/nose-scale-vert-incr':.4,'cheek/cheek-volume-decr':.8,'forehead/forehead-trans-forward':.4,'head/head-diamond':.4,'eyes/eye-trans-in':.2},skin=MM,tint=T3,hair='long01',hair_len=.16,wave=.26,freq=2.2,hair_n=.8,hair_rgb=BLK,beard_len=1.35,hem=.42,sleeve=.45,lod=.7),
 'peter':dict(macro=dict(age=.68,height=.5,weight=.62,muscle=.66,race=R(.05,.75,.2)),face={'nose/nose-volume-incr':.6,'nose/nose-width2-incr':.5,'head/head-square':.7,'chin/chin-width-incr':.5,'forehead/forehead-scale-vert-incr':.3,'mouth/mouth-scale-horiz-incr':.3},skin=MM,tint=T2,hair='short04',hair_rgb=(.06,.05,.042),beard_len=.95,lod=.62),
 'john':dict(macro=dict(age=.42,height=.5,weight=.4,muscle=.42,race=R(.1,.75,.15)),face={'head/head-oval':.7,'nose/nose-point-up':.2,'eyes/eye-scale-incr':.4,'chin/chin-triangle':.4,'mouth/mouth-upperlip-volume-incr':.4},skin=YM,tint=T1,hair='long01',hair_len=.03,wave=.22,freq=2.0,hair_n=.75,hair_rgb=BRN,beard=False,lod=.62),
 'judas':dict(macro=dict(age=.55,height=.55,weight=.45,muscle=.45,race=R(.1,.75,.15)),face={'head/head-oval':.4,'nose/nose-width1-decr':.4,'cheek/cheek-bones-incr':.5,'mouth/mouth-lowerlip-volume-decr':.4},skin=YM2,tint=T1,hair='short02',hair_rgb=BRN,beard_len=.55,lod=.55),
 'andrew':dict(macro=dict(age=.6,height=.52,weight=.5,muscle=.55,race=R(.1,.55,.35)),face={'head/head-round':.5,'nose/nose-hump-incr':.5,'nose/nose-width3-incr':.4,'forehead/forehead-temple-incr':.4,'eyes/eye-corner2-down':.4},skin=MM,tint=T3,veil=True,hair_rgb=BLK,beard_len=.8,mantle=True,lod=.5),
 'joseph':dict(macro=dict(age=.62,height=.55,weight=.48,muscle=.6,race=R(.1,.65,.25)),face={'head/head-rectangular':.6,'nose/nose-scale-depth-incr':.4,'cheek/cheek-bones-incr':.4,'eyes/eye-bag-incr':.5},skin=MM,tint=T2,veil=True,hair_rgb=BRN,beard_len=.9,mantle=True,lod=.62),
 'elder':dict(macro=dict(age=.93,height=.45,weight=.42,muscle=.35,race=R(.1,.6,.3)),face={'nose/nose-hump-incr':.6,'nose/nose-point-down':.4,'cheek/cheek-volume-decr':.9,'head/head-age-incr':.6},skin=OM,tint=T2,veil=True,hair_rgb=WHT,beard_len=1.3,mantle=True,lod=.55),
 'shepherd':dict(macro=dict(age=.48,height=.5,weight=.42,muscle=.6,race=R(.1,.45,.45)),face={'nose/nose-width2-incr':.5,'mouth/mouth-lowerlip-volume-incr':.4,'head/head-triangular':.3},skin=YM,tint=T3,veil=True,hair_rgb=BLK,beard_len=.4,hem=.3,lod=.5),
 'mary_young':dict(macro=dict(gender=0.,age=.42,height=.45,weight=.42,muscle=.35,race=R(.15,.7,.15)),face={'head/head-oval':.8,'nose/nose-scale-vert-incr':.2,'eyes/eye-scale-incr':.4,'mouth/mouth-cupidsbow-incr':.3},skin=YF,tint=T1,veil=True,hair_rgb=BRN,brows='eyebrow009',lod=.7),
 'mary':dict(macro=dict(gender=0.,age=.72,height=.45,weight=.46,muscle=.35,race=R(.15,.7,.15)),face={'head/head-oval':.6,'nose/nose-scale-vert-incr':.3,'eyes/eye-scale-incr':.3,'eyes/eye-bag-incr':.6,'cheek/cheek-volume-decr':.4},skin=MF,tint=T1,veil=True,hair_rgb=GRY,brows='eyebrow009',mantle=True,lod=.6),
 'magdalene':dict(macro=dict(gender=0.,age=.52,height=.52,weight=.42,muscle=.42,race=R(.1,.65,.25)),face={'head/head-diamond':.5,'nose/nose-hump-incr':.3,'cheek/cheek-bones-incr':.5,'mouth/mouth-scale-horiz-incr':.3},skin=YF,tint=T2,veil=True,hair_rgb=BLK,brows='eyebrow009',lod=.55),
 'woman':dict(macro=dict(gender=0.,age=.62,height=.42,weight=.6,muscle=.42,race=R(.1,.5,.4)),face={'head/head-round':.6,'nose/nose-volume-incr':.5,'cheek/cheek-volume-incr':.4},skin=MF,tint=T3,veil=True,hair_rgb=BLK,brows='eyebrow009',lod=.42),
 'boy':dict(macro=dict(gender=1.,age=.24,height=.5,weight=.45,muscle=.4,race=R(.1,.6,.3)),face={'head/head-round':.3,'eyes/eye-scale-incr':.3},skin=YM,tint=T2,hair='short02',hair_rgb=BLK,beard=False,hem=.22,lod=.42),
 'soldier':dict(macro=dict(age=.55,height=.58,weight=.5,muscle=.72,race=R(.05,.85,.1)),face={'head/head-square':.6,'chin/chin-prominent-incr':.5,'nose/nose-greek-incr':.5},skin=YM2,tint=T1,helmet=True,armor=True,belt=False,beard=False,hem=.5,sleeve=.4,mantle=False,lod=.5),
}
for v in SPECS.values():
    v['skin']=sk(v['skin'])
    if v.get('veil') and v.get('macro',{}).get('gender',1)>.5: v.setdefault('veil_w',.40); v.setdefault('veil_l',.68); v.setdefault('veil_brow',-.30)
    elif v.get('veil'): v.setdefault('veil_brow',-.20)
