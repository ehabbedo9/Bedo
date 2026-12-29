// The recorded lines. A line is found by the exact words on the screen; without a recording the words simply stay up for as long as they take to read.
export class Voice {
  constructor(base) { this.base = `${base}voice/`; this.book = {}; this.packs = new Map(); this.on = true; this.now = null; }
  async load() { try { this.book = await (await fetch(`${this.base}voice.json`)).json(); } catch (e) { console.warn('voice', e); } }
  // Where the voice goes: mostly dry, a little of the place around it.
  attach(ctx, out, rev) { this.c = ctx; this.out = ctx.createGain(); this.out.gain.value = 1.15; this.out.connect(out); this.wet = ctx.createGain(); this.wet.gain.value = 0.06; this.wet.connect(rev); }
  find(text) { return this.on ? this.book[text] : undefined; }
  pack(n) { if (!this.packs.has(n)) this.packs.set(n, fetch(`${this.base}${n}.mp3`).then((r) => r.arrayBuffer()).catch((e) => (this.packs.delete(n), Promise.reject(e)))); return this.packs.get(n); }
  // Bring the takes in one after another while the player is still reading the card.
  async warm() { for (const n of new Set(Object.values(this.book).map((x) => x[0]))) { try { await this.pack(n); } catch { /* asked for again when it is needed */ } } }
  // far: 0 beside the ear, 1 filling the sky. pan: -1 to 1.
  speak(text, { pan = 0, far = 0, inner = false } = {}) {
    const e = this.find(text); if (!e) return null; const [take, at, len, sec, mouth, words] = e; this.stop(); const c = this.c, h = { sec, words, k: 0, end: false };
    // Time in the line: the sound's own clock while it plays, the scene's clock otherwise.
    h.time = (k) => { h.k = h.t0 !== undefined && c.state === 'running' ? Math.max(0, c.currentTime - h.t0) : Math.max(h.k, k); return h.k; };
    h.said = () => { let n = 0; const t = h.k * 100 + 8; while (n < words.length && words[n] <= t) n++; return n; };
    h.open = () => { if (h.end || h.k > sec) return 0; const x = h.k * 25, i = Math.floor(x), a = +(mouth[i] ?? 0), b = +(mouth[i + 1] ?? 0); return (a + (b - a) * (x - i)) / 9; };
    h.stop = (s = 0.07) => { h.end = true; if (h.g) { h.g.gain.setTargetAtTime(0, c.currentTime, s); h.src.stop(c.currentTime + s * 6); h.g = null; } };
    if (c && c.state === 'running') this.pack(take).then((b) => c.decodeAudioData(b.slice(at, at + len))).then((buf) => {
      if (h.end || h.k > sec * 0.5) return; const s = (h.src = c.createBufferSource()), g = (h.g = c.createGain()), p = c.createStereoPanner(), w = c.createGain(); s.buffer = buf; g.gain.value = inner ? 0.92 : 1; p.pan.value = pan; w.gain.value = 1 + far * 9; s.connect(g).connect(p).connect(this.out); g.connect(w).connect(this.wet); if (far) g.gain.value = 0.85;
      const late = h.k > 0.25 ? h.k : 0; h.t0 = c.currentTime - late; s.start(0, late); }).catch((e2) => console.warn('voice', e2));
    return (this.now = h);
  }
  stop() { this.now?.stop(); this.now = null; }
}
