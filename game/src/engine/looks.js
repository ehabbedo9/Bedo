import * as T from 'three';
// How skin, eyes, hair and cloth take the light. Pictures are shared: one set of hair locks, one eye, six skins for everybody.
const HEX = (h) => new T.Color(h), LIGHTS = T.ShaderChunk.lights_physical_pars_fragment, NMAP = T.ShaderChunk.normal_fragment_maps;
const SPEC = 'reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;', DIFF = 'reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );';
if (!LIGHTS.includes(SPEC) || !LIGHTS.includes(DIFF) || !NMAP.includes('vec3 mapN')) throw new Error('three changed its light code');
const NOISE = `float hh( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
  float vn( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( hh( i ), hh( i + vec2( 1, 0 ) ), f.x ), mix( hh( i + vec2( 0, 1 ) ), hh( i + vec2( 1, 1 ) ), f.x ), f.y ); }`;
// skin: which picture, its tone, and how much it shines. hair: colour at the root, in light. tip: how far it pales towards the end.
export const WHO = {
  jesus: { skin: 'mm', tone: [0.62, 0.60, 0.53], hair: [0.060, 0.033, 0.019], tip: 1.5 }, baptist: { skin: 'mm', tone: [0.46, 0.42, 0.40], hair: [0.030, 0.018, 0.012], tip: 1.9 }, peter: { skin: 'mm', tone: [0.55, 0.51, 0.46], hair: [0.066, 0.052, 0.042], tip: 1.35, grey: 0.30 }, john: { skin: 'ym', tone: [0.54, 0.56, 0.55], hair: [0.062, 0.034, 0.019], tip: 1.5 },
  judas: { skin: 'ym2', tone: [0.60, 0.58, 0.56], hair: [0.036, 0.021, 0.014], tip: 1.4 }, andrew: { skin: 'mm', tone: [0.48, 0.44, 0.41], hair: [0.030, 0.019, 0.013], tip: 1.4 }, joseph: { skin: 'mm', tone: [0.54, 0.50, 0.46], hair: [0.050, 0.032, 0.022], tip: 1.4, grey: 0.14 }, elder: { skin: 'om', tone: [0.50, 0.50, 0.50], hair: [0.26, 0.245, 0.22], tip: 1.15 },
  shepherd: { skin: 'ym', tone: [0.42, 0.42, 0.41], hair: [0.026, 0.016, 0.011], tip: 1.4 }, mary_young: { lash: 0.75, skin: 'yf', tone: [0.55, 0.49, 0.45], hair: [0.034, 0.019, 0.012], tip: 1.4 }, mary: { lash: 0.75, skin: 'mf', tone: [0.55, 0.50, 0.455], hair: [0.075, 0.058, 0.046], tip: 1.2, grey: 0.35 }, magdalene: { lash: 0.75, skin: 'yf', tone: [0.52, 0.465, 0.44], hair: [0.030, 0.017, 0.011], tip: 1.4 },
  woman: { lash: 0.75, skin: 'mf', tone: [0.50, 0.46, 0.43], hair: [0.028, 0.017, 0.012], tip: 1.4 }, boy: { skin: 'ym', tone: [0.50, 0.50, 0.49], hair: [0.030, 0.018, 0.012], tip: 1.4 }, soldier: { skin: 'ym2', tone: [0.62, 0.60, 0.585], hair: [0.036, 0.022, 0.014], tip: 1.3 },
};
export const who = (n) => n.replace('_lo', '');

