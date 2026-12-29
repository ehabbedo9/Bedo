import * as T from 'three';
// The witness's eyes. Every shot is a picture with its depth, so that it opens like a window when you look around, and, where there is one, a few seconds of film
// that never end. One pass draws all of it: the picture, its softness, tears, eyelids and whatever stays on the inside of them. That is light work even for a small phone.
const clamp = T.MathUtils.clamp, damp = T.MathUtils.damp, LINE = T.LinearFilter;
export const LEVELS = { low: { dpr: 1, dust: 0.4, film: 0, size: 1280 }, medium: { dpr: 1.4, dust: 0.7, film: 1, size: 1280 }, high: { dpr: 1.75, dust: 1, film: 1 }, ultra: { dpr: 2, dust: 1, film: 1 }, cinematic: { dpr: 2.5, dust: 1.2, film: 1, hold: 1 } };
// What every scene starts from; a scene or a single shot may change any of it.
export const LOOK = { exposure: 1, sat: 1, contrast: 1, dream: 0.42, glow: 0.17, vig: 0.42, grain: 0.04, flick: 0, ripple: 0, tint: [1, 1, 1], lidGlow: 1 };
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const LAYER = (n) => `uniform sampler2D p${n}, z${n}, v${n}, w${n}; uniform vec4 r${n}; uniform vec2 k${n}, o${n}; uniform float m${n};`;
const FS = `${[0, 1].map(LAYER).join('\n')}
uniform sampler2D mem; uniform float mixK, time, aspect, memA, exposure, sat, contrast, dream, glow, vig, grain, flick, ripple, blind, blindK, lid, blur, white, tears, black, memK, memS, adapt, lidGlow, tall; uniform vec3 tint;
varying vec2 vUv;
float h( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float gr( vec2 p ){ vec3 a = fract( vec3( p.xyx ) * .1031 ); a += dot( a, a.yzx + 33.33 ); return fract( ( a.x + a.y ) * a.z ); } // film grain, without any weave in it
float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f*f*(3.-2.*f); return mix( mix( h(i), h(i+vec2(1,0)), f.x ), mix( h(i+vec2(0,1)), h(i+vec2(1,1)), f.x ), f.y ); }
// Looking past what is near: a short search along the line of sight through the depth of the picture.
vec2 see( sampler2D z, vec2 uv, vec2 o ){ vec2 q = uv; for ( int i = 0; i < 5; i++ ) q = uv - o * ( texture2D( z, clamp( q, .002, .998 ) ).r - .5 ); return q; }
// A clip is softer than its picture. Wherever the two still agree, the fine grain of the picture (pores, threads, stone) is laid back over the moving one.
vec3 alive( vec3 c, vec3 lo, vec3 f ){ vec3 d = abs( f - lo ); return f + ( c - lo ) * ( 1. - smoothstep( .025, .10, max( d.r, max( d.g, d.b ) ) ) ); }
struct Shot { vec3 c, s, g; };
Shot shot( sampler2D p, sampler2D z, sampler2D v, sampler2D w, vec4 r, vec2 k, vec2 o, float m, vec2 uv ){
  Shot S; vec2 q = r.xy + uv * r.zw; q = see( z, q, o );
  if ( ripple > .001 ) { float y = 1. - q.y; q.x += ripple * .0035 * smoothstep( .55, 1., y ) * sin( y * 140. + time * 1.7 + 3. * n( vec2( y * 30., time * .4 ) ) ); }
  vec2 e = clamp( q, .001, .999 ); S.c = texture2D( p, e ).rgb;
  if ( k.x + k.y > .002 ) { vec3 c = S.c, lo = textureLod( p, e, 1.3 ).rgb; if ( k.x > .002 ) S.c = mix( S.c, alive( c, lo, texture2D( v, e ).rgb ), k.x ); if ( k.y > .002 ) S.c = mix( S.c, alive( c, lo, texture2D( w, e ).rgb ), k.y ); }
  S.s = textureLod( p, e, 3.6 ).rgb; S.g = textureLod( p, e, 5.6 ).rgb;
  if ( tall > .001 ) { float d = max( - q.y, q.y - 1. ), f = smoothstep( -.12, .02, d ); vec2 b = vec2( e.x, clamp( q.y < .5 ? .10 - q.y * .3 : 1.9 - q.y, .06, .94 ) ); vec3 ex = textureLod( p, b, 6.2 ).rgb * .42 * exp( - max( d, 0. ) * 2.6 ); S.c = mix( S.c, ex, f ); S.s = mix( S.s, ex, f ); S.g = mix( S.g, ex, f ); }
  return S; }
void main(){
  vec2 uv = vUv, c = vUv - .5;
  if ( tears > .001 ) { float a = n( vec2( uv.x * 5., uv.y * 2.4 + time * .16 ) ), b = n( vec2( uv.x * 13. + 4., uv.y * 5. + time * .3 ) ); uv += ( vec2( a, b ) - .5 ) * .075 * tears * ( .35 + smoothstep( .75, .0, vUv.y ) ); }
  Shot A = shot( p0, z0, v0, w0, r0, k0, o0, m0, uv ); if ( mixK > .001 ) { Shot B = shot( p1, z1, v1, w1, r1, k1, o1, m1, uv ); A.c = mix( A.c, B.c, mixK ); A.s = mix( A.s, B.s, mixK ); A.g = mix( A.g, B.g, mixK ); }
  vec3 col = A.c; vec2 e2 = c * vec2( min( aspect, 1.6 ) / 1.25, aspect < 1. ? .82 : 1. ); float edge = smoothstep( .10, .46, dot( e2, e2 ) + ( n( vUv * 2.3 + time * .03 ) - .5 ) * .06 );
  col = mix( col, A.s, min( 1., max( max( blur, tears * .85 ), edge * dream * .9 ) ) );
  // Firelight never stands still: what is warm and lit breathes with the flame.
  if ( flick > .001 ) { float wm = clamp( ( A.s.r - A.s.b ) * 2.2, 0., 1. ), f = .55 * sin( time * 9.1 ) * sin( time * 5.3 ) + .6 * ( n( vec2( time * 5., 1. ) ) - .5 ) + .5 * ( n( vec2( time * 1.7, 7. ) ) - .5 ); col *= 1. + flick * .30 * wm * f; }
  float br_ = 1. + .03 * dream * sin( time * .37 ) + .02 * dream * sin( time * .83 + 1. ); vec3 g = max( A.g - .30, 0. ); col += g * glow * vec3( 1.12, .88, .66 ); // a little warmth around what is bright, never a veil
  { vec3 d = 1. - ( 1. - col ) * ( 1. - A.s * .8 ); col = mix( col, mix( d * .84, col, .4 ), dream * .42 ) + ( A.c - A.s ) * dream * .30 * ( 1. - edge ) * ( 1. - blur ); } // a soft double of the picture laid over itself; pores, threads and lashes stay sharp where the eye rests
  col *= exposure * br_ * ( 1. + adapt ) * tint; float l = dot( col, vec3( .2126, .7152, .0722 ) ); col = mix( vec3( l ), col, sat ); col = max( ( col - .36 ) * contrast + .36, 0. ); col = col / ( 1. + max( max( col.r, max( col.g, col.b ) ) - .92, 0. ) );
  vec2 d = c * vec2( min( aspect, 1.9 ) / 1.5, 1. ); col *= 1. - vig * smoothstep( .1, .95, dot( d, d ) * 1.9 );
  // Somebody who has never seen: no picture, only warmth, and a stain of colour that swells when a voice is near.
  if ( blind > .001 ) { vec3 w = textureLod( p0, clamp( r0.xy + ( uv + .06 * ( vec2( n( uv * 1.6 + time * .13 ), n( uv * 1.6 + 5. - time * .11 ) ) - .5 ) ) * r0.zw, .02, .98 ), 7.4 ).rgb; float a = n( vUv * 1.8 + time * .10 ), wl = dot( w, vec3( .3, .59, .11 ) ), ro = smoothstep( .55 + .35 * blindK, .0, length( c * vec2( min( aspect, 1.7 ), 1. ) ) ); vec3 B = vec3( .040, .018, .012 ) * ( .6 + a ) + mix( vec3( wl ) * vec3( 1., .52, .30 ), w * vec3( 1.1, .74, .5 ), .35 ) * blindK * ro * ( .7 + .5 * a ); col = mix( col, B, blind ); }
  col = mix( col, vec3( 1., .965, .90 ), white );
  // Eyelids: two soft curved lids with blood-warm skin at the edge, and on their inside whatever the eye still remembers.
  float arc = .5 * ( 1. - lid ), curve = 1. - 1.1 * c.x * c.x, open = ( arc * 1.25 ) * curve - .02 * lid, dist = open - abs( c.y + .06 * lid * ( .5 - abs( c.x ) ) );
  float lidM = lid < .002 ? 0. : 1. - smoothstep( -.01, .05 + .16 * lid, dist ), fl = n( vUv * 3. + time * .05 ); vec3 lidC = vec3( .160, .070, .046 ) * lidGlow * ( 1. + .5 * fl ) * ( 1. - smoothstep( .9, 1., lid ) * .45 );
  if ( memK > .001 ) { float ma = sqrt( aspect / memA ); vec2 q = c * vec2( ma, 1. / ma ); vec2 mu = .5 + q * ( .94 - .10 * memS ) + ( vec2( n( vUv * 2.5 + time * .11 ), n( vUv * 2.5 + 7. - time * .09 ) ) - .5 ) * .05; vec3 m = texture2D( mem, clamp( mu, .001, .999 ) ).rgb; float ml = dot( m, vec3( .3, .59, .11 ) ); m = mix( vec3( ml ) * vec3( 1.12, .92, .72 ), m, .55 ); float mv = smoothstep( .36, .06, dot( q * vec2( 1., 1.15 ), q * vec2( 1., 1.15 ) ) + ( n( vUv * 4. - time * .1 ) - .5 ) * .14 ); vec2 me = smoothstep( .5, .27, abs( mu - .5 ) ); mv *= me.x * me.y; lidC = mix( lidC, m * 1.02, clamp( mv * memK, 0., 1. ) ); }
  col = mix( col, lidC, lidM ); col *= 1. - black;
  l = dot( col, vec3( .3, .59, .11 ) ); vec2 gp = floor( gl_FragCoord.xy ) + floor( mod( time * 24., 512. ) ) * vec2( 37., 17. ); col += ( gr( gp ) + gr( gp + 71.7 ) - 1. ) * grain * ( .35 + 1.1 * sqrt( l ) * ( 1. - .6 * l ) );
  gl_FragColor = vec4( col, 1. );
}`;
// Things in the air between the eye and the picture.
const AIR = { dust: 0, ember: 1, rain: 2, ash: 3, drop: 4 };
const AVS = `attribute vec4 s; uniform float time, kind, k, px, aspect; uniform vec2 pan; varying float a; varying float dp; float f( float x ){ return fract( x ); }
void main(){ float z = .35 + s.z * .9; vec2 p; a = 1.; dp = s.z;
  if ( kind < .5 ) { p = vec2( f( s.x + time * .006 * ( .4 + s.w ) + .02 * sin( time * .21 + s.w * 40. ) ), f( s.y + time * .008 * ( s.w - .12 ) + .03 * sin( time * .17 + s.x * 30. ) ) ); a = ( .5 + .5 * sin( time * ( .3 + s.w * .5 ) + s.x * 60. ) ) * smoothstep( 0., .1, p.x ) * smoothstep( 1., .9, p.x ) * step( s.w, .36 ) * .62 * mix( .15, 1., smoothstep( .10, .42, length( p - .5 ) ) ); gl_PointSize = px * ( .0045 + .020 * s.z * s.z * s.z ); } // few, soft, and hardly any in front of a face
 
  else if ( kind < 1.5 ) { float t = f( s.y + time * ( .07 + .12 * s.w ) ); p = vec2( .5 + ( s.x - .5 ) * ( .30 + t * .8 ) + .03 * sin( time * 1.3 + s.w * 50. + t * 9. ), t * 1.05 - .08 ); a = ( 1. - t ) * smoothstep( 0., .1, t ) * ( .6 + .4 * sin( time * 11. + s.w * 90. ) ); gl_PointSize = px * ( .0025 + .0045 * s.z ); }
  else if ( kind < 2.5 ) { float t = f( s.y - time * ( 1.5 + s.w * .9 ) ); p = vec2( f( s.x + ( 1. - t ) * .16 + time * .05 ), t * 1.3 - .15 ); a = .35 + .4 * s.z; gl_PointSize = px * ( .05 + .11 * s.z ); }
  else if ( kind < 3.5 ) { float t = f( s.y - time * ( .02 + .03 * s.w ) ); p = vec2( f( s.x + .05 * sin( time * .4 + s.w * 40. ) ), t ); a = .7; gl_PointSize = px * ( .003 + .006 * s.z ); }
  else { float t = f( s.y - time * ( .10 + .2 * s.w ) ); p = vec2( s.x, t * 1.2 - .1 ); a = smoothstep( 1., .8, t ); gl_PointSize = px * ( .004 + .006 * s.z ); }
  a *= k * step( s.w, 1. ); p += pan * z * .10; gl_Position = vec4( p * 2. - 1., 0., 1. ); }`;
