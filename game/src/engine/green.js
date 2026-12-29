import * as T from 'three';
// Living ground: thousands of leaves of grass, anemones and daisies, bending together in the wind and glowing when the sun is behind them. One draw call.
const tl = new T.TextureLoader(); let map = null, users = 0;
const rng = (s) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
// tiles of the picture: 0-1 dry grass, 2 green grass, 3 red anemones, 4 yellow lilies, 5 daisies, 6-7 willow-leaved bushes. Width of each in metres.
const WIDE = [0.62, 0.62, 0.62, 0.62, 0.66, 0.62, 1.9, 2.3];
let base = null; function card() { // three upright cards through one point, each bowed a little
  if (base) return base; const P = [], U = [], N = [], I = []; for (let k = 0; k < 3; k++) { const a = (k / 3) * Math.PI + 0.3, c = Math.cos(a), s = Math.sin(a), o = (k - 1) * 0.10, b = P.length / 3; for (let j = 0; j < 3; j++) for (let i = 0; i < 2; i++) { const x = i - 0.5, y = j / 2, z = o + y * y * 0.10 * (k - 1); P.push(x * c - z * s, y, x * s + z * c); U.push(i, y); N.push(x * c * 0.5, 0.9, x * s * 0.5); } for (let j = 0; j < 2; j++) { const q = b + j * 2; I.push(q, q + 1, q + 3, q, q + 3, q + 2); } }
  base = new T.BufferGeometry(); base.setAttribute('position', new T.Float32BufferAttribute(P, 3)); base.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); base.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); base.setIndex(I); return base;
}
/** patches: [{ n, x:[a,b], z:[a,b], mix:{tile:weight}, size:[a,b], tint, clear:[[x,z,r]…], keep:(x,z)=>bool, y }] */
export async function meadow(stage, patches, { wind = 1, seed = 5, glow = 1, dim = 1 } = {}) {
  if (!map) { map = tl.loadAsync(`${stage.base}tex/meadow.webp`).then((t) => { t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }); } users++; const tex = await map, R = rng(seed * 7919 + 11), M = [], Tl = [], C = [], m = new T.Matrix4(), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), p = new T.Vector3(), s = new T.Vector3(), col = new T.Color(), g = Math.min(1.3, stage.level.green);
  const noise = (x, z) => Math.sin(x * 1.7 + seed) * Math.cos(z * 1.3 - seed) + 0.5 * Math.sin(x * 3.9 + z * 2.7);
  for (const a of patches) { const W = Object.entries(a.mix), sum = W.reduce((k, w) => k + w[1], 0), n = Math.round(a.n * g), [s0, s1] = a.size ?? [0.8, 1.25]; for (let i = 0, t = 0; i < n && t < n * 12; t++) {
    const x = a.x[0] + R() * (a.x[1] - a.x[0]), z = a.z[0] + R() * (a.z[1] - a.z[0]); if (a.clear?.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r * (0.8 + 0.4 * R()))) continue; if (a.keep && !a.keep(x, z)) continue; if (noise(x, z) < (a.bare ?? -0.6) + R() * 0.5 - 0.25) continue;
    let r = R() * sum, k = 0; while (r > W[k][1]) r -= W[k++][1]; const tile = +W[k][0], h = (s0 + R() * (s1 - s0)) * WIDE[tile] * (tile < 3 ? 1 : 0.9); q.setFromAxisAngle(up, R() * 6.283); m.compose(p.set(x, (typeof a.y === 'function' ? a.y(x, z) : a.y ?? 0) - 0.015, z), q, s.set(h, h * (0.85 + R() * 0.35), h)); M.push(m.clone()); Tl.push(tile); const v = (0.72 + R() * 0.4) * dim; col.set(a.tint ?? 0xffffff).multiplyScalar(v); C.push(col.r, col.g, col.b); i++; } }
  const geo = card().clone(), N = M.length; geo.setAttribute('tile', new T.InstancedBufferAttribute(new Float32Array(Tl), 1)); const u = { time: { value: 0 }, wind: { value: wind }, glowK: { value: glow } };
  const mat = new T.MeshStandardMaterial({ map: tex, roughness: 0.95, side: T.DoubleSide, alphaTest: 0.3, envMapIntensity: 0.85 }); mat.alphaToCoverage = true;
  mat.onBeforeCompile = (o) => { Object.assign(o.uniforms, u);
    o.vertexShader = o.vertexShader.replace('void main() {', 'attribute float tile; uniform float time, wind; varying float vH;\nvoid main() {').replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = ( uv * .992 + .004 ) * vec2( .25, .5 ) + vec2( mod( tile, 4. ) * .25, tile < 3.5 ? .5 : 0. ); vH = uv.y;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 o = instanceMatrix[3].xyz; float w1 = sin( time * 1.1 + o.x * .9 + o.z * .6 ), w2 = sin( time * 2.7 + o.x * 2.3 - o.z * 1.7 ); vec3 push = vec3( ( w1 * .10 + w2 * .035 + .05 ) * wind, 0., ( w1 * .05 - w2 * .03 ) * wind ) * uv.y * uv.y; transformed += push * mat3( instanceMatrix ) / dot( instanceMatrix[1].xyz, instanceMatrix[1].xyz );');
    o.fragmentShader = o.fragmentShader.replace('void main() {', 'varying float vH; uniform float glowK;\nvoid main() {')
      .replace('#include <map_fragment>', 'vec4 mx = texture2D( map, vMapUv ); vec2 tw = fwidth( vMapUv ) * vec2( 2048., 1024. ); float mip = clamp( log2( max( max( tw.x, tw.y ), 1. ) ), 0., 5. ); diffuseColor.rgb *= mx.rgb * mix( .34, 1.08, smoothstep( 0., .55, vH ) ); diffuseColor.a = mx.a * ( 1. + mip * .30 );')
      .replace('#include <alphatest_fragment>', 'diffuseColor.a = clamp( ( diffuseColor.a - .32 ) / max( fwidth( diffuseColor.a ) * 1.2, .08 ) + .5, 0., 1. ) * smoothstep( .25, .8, length( vViewPosition ) ); if ( diffuseColor.a < .04 ) discard;')
      .replace('#include <normal_fragment_begin>', T.ShaderChunk.normal_fragment_begin.replace(/faceDirection = [^;]+;/, 'faceDirection = 1.;'))
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
        { float b = pow( saturate( dot( - geometryViewDir, directionalLights[0].direction ) * .5 + .5 ), 4. ); float sh = 1.;
        #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
          sh = getShadow( directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowIntensity, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0] );
        #endif
        reflectedLight.directDiffuse += b * sh * glowK * 1.35 * directionalLights[0].color * diffuseColor.rgb * vec3( 1.1, 1., .7 ) * smoothstep( .1, .8, vH ); }
        #endif
        reflectedLight.directSpecular *= .15;`); };
  mat.customProgramCacheKey = () => 'green3'; const mesh = new T.InstancedMesh(geo, mat, N); for (let i = 0; i < N; i++) mesh.setMatrixAt(i, M[i]); mesh.instanceColor = new T.InstancedBufferAttribute(new Float32Array(C), 3); mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.name = 'meadow'; mesh.renderOrder = 0;
  mesh.u = u; mesh.tick = (dt) => { u.time.value += dt; }; mesh.dispose = () => { geo.dispose(); mat.dispose(); if (!--users) { map?.then((t) => t.dispose()); map = null; } }; return stage.keep(mesh);
}
