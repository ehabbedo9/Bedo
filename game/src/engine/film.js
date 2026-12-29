import * as T from 'three';
// The picture chain: scene (HDR, MSAA, depth) → bloom, light shafts, two kinds of blur → one last pass that grades the picture and draws the eyelids.
// The look is that of a memory: sharp where you are looking, soft at the edges, highlights that bleed warm, blacks that never quite close.
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const pass = (fs, u) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: `varying vec2 vUv;${fs}`, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });
const HF = T.HalfFloatType, half = (w, h) => new T.WebGLRenderTarget(Math.max(2, Math.round(w)), Math.max(2, Math.round(h)), { type: HF, depthBuffer: false });
// What every scene starts from; a scene may change any of it.
// Clear air: no veil, no light leaks, no shafts over the picture. Only the brightest points bleed a little.
export const LOOK = { sat: 0.98, exposure: 0.86, bloom: 0.10, contrast: 1.2, vig: 0.18, glow: 1, dream: 0.10, haze: 0, leak: 0, hal: 0.35, rays: 0, grain: 0.014, shadowT: [0.95, 0.99, 1.07], lightT: [1.05, 1, 0.93], hazeC: [1, 0.86, 0.68], leakC: [1, 0.55, 0.22] };
export class Film {
  constructor(renderer) {
    this.r = renderer; this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.sc = new T.Scene(); this.sc.add(this.quad); this.cam = new T.OrthographicCamera();
    this.samples = 4; this.levels = 4; this.dof = true; this.shafts = true; this.sun = null; // sun: a point far away in the direction of the light
    const v2 = () => ({ value: new T.Vector2() }), t = () => ({ value: null }), f = (value = 0) => ({ value }), v3 = (...a) => ({ value: new T.Vector3(...a) });
    this.down = pass('uniform sampler2D t; uniform vec2 px; uniform float thr; void main(){ vec4 c = texture2D(t,vUv)*4.; c += texture2D(t,vUv+px*vec2(-1.,-1.)) + texture2D(t,vUv+px*vec2(1.,-1.)) + texture2D(t,vUv+px*vec2(-1.,1.)) + texture2D(t,vUv+px*vec2(1.,1.)); c /= 8.; c = min( c, vec4(24.) ); if ( thr > 0. ) { float l = max( c.r, max( c.g, c.b ) ); c.rgb *= smoothstep( thr, thr * 2.2, l ); } gl_FragColor = c; }', { t: t(), px: v2(), thr: f() });
    this.up = pass('uniform sampler2D t; uniform vec2 px; void main(){ vec3 c = texture2D(t,vUv+px*vec2(-2.,0.)).rgb + texture2D(t,vUv+px*vec2(2.,0.)).rgb + texture2D(t,vUv+px*vec2(0.,2.)).rgb + texture2D(t,vUv+px*vec2(0.,-2.)).rgb; c += 2.*( texture2D(t,vUv+px*vec2(-1.,1.)).rgb + texture2D(t,vUv+px*vec2(1.,1.)).rgb + texture2D(t,vUv+px*vec2(1.,-1.)).rgb + texture2D(t,vUv+px*vec2(-1.,-1.)).rgb ); gl_FragColor = vec4( c / 12., 1. ); }', { t: t(), px: v2() });
    this.up.blending = T.AdditiveBlending; this.up.transparent = true;
    // Background only: what is in front of the focus is left out, so nobody grows a halo.
    const LZ = 'float lz( float d ){ return near * far / ( far - d * ( far - near ) ); }';
    this.back = pass(`uniform sampler2D t, z; uniform vec2 px; uniform float near, far, foc; ${LZ} void main(){ vec4 s = vec4( 0. ); for ( int i = 0; i < 9; i++ ) { vec2 o = vUv + px * vec2( float( i % 3 ) - 1., float( i / 3 ) - 1. ); float k = smoothstep( foc * 1.12, foc * 1.7, lz( texture2D( z, o ).r ) ) + .0015; s += vec4( min( texture2D( t, o ).rgb, vec3( 12. ) ) * k, k ); } gl_FragColor = s / 9.; }`, { t: t(), z: t(), px: v2(), near: f(0.05), far: f(220), foc: f(2) });
    this.ray = pass('uniform sampler2D t; uniform vec2 sun; uniform float aspect; void main(){ vec2 d = ( sun - vUv ) * .92 / 18.; vec2 p = vUv; vec3 c = vec3( 0. ); float w = 1., a = 0.; float j = fract( sin( dot( vUv, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); p += d * j; for ( int i = 0; i < 18; i++ ) { vec3 q = texture2D( t, clamp( p, vec2( .002 ), vec2( .998 ) ) ).rgb; c += q / ( 1. + max( q.r, max( q.g, q.b ) ) * .9 ) * w; a += w; w *= .945; p += d; } vec2 e = ( sun - vUv ) * vec2( aspect, 1. ); gl_FragColor = vec4( c / a * ( .16 + .84 * exp( - dot( e, e ) * 2.2 ) ), 1. ); }', { t: t(), sun: v2(), aspect: f(1) });
    this.u = {
      t: t(), bl: t(), soft: t(), bg: t(), z: t(), rayT: t(), mem: t(), time: f(), aspect: f(1), memA: f(1), bloom: f(), exposure: f(1), sat: f(1), contrast: f(1), shadowT: v3(1, 1, 1), lightT: v3(1, 1, 1), hazeC: v3(1, 1, 1), leakC: v3(1, 1, 1),
      vig: f(), glow: f(1), grain: f(), dream: f(), haze: f(), leak: f(), hal: f(), rays: f(), dofK: f(), near: f(0.05), far: f(220), foc: f(2), lid: f(), blur: f(), white: f(), tears: f(), black: f(), bars: f(), memK: f(), memS: f(), adapt: f(),
    };
    this.reset();
    this.final = pass(`uniform sampler2D t, bl, soft, bg, z, rayT, mem; uniform float glow, time, aspect, memA, bloom, exposure, sat, contrast, vig, grain, lid, blur, white, tears, black, bars, dream, haze, leak, hal, rays, dofK, near, far, foc, memK, memS, adapt; uniform vec3 shadowT, lightT, hazeC, leakC; ${LZ}
      float h( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
      float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f*f*(3.-2.*f); return mix( mix( h(i), h(i+vec2(1,0)), f.x ), mix( h(i+vec2(0,1)), h(i+vec2(1,1)), f.x ), f.y ); }
      vec3 film( vec3 x ){ return clamp( ( x * ( 2.51 * x + .03 ) ) / ( x * ( 2.43 * x + .59 ) + .14 ), 0., 1. ); }
      void main(){
        vec2 uv = vUv, c = vUv - .5;
        if ( tears > .001 ) { float a = n( vec2( uv.x * 5., uv.y * 2.4 + time * .16 ) ), b = n( vec2( uv.x * 13. + 4., uv.y * 5. + time * .3 ) ); uv += ( vec2( a, b ) - .5 ) * .075 * tears * ( .35 + smoothstep( .75, .0, vUv.y ) ); }
        vec3 col = texture2D( t, uv ).rgb, so = texture2D( soft, uv ).rgb;
        if ( dofK > .001 ) { float d = lz( texture2D( z, uv ).r ); vec4 b = texture2D( bg, uv ); float far_ = smoothstep( foc * 1.25, foc * 3.4, d ) * step( .004, b.a ), nea = smoothstep( foc * .52, foc * .20, d ); col = mix( col, b.rgb / max( b.a, .0015 ), far_ * dofK ); col = mix( col, so, nea * dofK * .85 ); }
        vec2 e2 = c * vec2( min( aspect, 1.6 ) / 1.25, aspect < 1. ? .82 : 1. ); float edge = smoothstep( .085, .42, dot( e2, e2 ) + ( n( vUv * 2.3 + time * .03 ) - .5 ) * .06 );
        float bk = max( max( blur, tears * .85 ), edge * dream * .92 ); col = mix( col, so, min( 1., bk ) );
        vec3 b0 = texture2D( bl, uv ).rgb; col += b0 * bloom * mix( vec3( 1. ), vec3( 1.30, .84, .56 ), hal );
        if ( rays > .001 ) col += texture2D( rayT, uv ).rgb * vec3( 1.06, .80, .56 ) * rays;
        float br_ = 1. + .035 * dream * sin( time * .37 ) + .02 * dream * sin( time * .83 + 1. ); // the light breathes
        col *= exposure * br_ * ( 1. + adapt );
        col += hazeC * haze * ( .55 + .45 * n( vUv * vec2( 1.6, 2.2 ) + vec2( time * .02, -time * .013 ) ) ) * ( .7 + .6 * smoothstep( .75, .25, vUv.y ) );
        col = film( col ); vec3 sf = film( so * exposure * br_ ); vec3 scr = 1. - ( 1. - col ) * ( 1. - sf ); col = mix( col, mix( scr * .80, col, .35 ), dream * .42 ); // a soft double of the picture laid over itself
        float yl = clamp( min( col.r, col.g ) - col.b, 0., 1. ) * smoothstep( .35, .8, col.r ); col.g -= yl * .20; col.b += yl * .06; // lemon turns to honey
        float l = dot( col, vec3( .2126, .7152, .0722 ) );
        col = mix( vec3( l ), col, sat ); col *= mix( shadowT, lightT, smoothstep( .02, .62, l ) ); { float l1 = max( dot( col, vec3( .3, .59, .11 ) ), .0005 ), l2 = max( ( l1 - .32 ) * contrast + .32, l1 * .38 ); col = clamp( mix( col * ( l2 / l1 ), ( col - .32 ) * contrast + .32, smoothstep( .015, .17, l1 ) ), 0., 1. ); } /* in the dark the colour keeps its own hue: channel by channel, brown hair turned red */
        vec2 q = vUv + vec2( sin( time * .05 ), cos( time * .041 ) ) * .12; float lk = smoothstep( .42, 1.05, n( q * vec2( 1.1, .8 ) + vec2( time * .02, 2. ) ) * .75 + abs( c.x ) * .95 ); col += leakC * leak * lk * lk * .30 * ( 1. - l * .6 ); // light finding its way in from the side
        col = col * ( 1. - .035 * dream ) + vec3( .030, .024, .026 ) * dream; // blacks stay open
        vec2 d = c * vec2( min( aspect, 1.9 ) / 1.5, 1. ); col *= 1. - vig * smoothstep( .1, .95, dot( d, d ) * 1.9 );
        col = mix( col, vec3( 1., .975, .93 ), white );
        // eyelids: two soft curved lids with blood-warm skin at the edge, and on their inside whatever the eye still remembers
        float arc = .5 * ( 1. - lid ), curve = 1. - 1.1 * c.x * c.x; float open = ( arc * 1.25 ) * curve - .02 * lid; float dist = open - abs( c.y + .06 * lid * ( .5 - abs( c.x ) ) );
        float lidM = lid < .002 ? 0. : 1. - smoothstep( -.01, .05 + .16 * lid, dist ), fl = n( vUv * 3. + time * .05 ); vec3 lidC = vec3( .034, .0105, .0060 ) * glow * ( 1. + .6 * fl ) * ( 1. - smoothstep( .9, 1., lid ) * .45 );
        if ( memK > .001 ) { float ma = sqrt( aspect / memA ); vec2 q = c * vec2( ma, 1. / ma ); q.y -= .05 * step( 1.2, ma ); vec2 mu = .5 + q * ( .94 - .10 * memS ) + ( vec2( n( vUv * 2.5 + time * .11 ), n( vUv * 2.5 + 7. - time * .09 ) ) - .5 ) * .05; vec3 m = texture2D( mem, mu ).rgb; float ml = dot( m, vec3( .3, .59, .11 ) ); m = mix( vec3( ml ) * vec3( 1.25, .86, .55 ), m, .35 ); float mv = smoothstep( .36, .06, dot( q * vec2( 1., 1.15 ), q * vec2( 1., 1.15 ) ) + ( n( vUv * 4. - time * .1 ) - .5 ) * .14 ); vec2 me = smoothstep( .5, .27, abs( mu - .5 ) ); mv *= me.x * me.y; lidC += m * m * mv * memK * .95; }
        col = mix( col, lidC, lidM );
        float br = bars * .5; col *= 1. - step( .5 - br, abs( c.y ) ) * step( .001, bars );
        col *= 1. - black; col += ( h( vUv * 917. + fract( time ) * 7. ) - .5 ) * grain * ( .25 + 1.5 * sqrt( l ) * ( 1. - .55 * l ) );
        gl_FragColor = vec4( pow( max( col, 0. ), vec3( 1. / 2.2 ) ), 1. );
      }`, this.u);
    this.memory = []; this.memI = 0; // frames the eye has kept
  }
  reset() { const u = this.u; for (const [k, v] of Object.entries(LOOK)) if (Array.isArray(v)) u[k].value.set(...v); else u[k].value = v; for (const k of ['blur', 'white', 'tears', 'black', 'adapt', 'memK']) u[k].value = 0; }
  size(w, h) {
    this.w = w; this.h = h; this.rt?.depthTexture?.dispose(); this.rt?.dispose(); for (const x of [...(this.pyr ?? []), this.softRT, this.softRT2, this.bgA, this.bgB, this.rayRT]) x?.dispose();
    const dt = this.dof ? new T.DepthTexture(w, h, T.UnsignedIntType) : null; this.rt = new T.WebGLRenderTarget(w, h, { type: HF, samples: this.samples, ...(dt ? { depthTexture: dt } : {}) });
    this.pyr = []; let a = w, b = h; for (let i = 0; i < this.levels; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.pyr.push(half(a, b)); }
    this.softRT = half(w / 8, h / 8); this.softRT2 = this.softRT.clone(); this.bgA = this.dof ? half(w / 3, h / 3) : null; this.bgB = this.dof ? this.bgA.clone() : null; this.rayRT = this.shafts ? half(w / 4, h / 4) : null; this.u.aspect.value = w / h;
  }
  blit(m, to, clear = true) { this.quad.material = m; this.r.setRenderTarget(to); this.r.autoClear = clear; this.r.render(this.sc, this.cam); }
  // one step of blur from a to b, reach in pixels of a
  blurStep(a, b, k) { const u = this.down.uniforms; u.thr.value = 0; u.t.value = a.texture; u.px.value.set(k / a.width, k / a.height); this.blit(this.down, b); }
  render(scene, cam, dt) {
    const r = this.r, P = this.pyr, u = this.u, d = this.down.uniforms; u.time.value += dt; r.autoClear = true; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); this.tris = r.info.render.triangles; this.calls = r.info.render.calls;
    let src = this.rt; for (let i = 0; i < P.length; i++) { d.t.value = src.texture; d.px.value.set(1 / src.width, 1 / src.height); d.thr.value = i ? 0 : 0.95; this.blit(this.down, P[i]); src = P[i]; }
    for (let i = P.length - 1; i > 0; i--) { this.up.uniforms.t.value = P[i].texture; this.up.uniforms.px.value.set(0.7 / P[i].width, 0.7 / P[i].height); this.blit(this.up, P[i - 1], false); }
    this.blurStep(this.rt, this.softRT, 3); this.blurStep(this.softRT, this.softRT2, 1.5); this.blurStep(this.softRT2, this.softRT, 2); if (u.blur.value > 0.05 || u.tears.value > 0.05) { this.blurStep(this.softRT, this.softRT2, 1.6); this.blurStep(this.softRT2, this.softRT, 1.6); }
    const dof = this.dof ? u.dofK.value : 0; if (dof > 0.001) { const b = this.back.uniforms; b.t.value = this.rt.texture; b.z.value = this.rt.depthTexture; b.px.value.set(1.6 / this.w, 1.6 / this.h); b.near.value = u.near.value = cam.near; b.far.value = u.far.value = cam.far; b.foc.value = u.foc.value; this.blit(this.back, this.bgA); this.blurStep(this.bgA, this.bgB, 1.5); this.blurStep(this.bgB, this.bgA, 2.3); this.blurStep(this.bgA, this.bgB, 1.6); u.bg.value = this.bgB.texture; u.z.value = this.rt.depthTexture; }
    const want = u.rays.value; let ray = 0; if (this.shafts && this.sun && want > 0.001) { S.copy(this.sun).applyMatrix4(cam.matrixWorldInverse); if (S.z < 0) { S.applyMatrix4(cam.projectionMatrix); const m = Math.max(Math.abs(S.x), Math.abs(S.y)); ray = want * Math.max(0, 1 - Math.max(0, m - 0.8) / 0.9); if (ray > 0.005) { const q = this.ray.uniforms; q.t.value = P[0].texture; q.aspect.value = u.aspect.value; q.sun.value.set(S.x * 0.5 + 0.5, S.y * 0.5 + 0.5); this.blit(this.ray, this.rayRT); u.rayT.value = this.rayRT.texture; } else ray = 0; } }
    u.rays.value = ray; const dk = u.dofK.value; u.dofK.value = dof; u.t.value = this.rt.texture; u.bl.value = P[0].texture; u.soft.value = this.softRT.texture; r.autoClear = true; this.blit(this.final, null); u.rays.value = want; u.dofK.value = dk;
  }
  // Keep this moment: a small soft copy of what is in front of the eyes, to come back behind the lids later.
  keep(tag) { const a = tag ? [] : this.memory; let m = (tag && (this.best ??= {})[tag]) || (a.length >= 14 ? a.splice(1 + (this.memI++ % 9), 1)[0] : { rt: new T.WebGLRenderTarget(384, 384, { depthBuffer: false }) }); if (tag) this.best[tag] = m; m.tag = tag; m.a = this.u.aspect.value; const lid = this.u.lid.value; this.u.lid.value = 0; const k = this.u.memK.value, w = this.u.white.value, b = this.u.black.value; this.u.memK.value = this.u.white.value = this.u.black.value = 0; if (this.u.t.value) { this.blit(this.final, m.rt); a.push(m); } Object.assign(this.u.lid, { value: lid }); this.u.memK.value = k; this.u.white.value = w; this.u.black.value = b; this.r.setRenderTarget(null); return m; }
  // A picture made on another screen keeps its own shape: it is fitted, not stretched.
  recall(m) { this.u.mem.value = m ? (m.isTexture ? m : m.rt.texture) : null; this.u.memA.value = m?.a ?? 1; }
}
const S = new T.Vector3();
