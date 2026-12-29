// The recorded score. Long pieces are streamed, so they cost almost no memory, and one flows into the next.
const SILENT = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';
export class Score {
  constructor(base) { this.base = `${base}music/`; this.book = {}; this.name = null; this.pool = []; this.st = {}; this.level = 1; }
  async load() { try { this.book = await (await fetch(`${this.base}music.json`)).json(); } catch (e) { console.warn('music', e); } }
  // Called from the first touch: browsers let a player sound only if it was started by hand once.
  attach(ctx, out, rev) {
    this.c = ctx; this.bus = ctx.createGain(); this.bus.gain.value = this.level; this.bus.connect(out); this.send = ctx.createGain(); this.send.gain.value = 0.18; this.send.connect(rev);
    for (let i = 0; i < 4; i++) { const el = new Audio(SILENT); el.preload = 'auto'; el.play().then(() => el.name0 === undefined && el.pause()).catch(() => {}); const g = ctx.createGain(); g.gain.value = 0; ctx.createMediaElementSource(el).connect(g).connect(this.bus); this.pool.push({ el, g, until: 0 }); }
    setInterval(() => this.watch(), 250);
  }
  begin() { for (const [n, s] of Object.entries(this.book.stings ?? {})) fetch(this.base + s.file).then((r) => r.arrayBuffer()).then((b) => this.c.decodeAudioData(b)).then((b) => (this.st[n] = b)).catch((e) => console.warn('sting', e)); if (this.name) { const n = this.name; this.name = null; this.play(n, 3); } }
  // A free player starts under the one that is leaving.
  play(name, s = 5, { from = 0, again } = {}) {
    if (name === this.name && !again) return; this.name = name; if (!this.c) return; const t = this.c.currentTime; if (this.cur) { this.fade(this.cur, 0, s); this.cur.until = t + s * 1.5; this.cur.going = false; this.cur = null; } const m = this.book[name]; if (!m?.file) return;
    const p = this.pool.filter((x) => !x.going).sort((a, b) => a.until - b.until)[0]; if (!p) return; p.going = true; p.m = m; p.name = name; p.el.name0 = name; const src = this.base + m.file; if (!p.el.src.endsWith(src.replace(/^\.\//, ''))) p.el.src = src; try { p.el.currentTime = from; } catch { /* not loaded yet */ } p.g.gain.cancelScheduledValues(t); p.g.gain.setValueAtTime(0.0001, t); this.fade(p, 1, from ? s : Math.min(s, 2)); p.el.play().catch((e) => console.warn('music', e.message)); this.cur = p;
  }
  fade(p, k, s) { const t = this.c.currentTime, g = p.g.gain; g.cancelScheduledValues(t); g.setTargetAtTime(k, t, Math.max(0.05, s / 3)); }
  watch() { const t = this.c.currentTime; for (const p of this.pool) if (!p.going && p.until && t > p.until) { p.until = 0; p.el.pause(); } const p = this.cur; if (p?.m.loop && p.el.duration && p.el.currentTime > (p.m.dur ?? p.el.duration) - 6) this.play(p.name, 6, { from: p.m.loopIn ?? 0, again: true }); }
  pause(on) { for (const p of this.pool) if (on) { p.was = !p.el.paused; p.el.pause(); } else if (p.was) p.el.play().catch(() => {}); }
  duck(k) { if (this.bus) this.bus.gain.setTargetAtTime(this.level * k, this.c.currentTime, k < 1 ? 0.25 : 0.9); }
  sting(n, k = 1) { const b = this.st[n]; if (!b) return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; g.gain.value = k; s.connect(g).connect(this.bus); g.connect(this.send); s.start(); }
}