export function skinMaterial(name, tex, o = {}) {
  const w = WHO[who(name)], s = tex.skins[w.skin], m = new T.MeshStandardMaterial({ name: 'Skin', map: s.map, normalMap: s.normal, vertexColors: true, envMapIntensity: 0.9 }); m.normalScale = new T.Vector2(0.5, 0.5);
  const u = { pores: { value: tex.pores }, tone: { value: new T.Vector3(...w.tone).multiply(new T.Vector3(...(o.skin ?? [1, 1, 1]))) }, under: { value: new T.Vector3(...w.hair) }, wet: { value: o.sweat ?? 0 }, pale: { value: 0 } }; m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D pores; uniform vec3 tone, under; uniform float wet, pale; ${NOISE}`)
      .replace('#include <map_fragment>', `vec3 sk = texture2D( map, vMapUv ).rgb; float ao = vColor.r, sg = dot( sk, vec3( .3, .59, .11 ) );
        sk = mix( vec3( sg ), sk, .84 ) * tone * vec3( .84, .85, .80 ); vec4 po = texture2D( pores, vMapUv * vec2( 13., 21. ) ); sk *= .93 + .12 * po.b;
        sk = mix( sk, vec3( dot( sk, vec3( .3, .59, .11 ) ) ) * vec3( 1.02, 1., .96 ), pale );
        float st = smoothstep( .25, .75, vn( vMapUv * vec2( 900., 1400. ) ) ); float cap = smoothstep( .40, .32, vMapUv.x ); sk = mix( sk, under * mix( 1.6, 1.0, cap ) + sk * .10 * ( 1. - cap ), vColor.g * mix( .66 + .28 * st, .90 + .08 * st, cap ) );
        sk = mix( sk, vec3( .20, .145, .10 ), vColor.b * ( .25 + .5 * vn( vMapUv * vec2( 90., 140. ) ) ) );
        diffuseColor.rgb = sk * mix( vec3( .022, .012, .010 ), vec3( 1. ), smoothstep( .04, .30, ao ) );`)
      .replace('#include <color_fragment>', '')
      .replace('#include <roughnessmap_fragment>', 'vec4 nrm = texture2D( normalMap, vNormalMapUv ); float roughnessFactor = clamp( nrm.b * .98 + ( po.b - .5 ) * -.10 + vColor.g * .25 - wet * .28, .22, .95 );')
      .replace('#include <normal_fragment_begin>', T.ShaderChunk.normal_fragment_begin.replace(/faceDirection = [^;]+;/, 'faceDirection = gl_FrontFacing ? 1.0 : - 1.0;'))
      .replace('#include <normal_fragment_maps>', NMAP.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3( nrm.xy * 2. - 1., 0. ); mapN.xy += ( po.xy * 2. - 1. ) * .30; mapN.z = sqrt( max( 0., 1. - dot( mapN.xy, mapN.xy ) ) );'))
      // Light sinks in and comes out redder: the edge of every shadow on skin is warm, not grey.
      .replace('#include <lights_physical_pars_fragment>', LIGHTS.replace(DIFF, 'vec3 soft = ( vec3( dot( mix( geometryNormal, sssN, vec3( .75, .35, .2 ).r ), directLight.direction ), dot( mix( geometryNormal, sssN, .35 ), directLight.direction ), dot( mix( geometryNormal, sssN, .2 ), directLight.direction ) ) + vec3( .30, .10, .05 ) ) / vec3( 1.30, 1.10, 1.05 ); soft = clamp( soft, 0., 1. ); soft = soft * ( .85 + .15 * soft ); reflectedLight.directDiffuse += soft * directLight.color * diffuseBRDF * ( 1.0 - F );'))
      .replace('#include <normal_pars_fragment>', '#include <normal_pars_fragment>\nvec3 sssN;')
      .replace('#include <lights_physical_fragment>', 'sssN = nonPerturbedNormal;\n#include <lights_physical_fragment>')
      .replace('#include <aomap_fragment>', `vec3 aoc = pow( vec3( ao ), vec3( .72, .98, 1.08 ) ); reflectedLight.indirectDiffuse *= aoc; reflectedLight.indirectSpecular *= ao * ao; reflectedLight.directDiffuse *= mix( vec3( 1. ), aoc, .55 ); reflectedLight.directSpecular *= mix( .25, 1., ao ) * smoothstep( .03, .2, ao ) * ( 1. - .9 * vColor.g ); reflectedLight.indirectSpecular *= 1. - .9 * vColor.g;
        float rim = pow( 1. - saturate( dot( normal, geometryViewDir ) ), 3.5 ); reflectedLight.indirectDiffuse += rim * diffuseColor.rgb * reflectedLight.indirectDiffuse * vec3( 2.2, 1.3, 1. );`);
  };
  m.customProgramCacheKey = () => 'skin9'; return m;
}

export function eyeMaterial(tex) {
  const m = new T.MeshStandardMaterial({ name: 'Eyes', map: tex.eye, vertexColors: true, roughness: 0.07, envMapIntensity: 1.15 });
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader
      .replace('#include <map_fragment>', `float tooth = step( .5, vColor.g ), ao = vColor.r; vec2 ec = vMapUv - .5; float er = length( ec ); vec3 ey = texture2D( map, vMapUv ).rgb;
        ey = mix( ey * vec3( .86, .82, .80 ), ey, smoothstep( .165, .15, er ) ); diffuseColor.rgb = ey * mix( .16, 1., smoothstep( .05, .8, ao ) );
        if ( tooth > .5 ) { float tx = vMapUv.x * 12., gap = abs( fract( tx ) - .5 ) * 2., side = abs( vMapUv.x - .5 ) * 2.; if ( vMapUv.y < .05 + .10 * gap * gap * gap ) discard; diffuseColor.rgb = vec3( .50, .44, .35 ) * ( 1. - .45 * smoothstep( .80, 1., gap ) ) * mix( 1., .30, smoothstep( .15, .85, side ) ) * mix( 1., .45, smoothstep( .45, 1., vMapUv.y ) ); }`)
      .replace('#include <color_fragment>', '')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( er < .19 ? .045 : .16, .30, tooth );')
      // the clear bulge over the iris catches the light on its own
      .replace('#include <normal_fragment_maps>', 'float bulge = smoothstep( .20, .05, er ) * ( 1. - tooth ); vec3 bn = normal;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        vec3 rf = reflect( - geometryViewDir, normal ); vec3 key = normalize( vec3( -.42, .52, .74 ) ); float cl = smoothstep( .958, .985, dot( rf, key ) ), c2 = smoothstep( .90, .97, dot( rf, normalize( vec3( .5, .15, .85 ) ) ) );
        vec3 lit = reflectedLight.indirectDiffuse / max( diffuseColor.rgb, vec3( .02 ) ) + reflectedLight.directDiffuse * 1.2; reflectedLight.directSpecular += ( 1. - tooth ) * smoothstep( .1, .6, ao ) * ( cl * 2.6 + c2 * .10 ) * ( dot( lit, vec3( .33 ) ) + .02 );
        reflectedLight.indirectSpecular *= mix( 1., .3, tooth ) * smoothstep( .0, .7, ao );`);
  };
  m.customProgramCacheKey = () => 'eye5'; return m;
}

