// engine.js: a small WebGL2 painter for the dream. Sprites, bent islands, light ribbons, living skies, glow and lens.
// World units: y grows upward, the view is about 1000 units high on a wide screen.
const VS = `#version 300 es
layout(location=0) in vec2 p; layout(location=1) in vec2 uv; layout(location=2) in vec4 c; layout(location=3) in vec4 h;
uniform vec4 cam; out vec2 v; out vec4 C; out vec4 H;
void main(){ v=uv; C=c; H=h; gl_Position=vec4((p-cam.xy)*cam.zw,0.,1.); }`;
// c.rgb multiplies, c.a fades; h.rgb is the haze colour, h.a how much of it; a negative c.a means pure added light
const FS = `#version 300 es
precision mediump float; in vec2 v; in vec4 C; in vec4 H; uniform sampler2D t; out vec4 o;
void main(){ vec4 s=texture(t,v); float a=abs(C.a); s.rgb=s.rgb*C.rgb; s.rgb=mix(s.rgb,H.rgb*s.a,H.a); s*=a; if(C.a<0.) s.a=0.; o=s; }`;
const QVS = `#version 300 es
layout(location=0) in vec2 p; out vec2 v; void main(){ v=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;
const SKY = `#version 300 es
precision highp float; in vec2 v; uniform sampler2D a,b; uniform vec4 k; uniform vec4 w; uniform vec2 fit; out vec4 o;
float n(vec2 p){ return sin(p.x*1.7+sin(p.y*2.3))*sin(p.y*1.9+sin(p.x*1.3)); }
vec3 sky(sampler2D s, vec2 u, float live){
  float T=k.x; vec2 q=u+vec2(n(u*5.+vec2(T*.11,T*.07)),n(u*6.+vec2(-T*.09,T*.12)))*.0055*live;
  q.x=abs(mod(q.x,2.)-1.); q.y=1.-clamp(q.y,0.002,.998); vec3 c=texture(s,q).rgb;
  float l=max(c.r,max(c.g,c.b)); float tw=.5+.5*sin(T*2.1+q.x*61.+sin(q.y*47.+T*.6)*3.);
  return c+c*smoothstep(.72,1.,l)*(.12+.2*tw); }
