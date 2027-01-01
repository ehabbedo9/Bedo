// sound.js: six versions of one song on one beat grid, and small sounds tuned to whichever one is playing
const SR_PRE = .25, BEAT = 60 / 124, LOOP = 128 * BEAT, KEY = [61, 63, 65, 58, 56, 60], PENTA = [0, 2, 4, 7, 9];
export const beatLen = BEAT;
export class Sound {
  constructor() { this.raw = []; this.buf = []; this.w = 0; this.t0 = 0; this.on = true; try { this.on = localStorage.getItem('dream.sound') !== '0'; } catch { } }
  fetch(i) { return this.raw[i] ||= fetch(`music/w${i + 1}.mp3`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status)).catch(() => null); }
  start() {
    if (this.c) { if (this.c.state !== 'running') this.c.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const c = this.c = new A({ latencyHint: 'interactive' }); c.resume();
    this.out = c.createGain(); this.out.gain.value = this.on ? 1 : 0; const k = c.createDynamicsCompressor(); k.threshold.value = -9; k.ratio.value = 5; k.attack.value = .004; k.release.value = .18; this.out.connect(k); k.connect(c.destination);
    this.mus = c.createGain(); this.mus.gain.value = .8; this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 20000; this.lp.Q.value = .5; this.mus.connect(this.lp); this.lp.connect(this.out);
    this.fx = c.createGain(); this.fx.gain.value = .5; this.fx.connect(this.out); const n = c.sampleRate * 2.2 | 0, ir = c.createBuffer(2, n, c.sampleRate); for (let h = 0; h < 2; h++) { const d = ir.getChannelData(h); let y = 0; for (let i = 0; i < n; i++) { y += ((Math.random() * 2 - 1) - y) * .45; d[i] = y * Math.pow(1 - i / n, 3); } } const cv = c.createConvolver(); cv.buffer = ir; this.wet = c.createGain(); this.wet.gain.value = .5; this.wet.connect(cv); cv.connect(this.out);
    const nb = this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), q = nb.getChannelData(0); for (let i = 0; i < q.length; i++) q[i] = Math.random() * 2 - 1;
    this.play(this.w, 0);
  }
  toggle() { this.on = !this.on; try { localStorage.setItem('dream.sound', this.on ? '1' : '0'); } catch { } if (this.c) this.out.gain.setTargetAtTime(this.on ? 1 : 0, this.c.currentTime, .03); return this.on; }
  async load(i) { if (this.buf[i] || !this.c) return this.buf[i]; const a = await this.fetch(i); if (!a) return null; if (!this.buf[i]) try { this.buf[i] = await this.c.decodeAudioData(a.slice(0)); } catch { return null; } return this.buf[i]; }
  // seconds until the next bar line that is at least `min` away
  untilBar(min) { if (!this.c || !this.cur) return min; const b = BEAT * 4, n = this.c.currentTime + min - this.t0; return Math.ceil(n / b) * b + this.t0 - this.c.currentTime; }
  async play(i, wait) { this.w = i; if (!this.c) return; const at = this.c.currentTime + wait, b = await this.load(i); if (!b || this.w !== i) return; const t = Math.max(at, this.c.currentTime + .02), s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; s.loop = true; s.loopStart = SR_PRE; s.loopEnd = SR_PRE + LOOP; s.connect(g); g.connect(this.mus); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + .03); s.start(t, SR_PRE + Math.max(0, t - at));
    if (this.cur) { this.cur.g.gain.setValueAtTime(1, t); this.cur.g.gain.linearRampToValueAtTime(0, t + .25); this.cur.s.stop(t + .3); } this.cur = { s, g }; this.t0 = t - Math.max(0, t - at); for (let k = 0; k < 6; k++) if (k !== i && k !== (i + 1) % 6) delete this.buf[k]; }
  beat() { if (!this.c || !this.cur) return 0; const p = (this.c.currentTime - this.t0) / BEAT; return p < 0 ? 0 : Math.exp(-(p % 1) * 4); }
  muffle(f, t = .15) { if (this.c) this.lp.frequency.setTargetAtTime(f, this.c.currentTime, t); }
  hush(on) { if (this.c) on ? this.c.suspend() : this.c.resume(); }
  hz(step) { const o = Math.floor(step / 5); return 440 * 2 ** ((KEY[this.w] + 12 + PENTA[((step % 5) + 5) % 5] + 12 * o - 69) / 12); }
  tone(f, o = {}) { const c = this.c; if (!c) return; const t = c.currentTime + (o.at || 0), s = c.createOscillator(), g = c.createGain(), d = o.d || .25; s.type = o.w || 'sine'; s.frequency.setValueAtTime(f, t); if (o.to) s.frequency.exponentialRampToValueAtTime(o.to, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(o.v || .2, t + (o.a || .004)); g.gain.exponentialRampToValueAtTime(.0005, t + d); s.connect(g); g.connect(this.fx); if (o.r) { const r = c.createGain(); r.gain.value = o.r; g.connect(r); r.connect(this.wet); } s.start(t); s.stop(t + d + .02); }
  air(f0, f1, d, v, q = 1, at = 0, r = .3) { const c = this.c; if (!c) return; const t = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.noise; s.loop = true; b.type = 'bandpass'; b.Q.value = q; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * .15); g.gain.exponentialRampToValueAtTime(.0005, t + d); s.connect(b); b.connect(g); g.connect(this.fx); const w = c.createGain(); w.gain.value = r; g.connect(w); w.connect(this.wet); s.start(t, Math.random()); s.stop(t + d + .02); }
  pick(n) { const f = this.hz(n % 11); this.tone(f, { d: .32, v: .13, r: .5 }); this.tone(f * 2, { d: .16, v: .05, w: 'triangle' }); }
  jump(n) { const f = this.hz(n * 2); this.tone(f * .5, { to: f, d: .2, v: .12, w: 'triangle', r: .3 }); this.air(700, 2600, .2, .1); }
  dash() { this.air(400, 5200, .36, .42, .8); this.tone(90, { to: 320, d: .3, v: .2, w: 'sawtooth' }); }
  smash(n) { this.air(7000, 1300, .42, .42, .7); this.tone(130, { to: 42, d: .25, v: .5 }); for (let i = 0; i < 4; i++) this.tone(this.hz(n % 6 + i * 2 + 3), { at: i * .028, d: .5, v: .08, w: 'triangle', r: .7 }); }
  hurt() { this.tone(220, { to: 55, d: .6, v: .4, w: 'sawtooth', r: .5 }); this.air(1800, 160, .6, .4, .7); }
  land() { this.tone(95, { to: 48, d: .1, v: .18 }); }
  orb() { for (let i = 0; i < 7; i++) this.tone(this.hz(i * 2), { at: i * .045, d: .4, v: .09, w: 'triangle', r: .7 }); }
  event() { [0, 3, 5].forEach((k, i) => this.tone(this.hz(k), { at: i * .07, d: .7, v: .1, w: 'triangle', r: .9 })); this.air(300, 3000, .5, .12); }
  rise(d) { this.air(240, 7000, d, .4, 1.2, 0, .6); this.tone(this.hz(-5), { to: this.hz(10), d, v: .1, w: 'sawtooth', a: d * .6, r: .7 }); }
  evolve() { this.tone(70, { to: 30, d: 1.2, v: .8 }); this.air(9000, 900, 2.2, .4, .4, 0, .9); [0, 2, 4, 5, 7, 9, 12].forEach((k, i) => this.tone(this.hz(k), { at: i * .05, d: 1.6, v: .09, w: 'triangle', r: 1 })); }
  choose() { [0, 4, 7].forEach((k, i) => this.tone(this.hz(k), { at: i * .05, d: .5, v: .12, w: 'triangle', r: .6 })); }
  end() { [7, 5, 4, 2, 0].forEach((k, i) => this.tone(this.hz(k), { at: i * .2, d: 1.2, v: .1, w: 'triangle', r: 1 })); }
  zap() { this.air(6000, 300, .5, .6, .5); this.tone(60, { to: 30, d: .7, v: .5, w: 'sawtooth' }); }
}
