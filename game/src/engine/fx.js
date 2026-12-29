import * as T from 'three';
const NOISE = 'float h1( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); } float n2( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f*f*(3.-2.*f); return mix( mix( h1(i), h1(i+vec2(1,0)), f.x ), mix( h1(i+vec2(0,1)), h1(i+vec2(1,1)), f.x ), f.y ); } float fb( vec2 p ){ return .5*n2(p)+.27*n2(p*2.1+3.)+.15*n2(p*4.3+7.)+.08*n2(p*8.7); }';
const R = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();
export function flicker(t, k = 1) { return 1 + k * (0.09 * Math.sin(t * 9.1) + 0.06 * Math.sin(t * 15.7 + 1) + 0.05 * Math.sin(t * 27.3 + 2)); }

// A flame that always faces the eyes. size in metres.
export function flame(size = 0.6, { power = 1, squat = 1, seed = 0 } = {}) {
  const u = { t: { value: seed * 7.3 }, k: { value: power } }, m = new T.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: `varying vec2 q; uniform float t; void main(){ q = uv; vec3 c = ( modelMatrix * vec4( 0., 0., 0., 1. ) ).xyz, e = cameraPosition - c; e.y = 0.; e = normalize( e ); vec3 r = vec3( e.z, 0., -e.x ); vec3 p = c + r * position.x * ${(size * 0.62 * squat).toFixed(3)} + vec3( 0., ( position.y + .5 ) * ${size.toFixed(3)}, 0. ); gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`,
    fragmentShader: `varying vec2 q; uniform float t, k; ${NOISE}
      void main(){ vec2 p = q; float y = p.y; p.x += ( fb( vec2( p.x * 3., y * 2.4 - t * 1.7 ) ) - .5 ) * .55 * y; float x = abs( p.x - .5 ) * 2.; float w = .62 * pow( max( 0., 1. - y ), .75 ) * smoothstep( -.02, .16, y ) ; float b = smoothstep( w, w * .15, x + ( fb( vec2( q.x * 5., y * 3.6 - t * 2.6 ) ) - .42 ) * .75 * y );
        float core = smoothstep( w * .7, 0., x ) * smoothstep( .75, .0, y ); vec3 c = mix( vec3( 1., .22, .03 ), vec3( 1., .62, .20 ), b ) * b * 1.5 + vec3( 1., .78, .42 ) * core * b * 2.6; gl_FragColor = vec4( c * k * smoothstep( 1., .55, y ), 1. ); }`,
  }); const o = new T.Mesh(new T.PlaneGeometry(1, 1), m); o.frustumCulled = false; o.renderOrder = 8; o.tick = (dt) => { u.t.value += dt; }; o.u = u; return o;
}
// Soft light sprite: lamps, glory, sun in haze.
export function glow(color, size, k = 1, { hard = 2.2, rays = 0 } = {}) {
  const u = { c: { value: new T.Color(color) }, k: { value: k }, t: { value: 0 } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: `varying vec2 q; uniform float t; void main(){ q = uv - .5; vec4 c = modelViewMatrix * vec4( 0., 0., 0., 1. ); c.xy += position.xy * ${size.toFixed(3)}; gl_Position = projectionMatrix * c; }`,
    fragmentShader: `varying vec2 q; uniform vec3 c; uniform float k, t; ${NOISE} void main(){ float r = length( q ) * 2.; float a = atan( q.y, q.x ); float g = pow( max( 0., 1. - r ), ${hard.toFixed(2)} ); g *= 1. + ${rays.toFixed(2)} * ( n2( vec2( a * 5. + t * .15, t * .2 ) ) + n2( vec2( a * 11. - t * .1, 3. ) ) - 1. ); gl_FragColor = vec4( c * g * k, 1. ); }` });
  const o = new T.Mesh(new T.PlaneGeometry(1, 1), m); o.frustumCulled = false; o.renderOrder = 9; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