// Ribbons of hair: r = root to tip, g = which ribbon, b = how far out it lies. Two highlights run across the strands, as on real hair.
export function hairMaterial(name, tex, o = {}) {
  const w = WHO[who(name)], m = new T.MeshStandardMaterial({ name: 'Hair', map: tex.hair, vertexColors: true, side: T.DoubleSide, roughness: 0.6, envMapIntensity: 0.75, alphaTest: 0.3 }); m.alphaToCoverage = true;
  const u = { rgb: { value: new T.Vector3(...(o.hair ?? w.hair)) }, tip: { value: w.tip }, lash: { value: w.lash ?? 0.45 }, grey: { value: w.grey ?? 0 } }; m.userData.u = u;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 rgb; uniform float tip, lash, grey; vec3 hT; float hx_;')
      .replace('#include <map_fragment>', `vec4 hx = texture2D( map, vMapUv ); hx_ = .3 + 1.2 * hx.r; vec2 tw = fwidth( vMapUv ) * 1024.; float mip = clamp( log2( max( max( tw.x, tw.y ), 1. ) ), 0., 5. ); diffuseColor.a = hx.a * ( 1. + mip * .13 ) * mix( 1., smoothstep( 0., mix( .006, .055, hx.g ), vColor.r * max( .02, ( vColor.a - .75 ) * 2.4 ) ), step( .5, vMapUv.y > .5 ? 1. : step( vMapUv.x, .75 ) ) ); if ( vMapUv.x > .75 && vMapUv.y < .25 ) { diffuseColor.a *= lash; }
        float bd = 1. - step( .7, vColor.a ); /* a beard: many short hairs, so no single tuft may stand out */ vec3 hc = rgb * mix( mix( .78, .86, bd ), mix( tip, 1. + ( tip - 1. ) * .5, bd ), smoothstep( .0, 1., vColor.r ) ) * mix( .84 + .32 * vColor.g, .93 + .14 * vColor.g, bd ) * mix( .40 + 1.2 * hx.r, .62 + .75 * hx.r, bd ); hc *= mix( vec3( 1. ), vec3( 1.22, 1., .86 ), ( hx.g - .5 ) * .9 ); hc = mix( hc, vec3( .22, .205, .185 ) * ( .35 + .9 * hx.r ), clamp( grey * ( .35 + 1.3 * vColor.g ) + ( hx.g - .5 ) * grey, 0., 1. ) ); hc *= mix( mix( .62, 1., vColor.b ), mix( .74, 1., vColor.b ), bd ) * mix( .86, 1., max( bd, smoothstep( 0., .22, vColor.r ) ) ); diffuseColor.rgb = hc;`)
      .replace('#include <color_fragment>', '')
      .replace('#include <alphatest_fragment>', 'float ign = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( .06711056, .00583715 ) ) ) ); diffuseColor.a = smoothstep( .07, .66, diffuseColor.a ) + ( ign - .5 ) * .20; if ( diffuseColor.a < .10 ) discard;')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal *= faceDirection; nonPerturbedNormal = normal; // both sides of a ribbon share the rounded normals, or ribbons seen from behind turn into dark scales')
      .replace('#include <lights_physical_fragment>', `{ vec3 q0 = dFdx( - vViewPosition ), q1 = dFdy( - vViewPosition ); vec2 s0 = dFdx( vMapUv ), s1 = dFdy( vMapUv ); vec3 g = q1 * s0.x - q0 * s1.x; hT = normalize( g - normal * dot( g, normal ) + 1e-6 ); }\n#include <lights_physical_fragment>`)
      .replace('#include <lights_physical_pars_fragment>', LIGHTS.replace(SPEC, `vec3 hh_ = normalize( directLight.direction + geometryViewDir ); vec3 t1 = normalize( hT + geometryNormal * .16 ), t2 = normalize( hT - geometryNormal * .10 ); float d1 = dot( t1, hh_ ), d2 = dot( t2, hh_ ); float wrap = saturate( dot( geometryNormal, directLight.direction ) * .7 + .3 );
        reflectedLight.directSpecular += directLight.color * wrap * hx_ * ( .010 * pow( sqrt( max( 0., 1. - d1 * d1 ) ), 95. ) + material.diffuseColor * .75 * pow( sqrt( max( 0., 1. - d2 * d2 ) ), 22. ) );`)
        .replace(DIFF, 'float bk = pow( saturate( - dot( geometryViewDir, directLight.direction ) ), 4. ); reflectedLight.directDiffuse += ( saturate( dot( geometryNormal, directLight.direction ) * .72 + .28 ) + bk * 1.6 * ( 1. - saturate( dot( geometryNormal, geometryViewDir ) ) ) ) * directLight.color * diffuseBRDF;'))
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectSpecular *= .30 * vColor.b; reflectedLight.indirectDiffuse *= mix( .7, 1.35, vColor.b );');
  };
  m.customProgramCacheKey = () => 'hair14'; return m;
}