const AFS = `uniform float kind; uniform vec3 c; uniform float dim; varying float a, dp; void main(){ vec2 q = gl_PointCoord - .5; float m; if ( kind > 1.5 && kind < 2.5 ) { float x = q.x + q.y * .14; m = smoothstep( .012, .0, abs( x ) ) * smoothstep( .5, .1, abs( q.y ) ); } else { float r = length( q ) * 2.; m = mix( smoothstep( 1., .0, r ), smoothstep( 1., .25, r ) * .30, kind < .5 ? dp * dp : 0. ); } gl_FragColor = vec4( c * m * a * dim, 1. ); }`;

export class Screen {
  constructor(canvas, base) {
    this.base = `${base}shots/`; this.canvas = canvas; const r = (this.r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' })); r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.autoClear = false;
    this.mobile = matchMedia('(pointer: coarse)').matches; this.tl = new T.TextureLoader(); this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene = new T.Scene(); this.blank = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.blank.needsUpdate = true; this.flat = new T.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); this.flat.needsUpdate = true;
    const u = (this.u = { mem: { value: this.blank }, mixK: { value: 0 }, time: { value: 0 }, aspect: { value: 1 }, memA: { value: 16 / 9 }, tint: { value: new T.Vector3(1, 1, 1) }, lid: { value: 0 }, blur: { value: 0 }, white: { value: 0 }, tears: { value: 0 }, black: { value: 0 }, memK: { value: 0 }, memS: { value: 0 }, adapt: { value: 0 }, tall: { value: 0 }, blind: { value: 0 }, blindK: { value: 0 } });
    for (const k of Object.keys(LOOK)) u[k] ??= { value: LOOK[k] }; for (const i of [0, 1]) Object.assign(u, { ['p' + i]: { value: this.blank }, ['z' + i]: { value: this.flat }, ['v' + i]: { value: this.blank }, ['w' + i]: { value: this.blank }, ['r' + i]: { value: new T.Vector4(0, 0, 1, 1) }, ['k' + i]: { value: new T.Vector2() }, ['o' + i]: { value: new T.Vector2() }, ['m' + i]: { value: 0 } });
    const q = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false })); q.frustumCulled = false; this.scene.add(q);
    const N = 220, s = new Float32Array(N * 4); let e = 7; const rnd = () => (e = (e * 16807) % 2147483647) / 2147483647; for (let i = 0; i < N * 4; i++) s[i] = rnd(); this.airGeo = new T.BufferGeometry(); this.airGeo.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 3), 3)); this.airGeo.setAttribute('s', new T.BufferAttribute(s, 4)); this.air = []; this.airN = N;
    this.ticks = new Set(); this.shots = new Map(); this.layers = [null, null]; this.time = 0; this.wide = 1; this.level = LEVELS.high; this.memory = []; this.ema = 16; this.slow = 0; this.look = { x: 0, y: 0, tx: 0, ty: 0, idle: 9, gx: 0, gy: 0 }; this.reset(); this.quality('auto'); addEventListener('resize', () => this.resize());
    if (this.mobile) addEventListener('deviceorientation', (o) => { if (o.beta === null || this.tilt === false) return; const a = (screen.orientation?.angle ?? 0) * (Math.PI / 180), b = clamp(o.beta, -90, 90), g = clamp(o.gamma, -90, 90), x = g * Math.cos(a) + b * Math.sin(a), y = b * Math.cos(a) - g * Math.sin(a); this.g0 ??= [x, y]; this.g0[0] += (x - this.g0[0]) * 0.01; this.g0[1] += (y - this.g0[1]) * 0.01; this.look.gx = clamp((x - this.g0[0]) / 22, -1, 1); this.look.gy = clamp((y - this.g0[1]) / 22, -1, 1); });
  }
  // ---------- loading ----------
  async index() { this.book ??= await (await fetch(`${this.base}shots.json`)).json(); return this.book; }
  tex(file, mips) { return this.tl.loadAsync(this.base + file).then((t) => { const w = this.level.size, i = t.image; if (mips && w && i.width > w) { const c = document.createElement('canvas'); c.width = w; c.height = Math.round((w * i.height) / i.width); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, c.width, c.height); t.dispose(); t = new T.CanvasTexture(c); } t.colorSpace = T.NoColorSpace; t.generateMipmaps = !!mips; t.minFilter = mips ? T.LinearMipmapLinearFilter : LINE; t.magFilter = LINE; t.anisotropy = 1; return t; }); }
  // Where in the picture something is that can be touched.
  mark(name, i = 0) { const b = this.book[name]; return b.marks?.[i] ?? b.f ?? [0.5, 0.45]; }
  // How loud the voice is that is heard now, whoever it belongs to.
  heard() { return this.hearing ? this.hearing() : 0; }
  // Bring shots near before they are needed; the others are let go.
  async bring(names, only) {
    await this.index(); if (only) for (const [n, x] of this.shots) if (!names.includes(n)) this.drop(n);
    await Promise.all(names.map((n) => { let x = this.shots.get(n); if (!x) { const b = this.book[n]; if (!b) throw new Error('no shot ' + n); x = { name: n, b, v: {} }; this.shots.set(n, x); x.ready = Promise.all([this.tex(`${n}.webp`, 1), this.tex(`${n}_z.webp`)]).then(([p, z]) => { if (x.gone) { p.dispose(); z.dispose(); return; } x.p = p; x.z = z; this.r.initTexture(p); this.r.initTexture(z); }); } return x.ready; }));
  }
  drop(n) { const x = this.shots.get(n); if (!x || this.layers.some((l) => l?.x === x)) return; x.gone = true; x.p?.dispose(); x.z?.dispose(); for (const v of Object.values(x.v)) this.unfilm(v); this.shots.delete(n); }
  unfilm(v) { v.el.pause(); v.el.removeAttribute('src'); v.el.load(); v.t.dispose(); }
  // A clip is opened when its shot is near, and plays only while it is seen.
  film(x, kind) {
    if (!this.level.film || this.noFilm || !x.b[kind]) return null; let v = x.v[kind]; if (v) return v; const el = document.createElement('video'); Object.assign(el, { muted: true, loop: true, playsInline: true, preload: 'auto', crossOrigin: 'anonymous', src: `${this.base}${x.name}_${kind}.${x.b[kind].e ?? 'webm'}` }); el.setAttribute('playsinline', ''); const t = new T.VideoTexture(el); t.colorSpace = T.NoColorSpace; t.minFilter = t.magFilter = LINE; t.generateMipmaps = false;
    v = x.v[kind] = { el, t, ok: false, k: 0 }; const go = () => { v.ok = true; }; el.requestVideoFrameCallback ? el.requestVideoFrameCallback(go) : el.addEventListener('playing', go, { once: true }); el.addEventListener('error', () => { v.bad = true; }, { once: true }); return v;
  }
  // ---------- shots ----------
  // f: the point of interest, where the eye rests. z: how near it starts, z2: how near it ends after `drift` seconds. mix: seconds of dissolve; none is a cut, for closed eyes.
  shot(name, { mix = 0, f, z, z2, drift, look, par } = {}) {
    const x = this.shots.get(name); if (!x?.p) throw new Error('shot not ready: ' + name); const b = x.b, L = { x, f: f ?? b.f ?? [0.5, 0.42], z: z ?? b.z ?? 1.06, t: 0, drift: drift ?? 16, par: par ?? b.par ?? 1, near: 0, k: { i: 0, s: 0 }, cx: 0, cy: 0 }; L.z2 = z2 ?? L.z * 1.07; const old = this.layers[0]; if (mix > 0 && old) { this.layers[1] = L; this.mixing = { t: 0, s: mix, look: this.lookOf(b, look) }; } else { this.layers = [L, null]; this.mixing = null; this.u.mixK.value = 0; this.style(this.lookOf(b, look)); this.look.tx = this.look.ty = this.look.x = this.look.y = 0; if (old && old.x !== x) this.rest(old); }
    this.cur = L; this.speaking = false; this.film(x, 'i'); this.film(x, 's'); return L;
  }
  rest(L) { for (const v of Object.values(L.x.v)) { v.el.pause(); v.k = 0; } }
  lookOf(b, o) { return { ...LOOK, ...this.mood, ...b.look, ...o }; }
  style(L) { this.now = L; for (const [k, v] of Object.entries(L)) k === 'tint' ? this.u.tint.value.set(...v) : this.u[k] && (this.u[k].value = v); }
  reset(mood = {}) { this.mood = mood; this.style({ ...LOOK, ...mood }); const u = this.u; for (const k of ['blur', 'white', 'tears', 'black', 'memK', 'adapt', 'blind', 'blindK']) u[k].value = 0; }
  // The person in the picture speaks: the talking film while there is voice, the quiet one in every pause.
  talk(open) { this.mouth = open; }
  attend(on, near = 1) { if (this.cur) this.cur.want = on ? near : 0; return this; }
  weather(...list) { for (const a of this.air) { a.o.removeFromParent(); a.o.material.dispose(); } this.air = list.map(([kind, k = 1, c = [1, 0.85, 0.6], dim = 1]) => { const m = new T.ShaderMaterial({ vertexShader: AVS, fragmentShader: AFS, uniforms: { time: this.u.time, kind: { value: AIR[kind] }, k: { value: 1 }, px: { value: 800 }, aspect: this.u.aspect, pan: { value: new T.Vector2() }, c: { value: new T.Vector3(...c) }, dim: { value: dim } }, blending: T.AdditiveBlending, transparent: true, depthTest: false, depthWrite: false }), o = new T.Points(this.airGeo, m); o.frustumCulled = false; o.renderOrder = 1; o.count = k; this.scene.add(o); return { o, k, m, dim }; }); }
  clear() { this.ticks.clear(); this.hearing = null; this.layers.forEach((l) => l && this.rest(l)); this.layers = [null, null]; this.mixing = null; this.weather(); this.shake = 0; this.sway = 1; this.speaking = false; this.mouth = null; this.reset(); const u = this.u; u.p0.value = u.p1.value = this.blank; }
  // ---------- memory ----------
  keep(tag) { const x = this.cur?.x; if (!x) return null; if (tag && !this.memory.includes(x)) this.memory.push(x); return x; }
  recall(x) { this.u.mem.value = x?.p ?? this.blank; }
  // ---------- the eyes ----------
  resize() { const W = innerWidth, H = innerHeight; this.r.setPixelRatio(this.dpr); this.r.setSize(W, H, false); this.u.aspect.value = W / H; }
  quality(name) { const auto = !LEVELS[name], weak = this.mobile && ((navigator.deviceMemory ?? 6) <= 3 || (navigator.hardwareConcurrency ?? 8) <= 4); this.level = LEVELS[auto ? (weak ? 'medium' : 'high') : name]; this.levelName = auto ? 'auto' : name; this.dprMax = Math.min(devicePixelRatio || 1, this.level.dpr); if (name === 'cinematic') this.dprMax = Math.max(1, Math.min(this.level.dpr, devicePixelRatio || 1)); this.dpr = this.dprMax; this.slow = 0; this.resize(); }
  drag(dx, dy) { const l = this.look, k = this.invert ? -1 : 1, v = this.cur?.view; if (!v) return; const px = innerWidth / v.w, py = innerHeight / v.h; l.tx = clamp(l.tx - (dx / Math.max(80, px * v.fx)) * k, -1, 1); l.ty = clamp(l.ty - (dy / Math.max(80, py * v.fy)) * k, -1, 1); l.idle = 0; }
  // Which part of the picture is on the screen. Everything is measured in the picture: x to the right, y down, 0 to 1.
  frame(L, dt) {
    const A = innerWidth / innerHeight, P = L.x.b.a ?? 16 / 9, l = this.look; L.t += dt; L.near = damp(L.near, L.want ?? 0, (L.want ?? 0) > L.near ? 0.55 : 0.8, dt); const e = Math.min(1, L.t / L.drift), z = (L.z + (L.z2 - L.z) * e * (2 - e)) * (1 + 0.075 * L.near) * (1 / this.wide);
    // cover the screen; on a tall phone stop before the sides are lost and let the picture fade into its own light above and below
    let w = 1 / z, h = ((w * P) / A), tall = 0; if (h > 1 / z) { const need = L.x.b.min ?? 0.42; h = 1 / z; w = (h * A) / P; if (w < need) { w = need / Math.max(1, z / 1.06); h = (w * P) / A; tall = 1; } }
    const t = this.time, s = this.sway ?? 1, sx = (Math.sin(t * 0.43) * 0.5 + Math.sin(t * 0.71 + 1) * 0.3) * 0.0042 * s + (Math.sin(t * 31) + Math.sin(t * 47)) * 0.003 * (this.shake ?? 0), sy = (Math.sin(t * 0.61) * 0.5 + Math.sin(t * 0.97 + 2) * 0.25) * 0.0046 * s + (Math.sin(t * 37) + Math.sin(t * 29)) * 0.004 * (this.shake ?? 0);
    const mx = Math.max(0, (1 - w) / 2), my = Math.max(0, (1 - h) / 2), X = clamp(L.f[0] - 0.5, -mx, mx), y0 = h > 1 ? (L.x.b.up ?? 0.07) * Math.min(1, h - 1) * 2 : clamp(L.f[1] - 0.5, -my, my), lx = l.x + l.gx * 0.35, ly = l.y + l.gy * 0.3; // look: to one side as far as the picture goes, seen from where the eye rests
    const dx = lx > 0 ? lx * (mx - X) : lx * (mx + X), dy = h > 1 ? ly * 0.03 : ly > 0 ? ly * (my - y0) : ly * (my + y0); const cx = 0.5 + X + dx * 0.96 + sx, cy = 0.5 + y0 + dy * 0.96 + sy; const v = (L.view = { x: cx - w / 2, y: cy - h / 2, w, h, fx: Math.max(0.12, mx - Math.abs(X) * 0.5), fy: Math.max(0.1, my), tall });
    const p = 0.030 * L.par * (L.fk > 0.5 ? 0.7 : 1); L.ox = (lx * 0.9 + sx * 26) * p; L.oy = (ly * 0.6 + sy * 22) * p * 1.2; return v;
  }
  // Pixels on the screen of a point in the picture; `out` when it cannot be seen without turning.
  project(at, o = {}) { const v = this.cur?.view; if (!v) return { x: -99, y: -99, out: true }; o.x = ((at[0] - v.x) / v.w) * innerWidth; o.y = ((at[1] - v.y) / v.h) * innerHeight; return o; }
  // Where a voice stands between the ears.
  pan(at) { const v = this.cur?.view; return v ? clamp(((at?.[0] ?? this.cur.f[0]) - v.x) / v.w - 0.5, -0.5, 0.5) * 0.7 : 0; }
  update(dt) {
    this.time += dt; for (const f of [...this.ticks]) f(dt, this.time); const u = this.u, l = this.look; u.time.value = this.time; l.idle += dt; if (l.idle > 3.5) { l.tx *= Math.exp(-dt * 0.5); l.ty *= Math.exp(-dt * 0.5); } l.x = damp(l.x, l.tx, 9, dt); l.y = damp(l.y, l.ty, 9, dt);
    if (this.mixing) { const m = this.mixing; m.t += dt; const k = Math.min(1, m.t / m.s); u.mixK.value = k * k * (3 - 2 * k); if (k >= 1) { const old = this.layers[0]; this.layers = [this.layers[1], null]; this.mixing = null; u.mixK.value = 0; this.style(m.look); if (old.x !== this.layers[0].x) this.rest(old); } }
    if (this.mouth) { const o = this.mouth(); this.voiced = o > 0.12 ? 0.32 : (this.voiced ?? 0) - dt; } const say = !!this.mouth && this.voiced > 0; let tall = 0;
    this.layers.forEach((L, i) => {
      if (!L) return; const x = L.x, v = this.frame(L, dt), on = L === this.cur; tall = Math.max(tall, v.tall); for (const kind of ['i', 's']) { const c = x.v[kind]; if (!c || c.bad) continue; if (c.el.paused && !this.halt && !document.hidden) c.el.play().catch(() => {}); }
      const s = x.v.s, id = x.v.i, S = s?.ok && !s.bad, I = id?.ok && !id.bad; let ws = S && on && say ? 1 : 0; if (S) { const e = s.el, T = e.duration || 4; if (ws && L.k.s < 0.02 && e.currentTime > 0.3) e.currentTime = 0; if (!ws && on && L.k.s > 0.5 && !this.halt && e.currentTime > 0.2 && e.currentTime < T - 0.25) ws = 1; } /* a clip leaves the picture, and comes back to it, only where the two are the same: never two faces at once */ L.k.s = damp(L.k.s, ws, ws ? 11 : 6, dt); L.k.i = damp(L.k.i, I ? 1 : 0, 2.2, dt); if (S && !I) { L.k.s = damp(L.k.s, ws, 5, dt); } L.fk = Math.max(L.k.s, L.k.i);
      u['p' + i].value = x.p; u['z' + i].value = x.z; if (id) u['v' + i].value = id.t; if (s) u['w' + i].value = s.t; u['k' + i].value.set(I ? L.k.i : 0, S ? L.k.s : 0); u['r' + i].value.set(v.x, 1 - v.y - v.h, v.w, v.h); u['o' + i].value.set(L.ox, -L.oy);
    }); u.tall.value = tall; for (const a of this.air) { a.m.uniforms.px.value = Math.min(innerWidth, innerHeight) * this.dpr * 1.6; a.m.uniforms.pan.value.set(-l.x - l.gx * 0.4, l.y); }
    this.airGeo.setDrawRange(0, Math.round(this.airN * this.level.dust)); for (const a of this.air) { a.m.uniforms.k.value = a.k; a.m.uniforms.dim.value = a.dim * (1 - u.lid.value) * (1 - u.black.value) * (1 - u.white.value); }
  }
  render() { this.r.render(this.scene, this.cam); this.calls = this.r.info.render.calls; }
  pause(on) { this.halt = on; if (on) for (const L of this.layers) if (L) for (const v of Object.values(L.x.v)) v.el.pause(); }
  // Keep the frame rate: resolution goes down first, and comes back when there is room.
  adapt(ms) { if (ms > 250 || this.level.hold) return; this.ema += (ms - this.ema) * 0.05; this.slow = this.ema > 30 ? this.slow + 1 : this.ema < 19 ? this.slow - 0.25 : this.slow * 0.98; if (this.slow > 45 && this.dpr > 0.75) { this.dpr = Math.max(0.75, this.dpr - 0.2); this.slow = 0; this.resize(); } else if (this.slow < -120 && this.dpr < this.dprMax) { this.dpr = Math.min(this.dprMax, this.dpr + 0.1); this.slow = 0; this.resize(); } }
}