// Slow specks in the air. box = [w,h,d]
export function motes(n, box, { color = 0xffe2b0, size = 0.012, k = 0.7, rise = 0.02 } = {}) {
  const p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p[i * 3] = (R() - 0.5) * box[0]; p[i * 3 + 1] = R() * box[1]; p[i * 3 + 2] = (R() - 0.5) * box[2]; s[i] = R(); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('s', new T.BufferAttribute(s, 1));
  const u = { t: { value: 0 }, c: { value: new T.Color(color) }, k: { value: k }, H: { value: 600 } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: `attribute float s; varying float a; uniform float t, H; void main(){ vec3 p = position; p.y = mod( p.y + t * ${rise.toFixed(3)} * ( .4 + s ), ${box[1].toFixed(2)} ); p.x += sin( t * .3 + s * 40. ) * .12; p.z += cos( t * .23 + s * 60. ) * .12; vec4 v = modelViewMatrix * vec4( p, 1. ); a = ( .35 + .65 * sin( t * ( .4 + s ) + s * 90. ) ) * smoothstep( .3, 1., -v.z ); gl_PointSize = max( 1.5, ${size.toFixed(4)} * ( .5 + s ) * H / -v.z ); gl_Position = projectionMatrix * v; }`,
    fragmentShader: 'varying float a; uniform vec3 c; uniform float k; void main(){ float d = length( gl_PointCoord - .5 ) * 2.; gl_FragColor = vec4( c * k * max( 0., a ) * pow( max( 0., 1. - d ), 1.6 ), 1. ); }' });
  const o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = 7; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
// Rain streaks in a box that travels with the eyes.
export function rain(n = 700, { wind = [2.4, 0.6] } = {}) {
  const p = new Float32Array(n * 6), e = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = R() * 14 - 7, y = R() * 7, z = R() * 14 - 7; p.set([x, y, z, x, y, z], i * 6); e.set([0, 1], i * 2); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('e', new T.BufferAttribute(e, 1));
  const u = { t: { value: 0 }, k: { value: 1 }, l: { value: 0 } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false,
    vertexShader: `attribute float e; varying float a; uniform float t; void main(){ vec3 q = position, w = vec3( ${wind[0].toFixed(2)}, -11., ${wind[1].toFixed(2)} ); q += w * t; q.x = mod( q.x - cameraPosition.x + 7., 14. ) - 7. + cameraPosition.x; q.z = mod( q.z - cameraPosition.z + 7., 14. ) - 7. + cameraPosition.z; q.y = mod( q.y, 7. ) + cameraPosition.y - 2.6; q += w * e * .032; vec4 v = viewMatrix * vec4( q, 1. ); a = smoothstep( .4, 1.6, -v.z ) * smoothstep( 9., 3., -v.z ); gl_Position = projectionMatrix * v; }`,
    fragmentShader: 'varying float a; uniform float k, l; void main(){ gl_FragColor = vec4( vec3( .42, .5, .6 ) * ( .5 + l ), a * .30 * k ); }' });
  const o = new T.LineSegments(g, m); o.frustumCulled = false; o.renderOrder = 10; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
