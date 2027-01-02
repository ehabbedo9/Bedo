// The recorded score. Long pieces are streamed, so they cost almost no memory, and one flows into the next.
const SILENT = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';
export class Score {
  constructor(base) { this.base = `${base}music/`; this.book = {}; this.name = null; this.pool = []; this.st = {}; this.level = 1; }
  async load() { try { this.book = await (await fetch(`${this.base}music.json`)).json(); } catch (e) { console.warn('music', e); } }
  // Bring a piece near before it is needed, so that it can enter on the very moment.
  ready(...names) { if (!this.c) { this.soon = names; return; } const free = this.pool.filter((x) => !x.going && this.c.currentTime > x.until); for (const n of names) { const f = this.book[n]?.file; if (!f || this.pool.some((x) => x.name === n)) continue; const p = free.pop(); if (!p) return; p.name = n; p.el.name0 = n; p.el.src = this.base + f; p.el.load(); } }
  // Called from the first touch: browsers let a player sound only if it was started by hand once.
  attach(ctx, out, rev) {
    this.c = ctx; this.bus = ctx.createGain(); this.bus.gain.value = this.level; this.bus.connect(out); this.sum = ctx.createGain(); this.sum.connect(this.bus); this.ear = ctx.createAnalyser(); this.ear.fftSize = 4096; this.sum.connect(this.ear); this.heard = new Float32Array(4096); this.db = -30; this.send = ctx.createGain(); this.send.gain.value = 0.18; this.send.connect(rev);
    for (let i = 0; i < 4; i++) { const el = new Audio(SILENT); el.preload = 'auto'; el.play().then(() => el.name0 === undefined && el.pause()).catch(() => {}); const g = ctx.createGain(); g.gain.value = 0; ctx.createMediaElementSource(el).connect(g).connect(this.sum); this.pool.push({ el, g, until: 0 }); }
    setInterval(() => this.watch(), 250);
  }
  begin() { for (const [n, s] of Object.entries(this.book.stings ?? {})) fetch(this.base + s.file).then((r) => r.arrayBuffer()).then((b) => this.c.decodeAudioData(b)).then((b) => (this.st[n] = b)).catch((e) => console.warn('sting', e)); if (this.name) { const n = this.name; this.name = null; this.play(n, 3); } if (this.soon) this.ready(...this.soon); }
  // A free player starts under the one that is leaving. `to`: the highest point of the piece should come that many seconds from now.
  play(name, s = 5, { from, to, again } = {}) {
    const top = this.book[name]?.peakAt; if (to !== undefined && top) from = Math.max(0, top - to); from ??= this.book[name]?.in ?? 0; // `in`: where the melody is already there, past a long quiet beginning
    if (name === this.name && !again) return; this.name = name; if (!this.c) return; const t = this.c.currentTime; if (this.cur) { this.fade(this.cur, 0, s); this.cur.until = t + s * 1.5; this.cur.going = false; this.cur = null; } const m = this.book[name]; if (!m?.file) return;
    const p = this.pool.filter((x) => !x.going).sort((a, b) => (b.name === name && t > b.until) - (a.name === name && t > a.until) || a.until - b.until)[0]; if (!p) return; p.going = true; p.m = m; p.name = name; p.el.name0 = name; const src = this.base + m.file; if (!p.el.src.endsWith(src.replace(/^\.\//, ''))) p.el.src = src; const at = () => { try { if (Math.abs(p.el.currentTime - from) > 0.6) p.el.currentTime = from; } catch { /* not loaded yet */ } }; at(); if (p.el.readyState < 1) p.el.addEventListener('loadedmetadata', at, { once: true }); p.g.gain.cancelScheduledValues(t); p.g.gain.setValueAtTime(0.0001, t); this.fade(p, 10 ** (Math.min(3, Math.max(0, -20 - (m.lufs ?? -20))) / 20), from > (m.in ?? 0) ? s : Math.min(s, 2)); // the softest pieces up to 3 dB louder, so that a phone still carries them
    p.el.play().catch((e) => console.warn('music', e.message)); this.cur = p;
  }
  fade(p, k, s) { const t = this.c.currentTime, g = p.g.gain; g.cancelScheduledValues(t); g.setTargetAtTime(k, t, Math.max(0.05, s / 3)); }
  watch() { const t = this.c.currentTime; if (this.c.state === 'running') this.listen(); for (const p of this.pool) if (!p.going && p.until && t > p.until) { p.until = 0; p.el.pause(); } const p = this.cur; if (p?.m.loop && p.el.duration && p.el.currentTime > (p.m.dur ?? p.el.duration) - 6) this.play(p.name, 6, { from: p.m.loopIn ?? 0, again: true }); }
  pause(on) { for (const p of this.pool) if (on) { p.was = !p.el.paused; p.el.pause(); } else if (p.was) p.el.play().catch(() => {}); }
  // The moment is here: let the piece that is playing arrive at its highest point in `sec` seconds. If it is about to do so anyway, leave it alone.
  swell(sec, s = 2.4) { const p = this.cur, top = p?.m.peakAt; if (!top) return; const from = Math.max(0, top - sec); if (Math.abs(p.el.currentTime - from) < 2.5) return; this.play(p.name, s, { from, again: true }); }
  // Under a voice the music steps back just as far as it must: little when it is soft, a lot when it is great.
  duck(k) { this.talk = k < 1; if (!this.bus) return; if (this.talk) this.under(0.22); else this.bus.gain.setTargetAtTime(this.level, this.c.currentTime, 1.1); }
  under(s) { this.bus.gain.setTargetAtTime(this.level * Math.min(0.62, Math.max(0.17, 10 ** ((-31 - this.db) / 20))), this.c.currentTime, s); }
  listen() { this.ear.getFloatTimeDomainData(this.heard); let e = 0; for (const x of this.heard) e += x * x; const db = 10 * Math.log10(e / 4096 + 1e-6); this.db += (db - this.db) * (db > this.db ? 0.55 : 0.25); if (this.talk) this.under(0.5); }
  sting(n, k = 1) { const b = this.st[n]; if (!b) return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; g.gain.value = k; s.connect(g).connect(this.bus); g.connect(this.send); s.start(); }
}