// All clothes in one draw. The picture holds the folds of the finished drape (rg) and the shade inside them (b); it is laid out as the flat pattern, 3.4 m across.
// Vertex colour: g = which piece, b = dust at the hem.
export function clothMaterial(o, tex, folds) {
  const m = new T.MeshStandardMaterial({ name: 'Cloth', map: tex.linen, normalMap: folds, roughness: 1, side: T.DoubleSide, vertexColors: true, envMapIntensity: 0.9 }); m.normalScale = new T.Vector2(1, 1);
  const u = {
    linenN: { value: tex.linenN }, cRobe: { value: HEX(o.robe ?? 0xb7a27e) }, cMantle: { value: HEX(o.mantle ?? 0x7a4a36) }, cBelt: { value: HEX(o.belt ?? 0x4a2f1c) }, cMetal: { value: HEX(o.metal ?? 0x6b6257) },
    stripe: { value: o.stripe ?? 0 }, band: { value: o.band ?? 0.35 }, dust: { value: HEX(o.dust ?? 0x9c8163) }, dustK: { value: o.dustK ?? 0.55 }, wet: { value: 0 }, bare: { value: o.bare ? 1 : 0 }, wear: { value: o.wear ?? 0.5 }, lap: { value: 0 },
  };
  m.userData.u = u;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; varying float vLap; uniform float lap;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvLap = lap * smoothstep( .22, .42, position.y ) * smoothstep( 1.04, .92, position.y ) * step( color.g, .12 ); objectNormal = normalize( mix( objectNormal, normalize( vec3( position.x, .04, position.z + .03 ) ), vLap * .85 ) );').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vRest; varying float vLap; uniform sampler2D linenN; uniform vec3 cRobe, cMantle, cBelt, cMetal, dust; uniform float stripe, band, dustK, wet, wear, bare; float metalK, fold, wl, part, lapH; ${NOISE}`)
      .replace('#include <map_fragment>', `
        part = floor( vColor.g * 4. + .5 ); if ( bare > .5 && part > .5 && part < 1.5 ) discard; if ( bare < .5 && vColor.g - part * .25 > .085 && part < 2.5 && ( part < .5 || part > 1.5 ) ) discard; vec4 fx = texture2D( normalMap, vNormalMapUv ); metalK = step( 2.5, part ); fold = mix( fx.b, vColor.r, metalK ); vec2 mt = vMapUv * 3.4; float wool = part > .5 && part < 1.5 ? 1. : 0.;
        vec2 wv = mt * mix( 6.5, 4.4, wool ); vec3 weave = texture2D( map, wv ).rgb; float slub = texture2D( map, mt * vec2( .9, 1.3 ) + .3 ).g, big = vn( mt * 2.3 ) * .6 + vn( mt * 6.1 ) * .4;
        vec3 base = part < .5 ? cRobe : part < 1.5 ? cMantle : part < 2.5 ? cBelt : cMetal;
        if ( metalK > .5 ) { float by = fract( vRest.y * 17. ); base *= vRest.y < 1.5 ? mix( .3, 1., smoothstep( .02, .14, by ) * smoothstep( 1., .93, by ) ) : 1.; }
        if ( wool > .5 ) { float sx = smoothstep( .35, .5, abs( fract( mt.x * 9. ) - .5 ) ); base = mix( base, cRobe * .8, sx * stripe ); float yy = mt.y - floor( mt.y ); float e = min( abs( mt.x - .10 ), abs( mt.x - 2.2 ) ); base = mix( base, mix( cRobe, base, .45 ), band * ( smoothstep( .020, .016, e ) + .7 * smoothstep( .006, .004, abs( e - .034 ) ) ) ); }
        if ( part > 1.5 && part < 2.5 ) base *= .82 + .36 * step( .5, fract( mt.y * 95. ) );
        base *= mix( vec3( 1. ), mix( vec3( .84, .85, .88 ), vec3( 1.14, 1.10, 1.02 ), big ), wear ); // sun and years have not faded it evenly
        vec3 cl = base * mix( mix( .50, 1.26, saturate( ( weave.g - .5 ) * 1.5 + .5 ) ) * mix( .70, 1.10, slub ) * vec3( 1. ), vec3( .8 + .4 * slub ), metalK );
        cl = mix( cl, dust * .8, clamp( vColor.b * dustK * ( .45 + .9 * big ) + .06 * wear * big, 0., 1. ) );
        wl = smoothstep( wet + .06, wet - .06, vRest.y + ( big - .5 ) * .06 ) * step( .001, wet ); cl *= mix( 1., .58, wl );
        if ( ! gl_FrontFacing ) { cl *= .86; fold = mix( .5, 1., fold ); } fold = mix( fold, 1., vLap * .7 );
        lapH = 0.; if ( vLap > .001 ) { // cloth drawn over the knees: long folds that run down from the belt, and slack that hangs between the legs
          float an = atan( vRest.x, vRest.z + .06 ), n1 = vn( vec2( an * 2.6, vRest.y * 4. ) + 5. ), n2 = vn( vec2( an * 5., vRest.y * 9. ) ), run = .5 + .5 * sin( an * 15. + n1 * 9. ), fine = .5 + .5 * sin( an * 34. + n2 * 7. ), mid = exp( - pow( vRest.x / .085, 2. ) ) * step( 0., vRest.z ), sag = .5 + .5 * sin( ( vRest.y + 3.2 * vRest.x * vRest.x ) * 58. + n1 * 5. );
          float hh = pow( run, 2.2 ) * .016 * ( .35 + n2 ) + fine * .0035; hh = mix( hh, pow( sag, 1.8 ) * .012, mid * .8 ); lapH = hh; fold *= mix( 1., .62 + .38 * smoothstep( .0, .009, hh ), vLap ); } if ( part < .5 ) fold = mix( fold, .74 + .26 * fold, smoothstep( .19, .26, abs( vRest.x ) ) * smoothstep( .70, .82, vRest.y ) ); diffuseColor.rgb = cl; // a sleeve was measured while it hung inside the mantle; it is seen when it comes out`)
      .replace('#include <color_fragment>', '')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( .94 - .08 * weave.g, .55, wl ), .42 + .3 * weave.g, metalK );')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalK * .85;')
      .replace('#include <normal_fragment_maps>', NMAP.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3( ( fx.xy * 2. - 1. ) * ( 1. - metalK ), 0. ); mapN.xy *= 1. - .6 * vLap; mapN.xy += ( texture2D( linenN, wv ).xy * 2. - 1. ) * mix( .55, .7, wool ) * ( 1. - metalK ); mapN.xy *= min( 1., .97 / max( length( mapN.xy ), .001 ) ); mapN.z = sqrt( max( .02, 1. - dot( mapN.xy, mapN.xy ) ) );') + `
        if ( vLap > .01 ) { vec3 p0 = dFdx( - vViewPosition ), p1 = dFdy( - vViewPosition ), r1 = cross( p1, normal ), r2 = cross( normal, p0 ); float dt = dot( p0, r1 ), dh0 = dFdx( lapH ), dh1 = dFdy( lapH ); float sg = sign( dt ) * faceDirection; normal = normalize( abs( dt ) * normal - .78 * vLap * sg * ( dh0 * r1 + dh1 * r2 ) ); }`)
      // thin cloth glows a little when the light is behind it
      .replace('#include <lights_physical_pars_fragment>', LIGHTS.replace(DIFF, 'float thr = saturate( - dot( geometryNormal, directLight.direction ) ) * .16 * ( 1. - metalK ); float wr = saturate( ( dot( geometryNormal, directLight.direction ) + .22 ) / 1.22 ); reflectedLight.directDiffuse += ( wr * directLight.color * ( 1.0 - F ) + thr * directLight.color * vec3( 1.15, .95, .7 ) ) * diffuseBRDF;'))
      .replace('#include <aomap_fragment>', `float ao = fold * fold * .55 + fold * .45; vec3 aoc = pow( vec3( ao ), vec3( .92, 1., 1.06 ) ); reflectedLight.indirectDiffuse *= aoc; reflectedLight.indirectSpecular *= ao; reflectedLight.directDiffuse *= mix( vec3( 1. ), aoc, .5 ); reflectedLight.directSpecular *= mix( .35, 1., ao );
        float fz = pow( 1. - abs( dot( geometryViewDir, normal ) ), 3. ) * ( 1. - metalK ); reflectedLight.indirectDiffuse += fz * .55 * reflectedLight.indirectDiffuse; reflectedLight.directDiffuse += fz * .30 * reflectedLight.directDiffuse;`);
  };
  m.customProgramCacheKey = () => 'cloth18'; return m;
}