// The lake in a storm. height(x,z) gives the same surface to the boat.
const WAVES = [[0.9, 0.35, 0.36, 0.42], [-0.45, 0.8, 0.24, 0.66], [0.25, -0.9, 0.15, 1.05], [0.95, -0.2, 0.09, 1.7]];
export function sea({ sky, amp = 1 } = {}) {
  const g = new T.CircleGeometry(69, 1); const pos = [], idx = [], NR = 84, NA = 150; for (let i = 0; i <= NR; i++) { const r = 69 * Math.pow(i / NR, 2.1); for (let j = 0; j < NA; j++) { const a = (j / NA) * Math.PI * 2; pos.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = i * NA + j, b = i * NA + ((j + 1) % NA); idx.push(a, b, a + NA, b, b + NA, a + NA); } g.dispose(); const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); G.setIndex(idx);
  const u = { t: { value: 0 }, amp: { value: amp }, lo: sky.u.lo, yaw: sky.u.yaw, gain: sky.u.gain, tint: sky.u.tint, sat: sky.u.sat, deep: { value: new T.Color(0x07141a) }, flash: { value: 0 }, foam: { value: 1 }, sunD: { value: new T.Vector3(0.3, 0.6, -0.7).normalize() }, sunC: { value: new T.Color(0x9fb6d8) }, hz: { value: new T.Color(0x20262c) }, hk: { value: 1 } };
  const F = `vec3 wv( vec2 p, float t ){ float y = 0., dx = 0., dz = 0.; ${WAVES.map(([a, b, h, f]) => `{ float q = dot( p, vec2( ${a.toFixed(2)}, ${b.toFixed(2)} ) ) * ${f.toFixed(2)} + t * ${(Math.sqrt(9.8 * f) * 0.75).toFixed(2)}; float s = sin( q ), c = cos( q ); float e = exp( s - 1. ); y += ${h.toFixed(2)} * ( e * 2. - .9 ); float k = ${(h * f * 2).toFixed(3)} * e * c; dx += k * ${a.toFixed(2)}; dz += k * ${b.toFixed(2)}; }`).join('')} return vec3( y, dx, dz ); }`;
  const m = new T.ShaderMaterial({ uniforms: u, toneMapped: false,
    vertexShader: `varying vec3 P; varying vec3 W; uniform float t, amp; ${F} void main(){ vec3 p = position; vec3 w = wv( p.xz, t ) * amp * smoothstep( 69., 30., length( p.xz ) ); p.y += w.x; W = w; P = p; gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`,
    fragmentShader: `varying vec3 P; varying vec3 W; uniform float t, yaw, gain, sat, flash, foam, amp, hk; uniform sampler2D lo; uniform vec3 deep, tint, sunD, sunC, hz; ${NOISE}
      vec3 inv( vec3 y ){ y = min( y, vec3( .985 ) ); vec3 a = 2.51 - 2.43*y, b = .03 - .59*y, c = -.14*y; return ( -b + sqrt( max( b*b - 4.*a*c, 0. ) ) ) / ( 2.*a ); }
      void main(){ float d = length( P - cameraPosition ); vec2 p = P.xz; float f = 1. / ( 1. + d * .07 );
        vec2 g = vec2( fb( p * 1.3 + t * .35 ) - fb( p * 1.3 + vec2( .22, 0. ) + t * .35 ), fb( p * 1.3 + t * .35 ) - fb( p * 1.3 + vec2( 0., .22 ) + t * .35 ) ) * 3.4 + vec2( n2( p * 6. - t * .9 ) - n2( p * 6. + vec2( .3, 0. ) - t * .9 ), n2( p * 6. - t * .9 ) - n2( p * 6. + vec2( 0., .3 ) - t * .9 ) ) * .8;
        vec3 n = normalize( vec3( -W.y - g.x * f * ( .25 + .75 * amp ), 1., -W.z - g.y * f * ( .25 + .75 * amp ) ) ), v = normalize( cameraPosition - P ); float fr = .02 + .98 * pow( 1. - max( dot( n, v ), 0. ), 5. ); vec3 r = reflect( -v, n ); r.y = abs( r.y ) + .02;
        vec2 uv = vec2( ( atan( r.z, r.x ) - yaw ) * .15915494 + .5, asin( clamp( normalize( r ).y, -1., 1. ) ) * .31830989 + .5 ); vec3 s = inv( textureLod( lo, uv, 2.5 ).rgb ); s = mix( vec3( dot( s, vec3( .33 ) ) ), s, sat ) * tint * gain;
        vec3 body = deep * ( 1. + 1.6 * max( 0., W.x ) ) + vec3( .02, .06, .06 ) * smoothstep( .1, .9, W.x ) * gain; vec3 c = mix( body, s, fr ); float sp = pow( max( dot( r, sunD ), 0. ), 180. ); c += sunC * sp * 1.4 * ( 1. - .5 * foam );
        float fo = smoothstep( .42, .95, W.x * .9 + ( fb( p * 2.1 + W.yz * 2. ) - .5 ) * 1.1 ) * foam * smoothstep( .35, .7, fb( p * 7. + t * .2 ) ); c = mix( c, vec3( .34, .38, .42 ) * ( .5 + gain ), fo * .8 );
        c += flash * vec3( .30, .36, .48 ) * ( .25 + fr ); c = mix( c, hz * tint + flash * vec3( .2, .24, .32 ), hk * smoothstep( 26., 66., d ) ); gl_FragColor = vec4( c, 1. ); }` });
  const o = new T.Mesh(G, m); o.frustumCulled = false; o.renderOrder = 1; o.u = u; o.tick = (dt) => { u.t.value += dt; };
  o.height = (x, z) => { let y = 0; for (const [a, b, h, f] of WAVES) y += h * (Math.exp(Math.sin((x * a + z * b) * f + u.t.value * Math.sqrt(9.8 * f) * 0.75) - 1) * 2 - 0.9); return y * u.amp.value; }; return o;
}
// Moving skin of water over a photographed lake: ripples, glints and rings round whoever stands in it.
export function shallows({ sky, at = [0, 0], r = 7, color = 0x2f4c55, sun }) {
  const u = { t: { value: 0 }, lo: sky.u.lo, yaw: sky.u.yaw, gain: sky.u.gain, c0: { value: new T.Vector2(...at) }, rad: { value: r }, body: { value: new T.Color(color) }, rings: { value: Array.from({ length: 4 }, () => new T.Vector3(0, 0, 0)) }, sunD: { value: sun ?? new T.Vector3(0.4, 0.5, -0.6) }, glint: { value: 1 } };
  const m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false,
    vertexShader: 'varying vec3 P; void main(){ vec4 w = modelMatrix * vec4( position, 1. ); P = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `varying vec3 P; uniform float t, yaw, gain, rad, glint; uniform vec2 c0; uniform sampler2D lo; uniform vec3 body, sunD; uniform vec3 rings[4]; ${NOISE}
      vec3 inv( vec3 y ){ y = min( y, vec3( .985 ) ); vec3 a = 2.51 - 2.43*y, b = .03 - .59*y, c = -.14*y; return ( -b + sqrt( max( b*b - 4.*a*c, 0. ) ) ) / ( 2.*a ); }
      float hgt( vec2 p ){ float h = fb( p * vec2( 1.1, 2.6 ) + vec2( t * .12, t * .34 ) ) * .9 + n2( p * vec2( 4., 8. ) - vec2( t * .3, t * .5 ) ) * .22; for ( int i = 0; i < 4; i++ ) { float d = length( p - rings[i].xy ); h += rings[i].z * sin( d * 15. - t * 5.2 ) * exp( -d * 1.5 ) * .5 * smoothstep( .15, .4, d ); } return h; }
      void main(){ vec2 p = P.xz; float e = .05, h = hgt( p ); vec2 g = vec2( h - hgt( p + vec2( e, 0. ) ), h - hgt( p + vec2( 0., e ) ) ) / e; float d = length( P - cameraPosition ), calm = exp( -max( d - 3., 0. ) * .34 ); vec3 n = normalize( vec3( g.x * .16 * calm, 1., g.y * .16 * calm ) ), v = normalize( cameraPosition - P ); float fr = .02 + .98 * pow( 1. - max( dot( n, v ), 0. ), 5. ); vec3 r = reflect( -v, n ); r.y = abs( r.y ) + .03; r = normalize( r );
        vec3 s = inv( textureLod( lo, vec2( ( atan( r.z, r.x ) - yaw ) * .15915494 + .5, asin( r.y ) * .31830989 + .5 ), 2.5 ).rgb ) * gain; vec3 c = mix( body * gain, s, clamp( fr * 1.25, 0., 1. ) ); c += vec3( 1., .93, .8 ) * pow( max( dot( r, sunD ), 0. ), 240. ) * 3. * glint * calm;
        float ring = 0.; for ( int i = 0; i < 4; i++ ) ring += rings[i].z * smoothstep( .62, .28, length( p - rings[i].xy ) ); c *= 1. - .45 * min( 1., ring ); float a = smoothstep( rad, rad * .25, length( ( p - c0 ) * vec2( .8, 1. ) ) + ( fb( p * .8 ) - .5 ) * 1.6 ); gl_FragColor = vec4( c, a * .80 ); }` });
  const o = new T.Mesh(new T.CircleGeometry(r * 1.4, 48).rotateX(-Math.PI / 2), m); o.position.set(at[0], 0.012, at[1]); o.renderOrder = 4; o.u = u; o.tick = (dt) => { u.t.value += dt; }; o.ring = (i, x, z, k = 1) => u.rings.value[i].set(x, z, k); return o;
}
// A shaft of light from above.
export function shaft(color, w, h, k = 0.5) {
  const u = { c: { value: new T.Color(color) }, k: { value: k }, t: { value: 0 } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: 'varying vec2 q; varying vec3 N, V; void main(){ q = uv; N = normalize( normalMatrix * normal ); vec4 p = modelViewMatrix * vec4( position, 1. ); V = normalize( -p.xyz ); gl_Position = projectionMatrix * p; }',
    fragmentShader: `varying vec2 q; varying vec3 N, V; uniform vec3 c; uniform float k, t; ${NOISE} void main(){ float f = pow( abs( dot( normalize( N ), V ) ), 2.2 ); float s = .55 + .45 * n2( vec2( q.x * 34., t * .12 ) ); gl_FragColor = vec4( c * k * f * s * smoothstep( 0., .5, q.y ) * smoothstep( 1., .92, q.y ), 1. ); }` });
  const o = new T.Mesh(new T.CylinderGeometry(w * 0.55, w, h, 40, 1, true), m); o.position.y = h / 2; o.renderOrder = 6; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
// White dove: body and two beating wings, a few dozen triangles, always seen against light.
export function dove() {
  const g = new T.Group(), m = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: T.DoubleSide, emissive: 0xfff2dc, emissiveIntensity: 0.55 }), b = new T.Mesh(new T.SphereGeometry(1, 16, 10).scale(0.055, 0.05, 0.13), m), hd = new T.Mesh(new T.SphereGeometry(0.036, 12, 8), m); hd.position.set(0, 0.03, 0.13); const tail = new T.Mesh(new T.CircleGeometry(0.13, 10, Math.PI * 1.32, Math.PI * 0.36).rotateX(-Math.PI / 2), m); tail.position.set(0, 0, -0.09); tail.rotation.y = Math.PI; g.add(b, hd, tail); const W = [];
  for (const s of [-1, 1]) { const sh = new T.Shape(); sh.moveTo(0, 0.07); sh.quadraticCurveTo(0.17, 0.13, 0.36, 0.02); sh.lineTo(0.31, -0.03); sh.lineTo(0.26, -0.03); sh.lineTo(0.2, -0.08); sh.lineTo(0.12, -0.07); sh.lineTo(0, -0.07); const w = new T.Mesh(new T.ShapeGeometry(sh, 6).rotateX(-Math.PI / 2).scale(s, 1, -1), m); w.position.set(s * 0.03, 0.02, 0); g.add(w); W.push([w, s]); }
  let t = 0; g.tick = (dt) => { t += dt; const a = Math.sin(t * 13) * 0.75 + 0.2; for (const [w, s] of W) w.rotation.z = s * a; }; g.scale.setScalar(1.25); return g;
}
// Low mist: wide soft sheets that drift, thin out near the eyes and take the colour of the light.
export function mist(n, box, { color = 0xffe3c0, k = 0.16, size = 7, speed = 0.12, y = 0.7 } = {}) {
  const g = new T.InstancedBufferGeometry(); g.index = new T.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1); g.setAttribute('position', new T.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3)); const o = new Float32Array(n * 4); for (let i = 0; i < n; i++) o.set([(R() - 0.5) * box[0], R() * box[1] + y * 0.4, (R() - 0.5) * box[2], R()], i * 4); g.setAttribute('o', new T.InstancedBufferAttribute(o, 4)); g.instanceCount = n;
  const u = { t: { value: 0 }, c: { value: new T.Color(color) }, k: { value: k } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false,
    vertexShader: `attribute vec4 o; varying vec2 q; varying float a, s; uniform float t; void main(){ q = uv0( position ); s = o.w; vec3 c = o.xyz; c.x += mod( t * ${speed.toFixed(3)} * ( .5 + o.w ) + o.w * 40., ${box[0].toFixed(1)} ) - ${(box[0] / 2).toFixed(1)}; c.x = mod( c.x + ${(box[0] / 2).toFixed(1)}, ${box[0].toFixed(1)} ) - ${(box[0] / 2).toFixed(1)}; vec4 v = modelViewMatrix * vec4( c, 1. ); a = smoothstep( 1.2, 4.5, -v.z ) * smoothstep( ${(box[0] / 2).toFixed(1)}, ${(box[0] * 0.36).toFixed(1)}, abs( c.x ) ); v.xy += position.xy * vec2( ${size.toFixed(2)}, ${(size * 0.34).toFixed(2)} ) * ( .7 + .6 * o.w ); gl_Position = projectionMatrix * v; }`.replace('uv0( position )', 'position.xy * 2.'),
    fragmentShader: `varying vec2 q; varying float a, s; uniform vec3 c; uniform float k, t; ${NOISE} void main(){ float r = length( q ); float f = fb( q * vec2( 1.7, 1.1 ) + vec2( s * 30. + t * .02, s * 9. ) ); float d = smoothstep( 1., .1, r ) * smoothstep( .25, .75, f ); gl_FragColor = vec4( c, d * a * k ); }` });
  const e = new T.Mesh(g, m); e.frustumCulled = false; e.renderOrder = 5; e.u = u; e.tick = (dt) => { u.t.value += dt; }; return e;
}
// Discs of light far out of focus, close to the eyes: the way light looks through wet lashes.
export function bokeh(n, { color = 0xffd9a0, k = 0.12, size = 0.09, box = [2.6, 1.8, 1.2], z = -1.7 } = {}) {
  const p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p.set([(R() - 0.5) * box[0], (R() - 0.5) * box[1], z - R() * box[2]], i * 3); s[i] = R(); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('s', new T.BufferAttribute(s, 1));
  const u = { t: { value: 0 }, c: { value: new T.Color(color) }, k: { value: k }, H: { value: 900 } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: `attribute float s; varying float a; uniform float t, H; void main(){ vec3 p = position; p.y = mod( p.y + t * .035 * ( .3 + s ) + ${(box[1] / 2).toFixed(2)}, ${box[1].toFixed(2)} ) - ${(box[1] / 2).toFixed(2)}; p.x += sin( t * .21 + s * 50. ) * .16; a = pow( .5 + .5 * sin( t * ( .25 + .3 * s ) + s * 70. ), 2. ) * smoothstep( ${(box[1] / 2).toFixed(2)}, ${(box[1] * 0.3).toFixed(2)}, abs( p.y ) ); vec4 v = modelViewMatrix * vec4( p, 1. ); gl_PointSize = ${size.toFixed(3)} * ( .35 + s ) * H / -v.z; gl_Position = projectionMatrix * v; }`,
    fragmentShader: 'varying float a; uniform vec3 c; uniform float k; void main(){ float d = length( gl_PointCoord - .5 ) * 2.; float f = smoothstep( 1., .82, d ) * ( .55 + .45 * smoothstep( .3, .95, d ) ); gl_FragColor = vec4( c * k * a * f, 1. ); }' });
  const o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = 11; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
// A few birds, very far away.
export function flock(n = 9, { at = [0, 16, -42], color = 0x1d1a18, spread = 9, speed = 1.1 } = {}) {
  const p = [], w = [], o = []; for (let i = 0; i < n; i++) { const a = [(R() - 0.5) * spread, (R() - 0.5) * spread * 0.35, (R() - 0.5) * spread, R()], z = 0.32 + R() * 0.2; for (const s of [-1, 1]) for (const [x, y, k] of [[0, 0, 0], [s * z * 0.55, 0.03, 0.5], [0, -0.08, 0], [s * z * 0.55, 0.03, 0.5], [s * z * 1.15, 0, 1], [s * z * 0.5, -0.05, 0.5]]) { p.push(x, y, 0); w.push(k); o.push(...a); } } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('w', new T.Float32BufferAttribute(w, 1)); g.setAttribute('o', new T.Float32BufferAttribute(o, 4));
  const u = { t: { value: 0 }, c: { value: new T.Color(color) } }, m = new T.ShaderMaterial({ uniforms: u, side: T.DoubleSide, transparent: true, depthWrite: false, toneMapped: false, vertexShader: `attribute float w; attribute vec4 o; uniform float t; void main(){ vec3 c = o.xyz; c.x += mod( t * ${speed.toFixed(2)} + 30., 60. ) - 30.; c.y += sin( t * .4 + o.w * 9. ) * .5; float f = sin( t * ( 5.5 + o.w * 2. ) + o.w * 30. ) * smoothstep( -.3, .4, sin( t * .7 + o.w * 20. ) ); vec4 v = modelViewMatrix * vec4( c, 1. ); v.xy += vec2( position.x, position.y + w * f * .22 ); gl_Position = projectionMatrix * v; }`, fragmentShader: 'uniform vec3 c; void main(){ gl_FragColor = vec4( c, .8 ); }' });
  const e = new T.Mesh(g, m); e.position.set(...at); e.frustumCulled = false; e.renderOrder = 4; e.u = u; e.tick = (dt) => { u.t.value += dt; }; return e;
}
// Light falling in through an opening: a long soft sheet that always turns its face to the eyes, with dust drifting in it.
export function beam(from, dir, len, w, { color = 0xffe0b0, k = 0.5, spread = 1.5 } = {}) {
  const d = new T.Vector3(...dir).normalize(), u = { c: { value: new T.Color(color) }, k: { value: k }, t: { value: R() * 50 }, a: { value: new T.Vector3(...from) }, d: { value: d } }, m = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, toneMapped: false,
    vertexShader: `varying vec2 q; varying float e; uniform vec3 a, d; void main(){ q = uv; vec3 c = a + d * uv.y * ${len.toFixed(2)}, v = normalize( cameraPosition - c ), r = normalize( cross( d, v ) ); e = 1. - pow( abs( dot( d, v ) ), 4. ); vec3 p = c + r * ( uv.x - .5 ) * ${w.toFixed(2)} * mix( 1., ${spread.toFixed(2)}, uv.y ); gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`,
    fragmentShader: `varying vec2 q; varying float e; uniform vec3 c; uniform float k, t; ${NOISE} void main(){ float x = abs( q.x - .5 ) * 2., s = smoothstep( 1., .25, x ); s *= .62 + .38 * n2( vec2( q.x * 9. + 3., t * .05 ) ); s *= .75 + .25 * fb( vec2( q.x * 3. + t * .03, q.y * 5. - t * .04 ) ) * 2.; gl_FragColor = vec4( c * k * s * e * smoothstep( 0., .06, q.y ) * pow( 1. - q.y, 1.25 ), 1. ); }` });
  const o = new T.Mesh(new T.PlaneGeometry(1, 1, 1, 8), m); o.frustumCulled = false; o.renderOrder = 6; o.u = u; o.tick = (dt) => { u.t.value += dt; }; return o;
}
