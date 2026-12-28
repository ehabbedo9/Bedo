// Runs a scene as a readable script. Every await is tied to the stage clock, so a scene can be paused, skipped or fast-forwarded.
export const CUT = Symbol('cut');
const ease = (x) => x * x * (3 - 2 * x);
export class Director {
  constructor(stage, ui, audio) { Object.assign(this, { stage, ui, audio }); this.wait_ = []; this.lid = 0; this.want = false; this.t = 0; this.closedFor = 0; this.openFor = 0; this.beat = 0; this.beatOn = 0; this.said = 0; this.speed = 1; this.log = []; }
  // ---------- clock ----------
  update(dt) {
    this.t += dt; const closing = this.want || this.shut; this.lid += ((closing ? 1 : 0) - this.lid) * Math.min(1, dt * (closing ? 22 : 9)); if (closing && this.lid > 0.985) this.lid = 1; if (!closing && this.lid < 0.004) this.lid = 0;
    if (this.lid > 0.97) { this.closedFor += dt; this.openFor = 0; } else { this.openFor += dt; if (this.lid < 0.5) this.closedFor = 0; }
    if (this.stage.near && !this.held) { this.idleSay = (this.idleSay ?? 0) + dt; if (this.idleSay > 1.5) this.stage.attend(null); }
    const u = this.stage.film.u; u.lid.value = Math.max(this.lid, this.drowse ?? 0);
    this.beatOn += ((this.beating ? 1 : 0) - this.beatOn) * Math.min(1, dt * 4); if (this.beating) { this.beat += dt; if (this.beat > 1.15) { this.beat = 0; this.audio.tick(); this.ui.pulse(); } } this.ui.metronome(this.beatOn, this.beat / 1.15);
    for (const x of [...this.wait_]) { let ok; try { ok = x.test(dt); } catch (e) { x.no(e); ok = false; this.wait_.splice(this.wait_.indexOf(x), 1); } if (ok) { const i = this.wait_.indexOf(x); if (i >= 0) this.wait_.splice(i, 1); x.ok(); } }
  }
  until(test, max = 1e9) { let t = 0; return new Promise((ok, no) => this.wait_.push({ test: (dt) => (t += dt) >= max || test(dt), ok, no })); }
  wait(s) { return this.until(() => false, s); }
  tween(s, fn, e = ease) { let t = 0; fn(0); return this.until((dt) => { t = Math.min(1, t + dt / s); fn(e(t)); return t >= 1; }); }
  cancel() { for (const x of this.wait_.splice(0)) x.no(CUT); this.ui.reset(); this.beating = false; this.shut = false; this.want = false; this.drowse = 0; this.holding = null; }
  eyes(closed) { if (closed && !this.want) this.pressed = true; this.want = closed; }
  // ---------- words ----------
  // who: {n:'name', h:Human, gold:true for Gospel words}. The line stays for as long as it takes to read it.
  read(text) { const n = text.replace(/[\u064B-\u0652\u0670]/g, '').length; return Math.max(1.9, 1.05 + n * 0.066) * (this.pace ?? 1); }
  async say(who, text, { sec, look = true, hush, ref } = {}) {
    const t = sec ?? this.read(text); this.log.push([who?.n ?? '', text]); this.ui.line(who?.n ?? '', text, { gold: who?.gold, ref }); if (who?.h) { who.h.say(t * 0.82); if (look && !who.quiet) { this.stage.focus(who.h); this.stage.attend(who.h, who.zoom); } this.idleSay = 0; } if (!hush) this.audio.voice(who?.voice, t * 0.82, text);
    let k = 0; this.skipLine = false; await this.until((dt) => (this.idleSay = 0, k += dt) >= t || (this.skipLine && k > 0.45)); this.ui.line(null); this.audio.hush(); await this.wait(0.22);
  }
  async think(text, o) { return this.say({ n: '', inner: true }, text, { hush: true, look: false, ...o }); }
  // ---------- eyes ----------
  // The pulse is on screen: the next blink moves time forward. Optional lines reward keeping the eyes open.
  async blink(during, { hint, lines = [], min = 0.35, max = 1e9 } = {}) {
    this.pressed = false; this.beating = true; this.beat = 1; this.ui.eye('blink', hint); let done = false; const talk = (async () => { for (const l of lines) { await this.wait(l.after ?? 1.2); if (done) return; if (typeof l === 'function') await l(); else await this.say(l.who, l.text, l); if (done) return; } })().catch((e) => { if (e !== CUT) throw e; });
    await this.until(() => this.pressed || this.want, max); done = true; this.beating = false; this.shut = true; this.skipLine = true; this.audio.lid(); await this.until(() => this.lid >= 1); this.ui.line(null); this.ui.eye(null); await talk;
    const t0 = this.t; await during?.(); await this.until(() => this.t - t0 >= min); this.shut = false; this.pressed = false; this.audio.open(); await this.until(() => this.lid < 0.25 || this.want, 3); 
  }
  cut(fn, o) { return this.blink(fn, o); }
  // Keep the eyes closed: what cannot be seen is heard.
  async hold(sec, script, { hint = 'أَغمِض عينيك، ولا تفتحهما' } = {}) {
    this.ui.eye('hold', hint); let k = 0; const h = (this.holding = { k: 0 }); const run = script ? script(() => h.k).catch((e) => { if (e !== CUT) throw e; }) : null;
    await this.until((dt) => { if (this.lid > 0.97) k += dt; else if (!script) k = Math.max(0, k - dt * 0.6); h.k = k / sec; this.ui.ring(Math.min(1, k / sec)); return k >= sec; }); this.shut = true; await run; this.holding = null; this.ui.eye(null);
  }
  async open() { this.shut = false; this.want = false; this.pressed = false; this.audio.open(); await this.until(() => this.lid < 0.2, 3); }
  async close() { this.shut = true; await this.until(() => this.lid >= 1); }
  // ---------- hands and gaze ----------
  // Glowing points in the world. A touch, or a steady look, chooses one.
  async tap(list, { hint, gaze = 1.5, all = false } = {}) {
    const L = (Array.isArray(list) ? list : [list]).map((x) => ({ ...x, k: 0 })); if (hint) this.ui.hint(hint); this.ui.points(L); let hit = null; const left = new Set(L);
    await this.until((dt) => { for (const p of left) { const o = this.stage.off(p.at); p.k = o < 0.085 && this.lid < 0.3 ? p.k + dt / gaze : Math.max(0, p.k - dt * 1.5); if (p.k >= 1 || p.hit) { hit = p; return true; } } return false; });
    this.audio.chime(); this.ui.points([]); this.ui.hint(null); hit.hit = false; return hit;
  }
  // Look at each of several things in any order; each answers when seen.
  async seek(list, { hint } = {}) { const rest = [...list]; if (hint) this.ui.hint(hint); while (rest.length) { const p = await this.tap(rest); rest.splice(rest.findIndex((x) => x.at === p.at), 1); if (hint) this.ui.hint(null); await p.see?.(); } }
  // One large word on a dark screen.
  async act(label) { let ok = false; this.ui.act(label).then(() => (ok = true)); await this.until(() => ok); this.audio.chime(); }
  fade(k, s = 1) { const u = this.stage.film.u.black, a = u.value; return this.tween(s, (x) => (u.value = a + (k - a) * x)); }
  film(key, k, s = 1) { const u = this.stage.film.u[key], a = u.value; return this.tween(s, (x) => (u.value = a + (k - a) * x)); }
}