void main(){ vec2 u=(v-.5)*fit+.5; u.x+=k.y; u.y+=k.w;
  vec3 c=sky(a,u,w.x); if(k.z>0.){ float r=distance((v-vec2(.35,.5))*vec2(1.6,1.),vec2(0)); float m=smoothstep(0.,.18,k.z*1.9-r); c=mix(c,sky(b,u,w.y),m); c+=vec3(1.,.9,1.)*(1.-abs(m*2.-1.))*.5; }
  o=vec4(c*w.z,1.); }`;
const DOWN = `#version 300 es
precision mediump float; in vec2 v; uniform sampler2D t; uniform vec3 d; out vec4 o;
void main(){ vec3 c=(texture(t,v+d.xy*vec2(-1,-1)).rgb+texture(t,v+d.xy*vec2(1,-1)).rgb+texture(t,v+d.xy*vec2(-1,1)).rgb+texture(t,v+d.xy).rgb)*.25;
 if(d.z>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(d.z,1.,l); } o=vec4(c,1.); }`;
const UP = `#version 300 es
precision mediump float; in vec2 v; uniform sampler2D t; uniform vec3 d; out vec4 o;
void main(){ vec2 e=d.xy; vec3 c=texture(t,v).rgb*4.+(texture(t,v+vec2(e.x,0)).rgb+texture(t,v-vec2(e.x,0)).rgb+texture(t,v+vec2(0,e.y)).rgb+texture(t,v-vec2(0,e.y)).rgb)*2.+texture(t,v+e).rgb+texture(t,v-e).rgb+texture(t,v+vec2(e.x,-e.y)).rgb+texture(t,v-vec2(e.x,-e.y)).rgb; o=vec4(c/16.*d.z,1.); }`;
const LENS = `#version 300 es
precision highp float; in vec2 v; uniform sampler2D s,g; uniform vec4 A,B,D,E; uniform vec2 sun; out vec4 o;
vec3 hue(vec3 c,float a){ vec3 k=vec3(.57735); float s=sin(a),q=cos(a); return c*q+cross(k,c)*s+k*dot(k,c)*(1.-q); }
// A: time, flash, tunnel, hue   B: flip, water, night, grey   D: hero x, hero y, night radius, zoom   E: flash colour, glow
void main(){ vec2 u=v; if(B.x>0.) u.x=mix(u.x,1.-u.x,step(.5,B.x)); u=(u-.5)/D.w+.5;
 u+=B.y*.004*vec2(sin(u.y*17.+A.x*1.7),cos(u.x*13.+A.x*1.3));
 vec2 r=u-.5; float R=dot(r,r); vec3 c; float ab=.0012+A.z*.010*R*4.;
 c.r=texture(s,u+r*ab).r; c.g=texture(s,u).g; c.b=texture(s,u-r*ab).b;
 if(A.z>.02){ vec3 z=vec3(0); for(int i=1;i<7;i++) z+=texture(s,u-r*float(i)*.018*A.z).rgb; c=mix(c,z/6.,smoothstep(.02,.34,R)*A.z*.85); }
 vec3 b=texture(g,u).rgb; vec3 ray=vec3(0); vec2 q=u,st=(sun-u)*.11; float f=1.; for(int i=0;i<8;i++){ q+=st; ray+=texture(g,q).rgb*f; f*=.84; }
 b=b*E.w+ray*.05*E.w; c=clamp(c,0.,1.); c=1.-(1.-c)*(1.-min(b,vec3(.9))); c=mix(c,vec3(dot(c,vec3(.3,.55,.15))),B.w);
 if(A.w!=0.) c=hue(c,A.w);
 if(B.z>0.){ float d=distance((u-D.xy)*vec2(D.z,1.),vec2(0)); float L=exp(-d*d*9.)+.12*exp(-d*3.); c=mix(c,(c-b*.5)*clamp(L*1.15,.0,.95)+vec3(.012,.008,.035),B.z); c=max(c,0.); }
 c=clamp(c,0.,1.); c=c*(1.-.42*smoothstep(.12,.62,R)); c=mix(c,E.rgb,A.y); c=mix(c,c*c*(3.-2.*c),.22); 
 c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.; o=vec4(c,1.); }`;

export class Engine {
  constructor(cv) {
    this.cv = cv; const gl = this.gl = cv.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!gl) throw new Error('no webgl2');
    this.quality = 1; const mk = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a] = gl.getUniformLocation(p, a); } return { p, u }; };
    this.P = { s: mk(VS, FS), sky: mk(QVS, SKY), d: mk(QVS, DOWN), up: mk(QVS, UP), l: mk(QVS, LENS) };
    this.max = 6000; this.f = new Float32Array(this.max * 4 * 12); this.n = 0; this.tex = null; this.calls = 0;
    this.va = gl.createVertexArray(); gl.bindVertexArray(this.va); this.vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.vb); gl.bufferData(gl.ARRAY_BUFFER, this.f.byteLength, gl.DYNAMIC_DRAW);
    [[2, 0], [2, 2], [4, 4], [4, 8]].forEach(([s, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, s, gl.FLOAT, false, 48, o * 4); });
    const ix = new Uint16Array(this.max * 6); for (let i = 0, j = 0; i < this.max; i++) { const a = i * 4; ix[j++] = a; ix[j++] = a + 1; ix[j++] = a + 2; ix[j++] = a + 2; ix[j++] = a + 1; ix[j++] = a + 3; } gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW);
    this.qa = gl.createVertexArray(); gl.bindVertexArray(this.qa); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); this.fb = []; this.resize();
  }
  resize() {
    const gl = this.gl, dpr = Math.min(window.devicePixelRatio || 1, 2), w = this.cw = Math.max(2, innerWidth), h = this.ch = Math.max(2, innerHeight);
    let s = dpr * this.quality; const cap = 2.3e6; if (w * h * s * s > cap) s = Math.sqrt(cap / (w * h));
    this.W = this.cv.width = Math.round(w * s) | 0; this.H = this.cv.height = Math.round(h * s) | 0; this.cv.style.width = w + 'px'; this.cv.style.height = h + 'px';
    for (const f of this.fb) { gl.deleteFramebuffer(f.f); gl.deleteTexture(f.t); } this.fb = []; let a = this.W, b = this.H;
    for (let i = 0; i < 6; i++) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, a, b, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); this.par(gl.LINEAR, gl.CLAMP_TO_EDGE); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); this.fb.push({ f, t, w: a, h: b }); a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); }
    const asp = w / h; this.VH = asp >= 1.25 ? 1000 : 1250 / asp; this.VW = this.VH * asp;
  }
  par(f, wr) { const gl = this.gl; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wr); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wr); }
  texture(img, mip = true) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); this.par(mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.CLAMP_TO_EDGE); if (mip) gl.generateMipmap(gl.TEXTURE_2D); return { t, w: img.width, h: img.height }; }
  free(t) { if (t) this.gl.deleteTexture(t.t); }
  begin(cx, cy) { this.cx = cx; this.cy = cy; this.calls = 0; const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb[0].f); gl.viewport(0, 0, this.W, this.H); gl.disable(gl.BLEND); }
  sky(a, b, mix, T, sx, sy, la, lb, lum) {
    const gl = this.gl, { p, u } = this.P.sky; gl.useProgram(p); gl.bindVertexArray(this.qa); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, (b || a).t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a.t); gl.uniform1i(u.a, 0); gl.uniform1i(u.b, 1);
    const asp = this.W / this.H, ia = a.w / a.h, z = .9, fx = asp > ia ? z : z * asp / ia, fy = asp > ia ? z * ia / asp : z; gl.uniform2f(u.fit, fx, fy); gl.uniform4f(u.k, T, sx, mix, sy * (1 - fy) * .5); gl.uniform4f(u.w, la, lb, lum, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }
  flush() { if (!this.n) return; const gl = this.gl, { p, u } = this.P.s; gl.useProgram(p); gl.bindVertexArray(this.va); gl.bindBuffer(gl.ARRAY_BUFFER, this.vb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.f, 0, this.n * 48); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex.t); gl.uniform1i(u.t, 0); gl.uniform4f(u.cam, this.cx, this.cy, 2 / this.VW, 2 / this.VH); gl.drawElements(gl.TRIANGLES, this.n * 6, gl.UNSIGNED_SHORT, 0); this.n = 0; this.calls++; }
  // one quad from four corners: bottom left, bottom right, top left, top right
  quad(t, x, y, uv, c, h) { if (this.tex !== t || this.n >= this.max) { this.flush(); this.tex = t; } let o = this.n++ * 48; const f = this.f; for (let i = 0; i < 4; i++) { f[o++] = x[i]; f[o++] = y[i]; f[o++] = uv[i * 2]; f[o++] = uv[i * 2 + 1]; f[o++] = c[0]; f[o++] = c[1]; f[o++] = c[2]; f[o++] = c[3]; f[o++] = h[0]; f[o++] = h[1]; f[o++] = h[2]; f[o++] = h[3]; } }
  // sprite: r is [x,y,w,h] in the sheet, drawn with its anchor (ax,ay from the lower left) at x,y
  spr(t, r, x, y, s, o = {}) {
    const w = r[2] * s * (o.sx || 1), h = r[3] * s * (o.sy || 1), ax = o.ax ?? .5, ay = o.ay ?? .5, a = o.rot || 0, k = o.skew || 0, c = Math.cos(a), q = Math.sin(a), X = this._x ||= [0, 0, 0, 0], Y = this._y ||= [0, 0, 0, 0];
    for (let i = 0; i < 4; i++) { const px = ((i & 1) - ax) * w + (i >> 1 ? k * h : 0), py = ((i >> 1) - ay) * h; X[i] = x + px * c - py * q; Y[i] = y + px * q + py * c; }
    let u0 = r[0] / t.w, u1 = (r[0] + r[2]) / t.w; if (o.flip) [u0, u1] = [u1, u0]; const v0 = (r[1] + r[3]) / t.h, v1 = r[1] / t.h, U = this._u ||= []; U[0] = u0; U[1] = v0; U[2] = u1; U[3] = v0; U[4] = u0; U[5] = v1; U[6] = u1; U[7] = v1;
    this.quad(t, X, Y, U, o.c || WHITE, o.h || NOHAZE);
  }
  end(o) {
    this.flush(); const gl = this.gl, F = this.fb, pass = (pr, src, dst, x, y, z) => { gl.bindFramebuffer(gl.FRAMEBUFFER, dst.f); gl.viewport(0, 0, dst.w, dst.h); gl.useProgram(pr.p); gl.bindTexture(gl.TEXTURE_2D, src.t); gl.uniform1i(pr.u.t, 0); gl.uniform3f(pr.u.d, x, y, z); gl.drawArrays(gl.TRIANGLES, 0, 3); };
    gl.bindVertexArray(this.qa); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.BLEND); for (let i = 0; i < 5; i++) pass(this.P.d, F[i], F[i + 1], .5 / F[i].w, .5 / F[i].h, i === 0 ? .74 : 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (let i = 5; i > 1; i--) pass(this.P.up, F[i], F[i - 1], 1 / F[i].w, 1 / F[i].h, .7); gl.disable(gl.BLEND);
    const { p, u } = this.P.l; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.W, this.H); gl.useProgram(p); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, F[1].t); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, F[0].t); gl.uniform1i(u.s, 0); gl.uniform1i(u.g, 1);
    gl.uniform4f(u.A, o.t % 1000, o.flash, o.tunnel, o.hue); gl.uniform4f(u.B, o.flip, o.water, o.night, o.grey); gl.uniform4f(u.D, .5 + (o.hx - this.cx) / this.VW, .5 + (o.hy - this.cy) / this.VH, this.W / this.H, o.zoom); gl.uniform4f(u.E, o.fc[0], o.fc[1], o.fc[2], o.glow); gl.uniform2f(u.sun, o.sun[0], o.sun[1]); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
const WHITE = [1, 1, 1, 1], NOHAZE = [0, 0, 0, 0];

// small shapes of light painted once: everything that sparkles uses them
export function lights(E) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'), R = {};
  const cell = (n, i, f) => { const x = i % 4 * 256, y = (i >> 2) * 256; g.save(); g.beginPath(); g.rect(x + 2, y + 2, 252, 252); g.clip(); g.translate(x + 128, y + 128); f(); g.restore(); R[n] = [x + 3, y + 3, 250, 250]; };
  const rad = (r, st) => { const q = g.createRadialGradient(0, 0, 0, 0, 0, r); st.forEach(([p, a]) => q.addColorStop(p, `rgba(255,255,255,${a})`)); g.fillStyle = q; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); };
  cell('glow', 0, () => rad(122, [[0, 1], [.15, .62], [.4, .2], [.7, .05], [1, 0]]));
  cell('star', 1, () => { rad(60, [[0, 1], [.2, .5], [1, 0]]); for (let k = 0; k < 4; k++) { g.save(); g.rotate(k * Math.PI / 2); const q = g.createLinearGradient(0, 0, 120, 0); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.beginPath(); g.moveTo(0, -9); g.quadraticCurveTo(20, -2, 120, 0); g.quadraticCurveTo(20, 2, 0, 9); g.fill(); g.restore(); } });
  cell('ring', 2, () => { const q = g.createRadialGradient(0, 0, 70, 0, 0, 122); [[0, 0], [.55, .15], [.8, .95], [.88, .5], [1, 0]].forEach(([p, a]) => q.addColorStop(p, `rgba(255,255,255,${a})`)); g.fillStyle = q; g.fillRect(-128, -128, 256, 256); });
  cell('petal', 3, () => { const q = g.createLinearGradient(0, -90, 0, 90); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,.55)'); g.fillStyle = q; g.beginPath(); g.moveTo(0, 96); g.bezierCurveTo(-90, 30, -62, -92, -8, -88); g.lineTo(0, -70); g.lineTo(8, -88); g.bezierCurveTo(62, -92, 90, 30, 0, 96); g.fill(); });
  cell('beam', 4, () => { for (let i = -125; i < 125; i++) { const a = Math.exp(-i * i / 900); const q = g.createLinearGradient(0, -128, 0, 128); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(.12, `rgba(255,255,255,${a})`); q.addColorStop(.88, `rgba(255,255,255,${a})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(i, -128, 1, 256); } });
  cell('bubble', 5, () => { const q = g.createRadialGradient(-20, -20, 20, 0, 0, 110); [[0, .02], [.7, .06], [.92, .55], [1, 0]].forEach(([p, a]) => q.addColorStop(p, `rgba(255,255,255,${a})`)); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 112, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.ellipse(-42, -48, 22, 12, -.7, 0, 7); g.fill(); });
  cell('shard', 6, () => { const q = g.createLinearGradient(-30, -100, 40, 100); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.5, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,.95)'); g.fillStyle = q; g.beginPath(); g.moveTo(-8, -112); g.lineTo(40, 20); g.lineTo(6, 112); g.lineTo(-36, 34); g.fill(); g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.moveTo(-8, -112); g.lineTo(6, 112); g.lineTo(-36, 34); g.fill(); });
  cell('mist', 7, () => { for (let i = 0; i < 26; i++) { g.save(); const a = i * 2.4, r = 9 * Math.sqrt(i); g.translate(Math.cos(a) * r, Math.sin(a) * r * .6); rad(58 + (i % 5) * 8, [[0, .13], [.5, .07], [1, 0]]); g.restore(); } });
  const t = E.texture(c); t.R = R; return t;
}
