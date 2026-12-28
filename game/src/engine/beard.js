import * as T from 'three';
// A beard grown on the face itself: thin shells over the cheek, jaw, chin and lip, each drawing the hairs that are still that long.
// The face layout is the same for every character, so one map of "where hair grows" serves all of them.
const st = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mask = (u, v) => { // u runs down the face, d is the distance from its middle line
  const d = Math.abs(v - 0.517), edge = u < 0.888 ? 0.108 - (0.048 * (u - 0.845)) / 0.043 : 0.0, top = u < 0.888 ? st(0.838, 0.856, u) * st(edge - 0.007, edge + 0.008, d) : u < 0.9 ? Math.max(st(edge - 0.007, edge + 0.008, d) * st(0.03, 0.045, d), st(0.8885, 0.893, u)) : 1;
  const ex = (u - 0.907) / 0.0098, ey = d / 0.031, lips = st(0.92, 1.3, Math.hypot(ex, ey)), soul = u > 0.914 && u < 0.924 && d > 0.008 && d < 0.03 ? 0.45 : 1; return top * lips * soul * (1 - st(0.118, 0.131, d)) * (1 - st(0.952, 0.972, u + d * 0.1));
};
const length = (u, v) => { const d = Math.abs(v - 0.517); return u < 0.9 && d < 0.05 ? 0.42 : 0.3 + 0.7 * st(0.89, 0.925, u) * (1 - 0.45 * st(0.05, 0.11, d)); };
export const HAIR = { john: [0.07, 0.045, 0.03], jesus: [0.085, 0.048, 0.027], baptist: [0.075, 0.046, 0.028], peter: [0.17, 0.155, 0.14], judas: [0.05, 0.032, 0.022], andrew: [0.07, 0.046, 0.032], joseph: [0.1, 0.075, 0.056], elder: [0.42, 0.39, 0.35], shepherd: [0.06, 0.038, 0.026] };
export const BEARD = { john: 0.0045, jesus: 0.02, baptist: 0.034, peter: 0.026, judas: 0.013, andrew: 0.022, joseph: 0.026, elder: 0.036, shepherd: 0.012 };
const vdc = (i) => { let r = 0, f = 0.5; for (i += 1; i; i >>= 1, f /= 2) r += f * (i & 1); return r; };
export function growBeard(scene, name, shells) {
  const who = name.replace('_lo', ''), len = BEARD[who]; if (!len) return; let skin, hair; scene.traverse((n) => { if (n.isSkinnedMesh) { const k = n.material.name.replace(/[.\d_]+$/, ''); if (k === 'Skin') skin = n; if (k === 'Hair') hair = n; } }); if (!skin) return; const N = shells ?? (name.endsWith('_lo') ? 6 : 14);
  if (hair) { const g = hair.geometry, uv = g.attributes.uv, I = g.index.array, keep = []; for (let i = 0; i < I.length; i += 3) if (!(uv.getX(I[i]) > 0.5 && uv.getY(I[i]) < 0.5)) keep.push(I[i], I[i + 1], I[i + 2]); g.setIndex(keep); } // the old card beard
  const g = skin.geometry, P = g.attributes.position, NO = g.attributes.normal, U = g.attributes.uv, I = g.index.array, M = new Float32Array(P.count); for (let i = 0; i < P.count; i++) { const u = U.getX(i), v = U.getY(i); M[i] = u > 0.8 && v > 0.36 && v < 0.67 ? mask(u, v) : 0; }
  const map = new Map(), src = [], tri = []; for (let i = 0; i < I.length; i += 3) if (M[I[i]] + M[I[i + 1]] + M[I[i + 2]] > 0.03) for (let k = 0; k < 3; k++) { const x = I[i + k]; if (!map.has(x)) { map.set(x, src.length); src.push(x); } tri.push(map.get(x)); }
  const n = src.length, pos = new Float32Array(n * N * 3), nor = new Float32Array(n * N * 3), uv = new Float32Array(n * N * 2), fur = new Float32Array(n * N * 2), idx = new Uint16Array(tri.length * N), jn = new Uint16Array(n * N * 4), wt = new Float32Array(n * N * 4), p = new T.Vector3(), q = new T.Vector3();
  const order = [...Array(N).keys()].sort((a, b) => vdc(a) - vdc(b)); // every prefix of the shells is evenly spread, so a distant beard can draw only the first few
  for (let s = 0; s < N; s++) { const h = (order[s] + 0.35) / N; for (let k = 0; k < n; k++) { const i = src[k], o = s * n + k, u = U.getX(i), v = U.getY(i), L = len * length(u, v) * (0.35 + 0.65 * M[i]) * h; p.fromBufferAttribute(P, i); q.fromBufferAttribute(NO, i); p.addScaledVector(q, L * 0.62 + 0.0006); p.y -= L * 0.7 * h; p.z += L * 0.12 * h; p.toArray(pos, o * 3); q.y -= 0.25 * h; q.normalize().toArray(nor, o * 3); uv[o * 2] = u; uv[o * 2 + 1] = v; fur[o * 2] = h; fur[o * 2 + 1] = M[i]; for (let c = 0; c < 4; c++) { jn[o * 4 + c] = g.attributes.skinIndex.getComponent(i, c); wt[o * 4 + c] = g.attributes.skinWeight.getComponent(i, c); } } for (let k = 0; k < tri.length; k++) idx[s * tri.length + k] = tri[k] + s * n; }
  if (n * N > 65535) throw new Error('beard too dense'); const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(pos, 3)); G.setAttribute('normal', new T.BufferAttribute(nor, 3)); G.setAttribute('uv', new T.BufferAttribute(uv, 2)); G.setAttribute('fur', new T.BufferAttribute(fur, 2)); G.setAttribute('skinIndex', new T.BufferAttribute(jn, 4)); G.setAttribute('skinWeight', new T.BufferAttribute(wt, 4)); G.setIndex(new T.BufferAttribute(idx, 1));
  if (g.morphAttributes.position) { G.morphTargetsRelative = g.morphTargetsRelative; G.morphAttributes.position = g.morphAttributes.position.map((m) => { const a = new Float32Array(n * N * 3); for (let o = 0; o < n * N; o++) { const i = src[o % n]; a[o * 3] = m.getX(i); a[o * 3 + 1] = m.getY(i); a[o * 3 + 2] = m.getZ(i); } const b = new T.BufferAttribute(a, 3); b.name = m.name; return b; }); }
  const mat = new T.MeshStandardMaterial({ name: 'Beard', roughness: 0.85 }), mesh = new T.SkinnedMesh(G, mat); mesh.name = 'Beard'; mesh.morphTargetDictionary = { ...skin.morphTargetDictionary }; mesh.morphTargetInfluences = skin.morphTargetInfluences?.map(() => 0); mesh.position.copy(skin.position); mesh.quaternion.copy(skin.quaternion); mesh.scale.copy(skin.scale); skin.parent.add(mesh); mesh.bind(skin.skeleton, skin.bindMatrix); mesh.userData.rgb = HAIR[who]; mesh.geometry.userData.shells = [N, tri.length]; return mesh;
}
export function beardMaterial(rgb) {
  const m = new T.MeshStandardMaterial({ roughness: 0.8, envMapIntensity: 0.7 }); m.color.setRGB(...rgb); m.alphaToCoverage = true; m.name = 'Beard';
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fur; varying vec2 vFur, vSk;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFur = fur; vSk = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vFur, vSk; vec3 h3( vec2 p ){ vec3 a = fract( vec3( p.xyx ) * vec3( .1031, .1030, .0973 ) ); a += dot( a, a.yxz + 33.33 ); return fract( ( a.xxy + a.yzz ) * a.zyx ); }
      float vn( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h3( i ).x, h3( i + vec2( 1, 0 ) ).x, f.x ), mix( h3( i + vec2( 0, 1 ) ).x, h3( i + vec2( 1, 1 ) ).x, f.x ), f.y ); }
      float grows( vec2 s ){ s += ( vec2( vn( s * 210. ), vn( s * 210. + 31. ) ) - .5 ) * vec2( .0045, .006 ); float u = s.x, d = abs( s.y - .517 ), edge = .108 - 1.116 * ( u - .845 );
        float cheek = smoothstep( .836, .858, u ) * smoothstep( edge - .010, edge + .010, d ), lip = max( smoothstep( .03, .045, d ), smoothstep( .8885, .893, u ) ), top = u < .888 ? cheek : u < .9 ? lip : 1.;
        float lips = smoothstep( .92, 1.3, length( vec2( ( u - .907 ) / .0098, d / .031 ) ) ), soul = u > .914 && u < .924 && d > .008 && d < .03 ? .45 : 1.; return top * lips * soul * ( 1. - smoothstep( .116, .133, d ) ) * ( 1. - smoothstep( .950, .974, u + d * .1 ) ); }`)
      .replace('#include <color_fragment>', `
      float h = vFur.x, k = grows( vSk ); vec2 g = vSk * 520.; vec2 c0 = floor( g / 5. ), f0 = fract( g / 5. ); f0 = f0 * f0 * ( 3. - 2. * f0 );
      vec2 cl = mix( mix( h3( c0 ).xy, h3( c0 + vec2( 1, 0 ) ).xy, f0.x ), mix( h3( c0 + vec2( 0, 1 ) ).xy, h3( c0 + vec2( 1, 1 ) ).xy, f0.x ), f0.y ) - .5;
      vec2 q = g + cl * h * 4.2, c = floor( q ), f = fract( q ) - .5; vec3 r = h3( c + 7. ); float len = k * ( .45 + .55 * r.x ), away = length( f - ( r.yz - .5 ) * .5 );
      float hair = step( h, len ) * smoothstep( .56 - .34 * h / max( len, .01 ), .30 - .26 * h / max( len, .01 ), away ), far = clamp( max( fwidth( g.x ), fwidth( g.y ) ) * 1.1 - .35, 0., 1. );
      float mean = smoothstep( h * .92, h * .92 + .30, k ) * ( .84 - .62 * h ); diffuseColor.a = mix( hair, mean, far ); if ( diffuseColor.a < .04 ) discard;
      diffuseColor.rgb *= ( .30 + .95 * h ) * ( .7 + .6 * mix( r.y, .22, far ) );`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= .35; reflectedLight.indirectSpecular *= .3;');
  };
  m.customProgramCacheKey = () => 'beard4'; return m;
}
