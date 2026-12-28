import * as T from 'three';
// Whole image chain: scene (HDR, MSAA) → small bloom pyramid → one grading pass that also draws the eyelids.
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0., 1. ); }';
const pass = (fs, u) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });
export class Film {
  constructor(renderer) {
    this.r = renderer; this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.sc = new T.Scene(); this.sc.add(this.quad); this.cam = new T.OrthographicCamera();
    this.samples = 4; this.levels = 4;
    this.down = pass('varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float thr; void main(){ vec3 c = texture2D(t,vUv).rgb*4.; c += texture2D(t,vUv+px*vec2(-1.,-1.)).rgb + texture2D(t,vUv+px*vec2(1.,-1.)).rgb + texture2D(t,vUv+px*vec2(-1.,1.)).rgb + texture2D(t,vUv+px*vec2(1.,1.)).rgb; c /= 8.; c = min( c, vec3(24.) ); if ( thr > 0. ) { float l = max( c.r, max( c.g, c.b ) ); c *= smoothstep( thr, thr * 2.2, l ); } gl_FragColor = vec4( c, 1. ); }', { t: { value: null }, px: { value: new T.Vector2() }, thr: { value: 0 } });
    this.up = pass('varying vec2 vUv; uniform sampler2D t; uniform vec2 px; void main(){ vec3 c = texture2D(t,vUv+px*vec2(-2.,0.)).rgb + texture2D(t,vUv+px*vec2(2.,0.)).rgb + texture2D(t,vUv+px*vec2(0.,2.)).rgb + texture2D(t,vUv+px*vec2(0.,-2.)).rgb; c += 2.*( texture2D(t,vUv+px*vec2(-1.,1.)).rgb + texture2D(t,vUv+px*vec2(1.,1.)).rgb + texture2D(t,vUv+px*vec2(1.,-1.)).rgb + texture2D(t,vUv+px*vec2(-1.,-1.)).rgb ); gl_FragColor = vec4( c / 12., 1. ); }', { t: { value: null }, px: { value: new T.Vector2() } });
    this.up.blending = T.AdditiveBlending; this.up.transparent = true;
    this.u = {
      t: { value: null }, bl: { value: null }, soft: { value: null }, time: { value: 0 }, aspect: { value: 1 }, bloom: { value: 0.35 }, exposure: { value: 1 }, sat: { value: 0.94 }, contrast: { value: 1.06 },
      shadowT: { value: new T.Vector3(0.95, 0.99, 1.06) }, lightT: { value: new T.Vector3(1.05, 1, 0.94) }, vig: { value: 0.36 }, glow: { value: 1 }, grain: { value: 0.011 },
      lid: { value: 0 }, blur: { value: 0 }, white: { value: 0 }, tears: { value: 0 }, black: { value: 0 }, bars: { value: 0 },
    };
    this.final = pass(`varying vec2 vUv; uniform sampler2D t, bl, soft; uniform float glow, time, aspect, bloom, exposure, sat, contrast, vig, grain, lid, blur, white, tears, black, bars; uniform vec3 shadowT, lightT;
      float h( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
      float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f*f*(3.-2.*f); return mix( mix( h(i), h(i+vec2(1,0)), f.x ), mix( h(i+vec2(0,1)), h(i+vec2(1,1)), f.x ), f.y ); }
      vec3 film( vec3 x ){ return clamp( ( x * ( 2.51 * x + .03 ) ) / ( x * ( 2.43 * x + .59 ) + .14 ), 0., 1. ); }
      void main(){
        vec2 uv = vUv, c = vUv - .5;
        if ( tears > .001 ) { float a = n( vec2( uv.x * 5., uv.y * 2.4 + time * .16 ) ), b = n( vec2( uv.x * 13. + 4., uv.y * 5. + time * .3 ) ); uv += ( vec2( a, b ) - .5 ) * .075 * tears * ( .35 + smoothstep( .75, .0, vUv.y ) ); }
        vec3 col = texture2D( t, uv ).rgb; float bk = max( blur, tears * .85 );
        if ( bk > .001 ) col = mix( col, texture2D( soft, uv ).rgb, min( 1., bk ) );
        col += texture2D( bl, uv ).rgb * bloom; col *= exposure;
        col = film( col ); float l = dot( col, vec3( .2126, .7152, .0722 ) );
        col = mix( vec3( l ), col, sat ); col *= mix( shadowT, lightT, smoothstep( .02, .62, l ) ); col = clamp( ( col - .32 ) * contrast + .32, 0., 1. );
        vec2 d = c * vec2( min( aspect, 1.9 ) / 1.5, 1. ); col *= 1. - vig * smoothstep( .1, .95, dot( d, d ) * 1.9 );
        col = mix( col, vec3( 1., .985, .95 ), white );
        // eyelids: two soft curved lids with a hint of blood-warm skin at the edge
        float arc = .5 * ( 1. - lid ), curve = 1. - .55 * c.x * c.x * 4. * .5; float open = ( arc * 1.25 ) * curve - .02 * lid; float dist = open - abs( c.y + .06 * lid * ( .5 - abs( c.x ) ) );
        float lidM = lid < .002 ? 0. : 1. - smoothstep( -.01, .05 + .16 * lid, dist ); vec3 lidC = vec3( .026, .0085, .0055 ) * glow * ( 1. + .6 * n( vUv * 3. + time * .05 ) ) * ( 1. - smoothstep( .9, 1., lid ) * .55 );
        col = mix( col, lidC, lidM );
        float br = bars * .5; col *= 1. - step( .5 - br, abs( c.y ) ) * step( .001, bars );
        col *= 1. - black; col += ( h( vUv * 917. + fract( time ) * 7. ) - .5 ) * grain * ( .25 + 1.5 * sqrt( l ) * ( 1. - .55 * l ) );
        gl_FragColor = vec4( pow( max( col, 0. ), vec3( 1. / 2.2 ) ), 1. );
      }`, this.u);
  }
  size(w, h) {
    this.w = w; this.h = h; this.rt?.dispose(); this.pyr?.forEach((x) => x.dispose());
    this.rt = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, samples: this.samples });
    this.pyr = []; let a = w, b = h; for (let i = 0; i < this.levels; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.pyr.push(new T.WebGLRenderTarget(a, b, { type: T.HalfFloatType, depthBuffer: false })); }
    this.softRT?.dispose(); this.softRT = new T.WebGLRenderTarget(w >> 3, h >> 3, { type: T.HalfFloatType, depthBuffer: false }); this.softRT2?.dispose(); this.softRT2 = this.softRT.clone(); this.u.aspect.value = w / h;
  }
  blit(m, to, clear = true) { this.quad.material = m; this.r.setRenderTarget(to); this.r.autoClear = clear; this.r.render(this.sc, this.cam); }
  render(scene, cam, dt) {
    const r = this.r, P = this.pyr; this.u.time.value += dt; r.autoClear = true; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); this.tris = r.info.render.triangles; this.calls = r.info.render.calls;
    let src = this.rt; for (let i = 0; i < P.length; i++) { this.down.uniforms.t.value = src.texture; this.down.uniforms.px.value.set(1 / src.width, 1 / src.height); this.down.uniforms.thr.value = i ? 0 : 0.95; this.blit(this.down, P[i]); src = P[i]; }
    for (let i = P.length - 1; i > 0; i--) { this.up.uniforms.t.value = P[i].texture; this.up.uniforms.px.value.set(0.7 / P[i].width, 0.7 / P[i].height); this.blit(this.up, P[i - 1], false); }
    if (this.u.blur.value > 0.001 || this.u.tears.value > 0.001) {
      this.down.uniforms.thr.value = 0; this.down.uniforms.t.value = this.rt.texture; this.down.uniforms.px.value.set(3 / this.w, 3 / this.h); this.blit(this.down, this.softRT);
      for (let i = 0; i < 2; i++) { this.down.uniforms.t.value = this.softRT.texture; this.down.uniforms.px.value.set(1.6 / this.softRT.width, 1.6 / this.softRT.height); this.blit(this.down, this.softRT2); this.down.uniforms.t.value = this.softRT2.texture; this.blit(this.down, this.softRT); }
    }
    this.u.t.value = this.rt.texture; this.u.bl.value = P[0].texture; this.u.soft.value = this.softRT.texture; r.autoClear = true; this.blit(this.final, null); r.autoClear = true;
  }
}
