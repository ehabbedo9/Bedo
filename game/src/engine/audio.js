import { Voice } from './voice.js'; import { Score } from './score.js';
// Weather, places and small sounds are made here; the voices and the score are recordings (voice.js, score.js).
const rnd = (a, b) => a + Math.random() * (b - a);
export class Audio {
  constructor(base = './assets/') { this.beds = {}; this.on = true; this.vox = new Voice(base); this.score = new Score(base); this.ready = Promise.all([this.vox.load(), this.score.load()]); }
  // Browsers only allow sound after a touch.
  start() {
    if (this.c) { this.c.resume(); return; } const c = (this.c = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'playback' })), g = (k, to) => { const x = c.createGain(); x.gain.value = k; x.connect(to); return x; };
    this.comp = c.createDynamicsCompressor(); this.comp.threshold.value = -16; this.comp.ratio.value = 4; this.comp.connect(c.destination); this.master = g(this.on ? 0.9 : 0, this.comp); // the score has its own way out: its quiet and its greatness are its own, and only the last peaks are held
    const lim = c.createDynamicsCompressor(); lim.threshold.value = -3; lim.knee.value = 2; lim.ratio.value = 20; lim.attack.value = 0.003; lim.release.value = 0.25; lim.connect(c.destination); this.tape = g(this.on ? 1.1 : 0, lim); this.world = g(0.9, this.master); this.sfx = g(0.8, this.master); this.muffle = c.createBiquadFilter(); this.muffle.type = 'lowpass'; this.muffle.frequency.value = 18000; this.world.disconnect(); this.world.connect(this.muffle); this.muffle.connect(this.master);
    const n = c.sampleRate * 3, b = (this.noise = c.createBuffer(1, n, c.sampleRate)), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; const br = (this.brown = c.createBuffer(1, n, c.sampleRate)), e = br.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = (l + 0.02 * d[i]) / 1.02; e[i] = l * 3.4; }
    const L = c.sampleRate * 3.2, ir = c.createBuffer(2, L, c.sampleRate); for (let k = 0; k < 2; k++) { const x = ir.getChannelData(k); let lp = 0; for (let i = 0; i < L; i++) { const t = i / L; lp += (Math.random() * 2 - 1 - lp) * (0.55 - 0.45 * t); x[i] = lp * Math.pow(1 - t, 2.6); } } this.rev = c.createConvolver(); this.rev.buffer = ir; this.wet = g(0.5, this.master); this.rev.connect(this.wet); this.vox.attach(c, this.master, this.rev); this.score.attach(c, this.tape, this.rev); this.ready.then(() => { this.score.begin(); this.vox.warm(); });
    if (this.want) this.mix(this.want); this.loop(); // the first touch comes after the menu has already asked for its place
  }
  mute(m) { this.on = !m; if (this.c) { this.master.gain.setTargetAtTime(m ? 0 : 0.9, this.c.currentTime, 0.1); this.tape.gain.setTargetAtTime(m ? 0 : 1.1, this.c.currentTime, 0.1); } }
  pause(p) { if (!this.c) return; p ? this.c.suspend() : this.c.resume(); this.score.pause(p); }
  // ---------- places ----------
  src(buf, { f = 800, q = 0.6, type = 'bandpass', k = 0 } = {}) { const c = this.c, s = c.createBufferSource(); s.buffer = buf; s.loop = true; s.loopStart = Math.random(); s.playbackRate.value = rnd(0.94, 1.06); const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = k; s.connect(fl).connect(g).connect(this.world); s.start(0, Math.random() * 2); return { s, fl, g }; }
  lfo(p, f, d) { const o = this.c.createOscillator(), g = this.c.createGain(); o.frequency.value = f; g.gain.value = d; o.connect(g).connect(p); o.start(); return o; }
  make(n) {
    const N = this.noise, B = this.brown, out = { p: [], k: [], ev: null };
    const add = (buf, o, k, ...l) => { const x = this.src(buf, o); out.p.push(x); out.k.push(k); for (const [f, d, t] of l) x.o = [...(x.o ?? []), this.lfo(t === 'f' ? x.fl.frequency : x.g.gain, f, d)]; return x; };
    if (n === 'wind') { add(N, { f: 420, q: 0.8 }, 0.1, [0.09, 160, 'f'], [0.13, 0.04]); add(B, { f: 260, type: 'lowpass' }, 0.22, [0.07, 0.08]); }
    if (n === 'gale') { add(N, { f: 520, q: 1.6 }, 0.3, [0.17, 260, 'f'], [0.23, 0.12]); add(N, { f: 1300, q: 3 }, 0.07, [0.29, 420, 'f'], [0.31, 0.05]); add(B, { f: 300, type: 'lowpass' }, 0.6, [0.11, 0.2]); }
    if (n === 'waves') { add(B, { f: 700, type: 'lowpass' }, 0.6, [0.21, 0.3], [0.21, 300, 'f']); add(N, { f: 1700, q: 0.5 }, 0.08, [0.27, 0.07]); out.ev = [1.2, 3, () => this.slap()]; }
    if (n === 'rain') { add(N, { f: 5200, q: 0.4 }, 0.12, [0.1, 0.03]); add(N, { f: 1500, q: 0.5 }, 0.05); }
    if (n === 'water') { add(N, { f: 900, q: 0.7 }, 0.035, [0.31, 0.02], [0.4, 260, 'f']); add(B, { f: 500, type: 'lowpass' }, 0.13, [0.24, 0.06]); out.ev = [0.5, 1.9, () => this.drip(0.05)]; }
    if (n === 'fire') { add(B, { f: 340, type: 'lowpass' }, 0.2, [3.1, 0.05]); add(N, { f: 2600, q: 0.5 }, 0.012, [2.3, 0.008]); out.ev = [0.05, 0.42, () => this.crack()]; }
    if (n === 'night') { add(B, { f: 220, type: 'lowpass' }, 0.1, [0.06, 0.04]); out.ev = [0.5, 1.1, () => this.cricket()]; }
    if (n === 'crowd') { for (const [f, r] of [[320, 1.7], [540, 2.3], [860, 3.1]]) add(N, { f, q: 3.2 }, 0.075, [r, 0.05], [r * 0.37, f * 0.22, 'f'], [r * 0.61, 0.03]); }
    if (n === 'birds') { out.ev = [0.5, 2.6, () => this.bird()]; } if (n === 'sheep') { out.ev = [5, 11, () => this.bleat()]; } if (n === 'room') { add(B, { f: 160, type: 'lowpass' }, 0.16); }
    return out;
  }
  // beds({wind:1, fire:.5}) crossfades to that mix.
  mix(want, s = 2.5) {
    this.want = want; if (!this.c) return; const t = this.c.currentTime;
    for (const [n, k] of Object.entries(want)) { const b = (this.beds[n] ??= this.make(n)); b.lvl = k; b.p.forEach((x, i) => x.g.gain.setTargetAtTime(b.k[i] * k, t, s / 3)); if (b.ev) b.next ??= t + rnd(...b.ev); }
    for (const [n, b] of Object.entries(this.beds)) if (!(want[n] > 0)) { b.lvl = 0; b.p.forEach((x) => { x.g.gain.setTargetAtTime(0, t, s / 4); x.s.stop(t + s * 2); x.o?.forEach((o) => o.stop(t + s * 2)); }); delete this.beds[n]; }
  }
  // Closed eyes: the world comes nearer to the ear.
  inner(k) { if (this.c) { this.muffle.frequency.setTargetAtTime(k ? 2600 : 18000, this.c.currentTime, 0.18); this.wet.gain.setTargetAtTime(k ? 0.75 : 0.5, this.c.currentTime, 0.3); } }
  // ---------- single sounds ----------
  env(k, a, d, to, t = this.c.currentTime) { const g = this.c.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, k), t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d); g.connect(to); return g; }
  tone(f, k, a, d, { type = 'sine', to = this.sfx, t = this.c.currentTime, slide } = {}) { const o = this.c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); if (slide) o.frequency.exponentialRampToValueAtTime(slide, t + a + d); const g = this.env(k, a, d, to, t); o.connect(g); o.start(t); o.stop(t + a + d + 0.05); return g; }
  burst(f, k, a, d, { q = 1, type = 'bandpass', to = this.sfx, t = this.c.currentTime, slide } = {}) { const s = this.c.createBufferSource(); s.buffer = this.noise; const fl = this.c.createBiquadFilter(); fl.type = type; fl.Q.value = q; fl.frequency.setValueAtTime(f, t); if (slide) fl.frequency.exponentialRampToValueAtTime(slide, t + a + d); s.connect(fl).connect(this.env(k, a, d, to, t)); s.start(t, Math.random() * 2, a + d + 0.1); }
  crack() { this.burst(rnd(1400, 4200), rnd(0.02, 0.12) * (this.beds.fire?.lvl ?? 1), 0.002, rnd(0.02, 0.07), { q: 2, to: this.world }); } cricket() { const f = rnd(4100, 4500), t = this.c.currentTime, k = 0.012 * (this.beds.night?.lvl ?? 1); for (let i = 0; i < 4; i++) this.tone(f, k, 0.006, 0.035, { to: this.world, t: t + i * 0.055 }); }
  drip(k = 0.08) { const f = rnd(500, 1300); this.tone(f, k * rnd(0.4, 1), 0.004, 0.09, { slide: f * 1.7, to: this.world }); } slap() { this.burst(rnd(500, 900), 0.28 * (this.beds.waves?.lvl ?? 1), 0.05, 0.6, { q: 0.6, to: this.world, slide: 220 }); }
  bird() { const t = this.c.currentTime, f = rnd(2400, 3900), n = 2 + (Math.random() * 4) | 0; for (let i = 0; i < n; i++) this.tone(f * rnd(0.9, 1.12), 0.022 * (this.beds.birds?.lvl ?? 1), 0.012, rnd(0.05, 0.12), { t: t + i * rnd(0.09, 0.17), slide: f * rnd(0.8, 1.35), to: this.world }); }
  bleat() { const t = this.c.currentTime, f = rnd(300, 390), o = this.c.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f, t); o.frequency.linearRampToValueAtTime(f * 0.82, t + 0.7); const l = this.c.createOscillator(), lg = this.c.createGain(); l.frequency.value = 8.5; lg.gain.value = f * 0.06; l.connect(lg).connect(o.frequency); const fl = this.c.createBiquadFilter(); fl.type = 'bandpass'; fl.frequency.value = 900; fl.Q.value = 1.2; o.connect(fl).connect(this.env(0.045 * (this.beds.sheep?.lvl ?? 1), 0.06, 0.65, this.world, t)); o.start(t); l.start(t); o.stop(t + 0.8); l.stop(t + 0.8); }
  thunder(k = 1) { if (!this.c) return; const t = this.c.currentTime; this.burst(1800, 0.35 * k, 0.01, 0.35, { q: 0.4, t, to: this.world, slide: 300 }); for (let i = 0; i < 5; i++) this.burst(rnd(60, 160), 0.9 * k, 0.06, rnd(0.8, 2.2), { type: 'lowpass', t: t + 0.08 + i * rnd(0.12, 0.35), to: this.world }); }
  tick() { if (!this.c) return; this.tone(70, 0.34, 0.006, 0.16, { slide: 44 }); this.burst(1900, 0.03, 0.002, 0.03, { q: 4 }); } lid() { if (!this.c) return; this.inner(1); this.burst(420, 0.07, 0.03, 0.16, { type: 'lowpass' }); } open() { if (!this.c) return; this.inner(0); this.burst(900, 0.035, 0.08, 0.3, { type: 'lowpass' }); }
  chime() { if (!this.c) return; for (const [f, d] of [[587, 0], [880, 0.07]]) { const g = this.tone(f, 0.06, 0.006, 1.1, { t: this.c.currentTime + d }); g.connect(this.rev); } }
  step(k = 0.12) { if (this.c) this.burst(rnd(260, 420), k, 0.012, 0.09, { type: 'lowpass', to: this.world }); } splash(k = 0.5) { if (!this.c) return; this.burst(1500, 0.4 * k, 0.04, 0.7, { q: 0.5, to: this.world, slide: 500 }); for (let i = 0; i < 9; i++) setTimeout(() => this.drip(0.1 * k), 160 + i * rnd(40, 110)); }
  stone() { if (!this.c) return; this.burst(110, 0.9, 0.5, 2.8, { type: 'lowpass', to: this.world }); this.burst(480, 0.12, 0.4, 2.4, { q: 1.4, to: this.world }); } quake() { if (!this.c) return; const t = this.c.currentTime; for (let i = 0; i < 9; i++) this.burst(rnd(45, 110), 1.1, 0.12, 0.8, { type: 'lowpass', t: t + i * 0.32, to: this.world }); }
  hammer(k = 0.12) { if (!this.c) return; const g = this.tone(210, k, 0.002, 0.22, { slide: 160, to: this.world }); g.connect(this.rev); }
  bread() { if (this.c) for (let i = 0; i < 7; i++) this.burst(rnd(700, 2600), 0.09, 0.003, 0.04, { t: this.c.currentTime + i * rnd(0.02, 0.05), q: 1.5 }); } pour(s = 1.6) { if (!this.c) return; this.burst(1100, 0.12, 0.2, s, { q: 1.2, slide: 1900 }); for (let i = 0; i < s * 9; i++) setTimeout(() => this.drip(0.07), i * 100); }
  // A cock, some courtyards away: four cries on one breath, rough, falling at the end.
  rooster() {
    if (!this.c) return; const c = this.c, t0 = c.currentTime + 0.05, out = c.createGain(), lp = c.createBiquadFilter(); out.gain.value = 0.16; lp.type = 'lowpass'; lp.frequency.value = 2600; out.connect(lp); lp.connect(this.world); lp.connect(this.rev);
    for (const [at, dur, a, b, e] of [[0, 0.16, 430, 620, 560], [0.22, 0.14, 560, 700, 640], [0.42, 0.24, 620, 860, 800], [0.72, 1.05, 760, 900, 410]]) { const t = t0 + at, g = c.createGain(); g.connect(out); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(1, t + 0.035); g.gain.setValueAtTime(0.9, t + dur * 0.6); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(a, t); o.frequency.linearRampToValueAtTime(b, t + dur * 0.35); o.frequency.linearRampToValueAtTime(e, t + dur); const r = c.createOscillator(), rg = c.createGain(); r.type = 'square'; r.frequency.value = 62; rg.gain.value = 26; r.connect(rg).connect(o.frequency); for (const [f, q, k] of [[1150, 4, 0.9], [2100, 5, 0.7], [3000, 6, 0.25]]) { const x = c.createBiquadFilter(), y = c.createGain(); x.type = 'bandpass'; x.frequency.value = f; x.Q.value = q; y.gain.value = k; o.connect(x).connect(y).connect(g); } o.start(t); r.start(t); o.stop(t + dur + 0.05); r.stop(t + dur + 0.05); }
  }
  // ---------- voice ----------
  // Returns the running line, or null when these words were not recorded or the voices are switched off.
  say(text, o) { const h = this.vox.speak(text, o); if (h) this.score.duck(0.5); return h; }
  hush() { this.vox.stop(); this.score.duck(1); }
  // ---------- music ----------
  play(name, s = 5, o) { this.score.play(name === 'silence' ? null : name, s, o); }
  swell(sec, s) { if (this.c) this.score.swell(sec, s); }
  soon(...names) { this.score.ready(...names); }
  sting(n, k) { if (this.c) this.score.sting(n, k); }
  loop() { // one timer drives the weather's own events
    setInterval(() => { const c = this.c; if (c.state !== 'running') return; const t = c.currentTime; for (const b of Object.values(this.beds)) if (b.ev && b.lvl > 0 && t > b.next) { b.ev[2](); b.next = t + rnd(b.ev[0], b.ev[1]); } }, 60); }
}
