import * as T from 'three';
const $ = (s, r = document) => r.querySelector(s), v = new T.Vector3(); export const num = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
const PT = '<svg viewBox="0 0 100 100"><circle class="t" cx="50" cy="50" r="25"/><circle class="r" cx="50" cy="50" r="25" pathLength="1" stroke-dasharray="0 1"/><circle class="d" cx="50" cy="50" r="7"/><path d="M38 24L62 50L38 76"/></svg><span></span>';
// Everything drawn over the picture. It never blocks a drag: only real buttons take touches.
export class UI {
  constructor(stage) { this.stage = stage; this.e = { sub: $('#sub'), eye: $('#eye'), ring: $('#eye .ring'), hint: $('#hint'), pts: $('#points'), shade: $('#shade'), card: $('#card'), acts: $('#acts'), pause: $('#pause') }; this.list = []; this.eyeText = $('#eye span'); }
  line(who, text, { gold, ref, spoken } = {}) { const s = this.e.sub; if (who === null) { s.classList.remove('on'); this.e.shade.classList.remove('on'); return; } $('b', s).textContent = who; const p = $('p', s); this.words = spoken ? text.split(/\s+/).map((w) => Object.assign(document.createElement('span'), { textContent: w })) : null; if (spoken) p.replaceChildren(...this.words.flatMap((w) => [w, ' '])); else p.textContent = text; this.at = 0; $('i', s).textContent = ref ?? ''; s.className = 'on' + (gold ? ' gold' : who ? '' : ' inner'); this.e.shade.classList.add('on'); }
  // Words come up as they are spoken.
  said(n) { while (this.words && this.at < n && this.at < this.words.length) this.words[this.at++].className = 'on'; }
  hint(t) { this.e.hint.classList.toggle('on', !!t); if (t) this.e.hint.textContent = t; }
  eye(mode, text) { const b = this.e.eye; b.classList.toggle('call', !!mode); if (text) this.eyeText.textContent = text; else if (mode === 'blink') this.eyeText.textContent = 'ارمِش'; if (!mode) this.ring(0); }
  ring(k) { this.e.ring.style.strokeDasharray = `${k} 1`; }
  metronome(k, p) { this.mk = k; }
  pulse() { const b = this.e.eye; b.classList.remove('beat'); void b.offsetWidth; b.classList.add('beat'); }
  shut(c) { this.e.eye.classList.toggle('shut', c); }
  controls(on) { this.e.eye.classList.toggle('show', on); this.e.pause.classList.toggle('show', on); }
  points(L) { this.e.pts.textContent = ''; this.list = L; for (const p of L) { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = PT; b.lastChild.textContent = p.label ?? ''; b.setAttribute('aria-label', p.label ?? 'انظر'); b.addEventListener('click', () => (p.hit = true)); p.b = b; p.r = b.querySelector('.r'); this.e.pts.append(b); } }
  // A single large word to act with, used when nothing can be seen.
  act(label, { low } = {}) { this.e.acts.classList.toggle('low', !!low); return new Promise((ok) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.addEventListener('click', () => { b.remove(); ok(); }, { once: true }); this.e.acts.append(b); this.actBtn = b; }); }
  update() {
    const W = innerWidth, H = innerHeight; for (const p of this.list) { this.stage.project(p.at, v); let x = (v.x * 0.5 + 0.5) * W, y = (0.5 - v.y * 0.5) * H; const mx = 52, my = 60, out = v.behind || x < mx * 0.4 || x > W - mx * 0.4 || y < 20 || y > H - 20; let rot = 0;
      if (out) { const a = this.stage.angles(p.at), e = this.stage.eye; let dy = a.yaw - e.yaw - e.dy; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); const dp = a.pitch - e.pitch - e.dp, ang = Math.atan2(-dp, -dy); const cx = W / 2, cy = H / 2, k = Math.min((cx - mx) / Math.max(1e-3, Math.abs(Math.cos(ang))), (cy - my) / Math.max(1e-3, Math.abs(Math.sin(ang)))); x = cx + Math.cos(ang) * k; y = cy + Math.sin(ang) * k; rot = ang; }
      p.b.classList.toggle('out', out); p.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; if (out) p.b.firstChild.style.transform = `rotate(${rot.toFixed(3)}rad)`; else p.b.firstChild.style.transform = ''; p.r.style.strokeDasharray = `${Math.min(1, p.k)} 1`; p.b.style.opacity = this.lid > 0.5 ? 0 : 1; }
  }
  card(s) { const c = this.e.card; $('small', c).textContent = s.label ?? (s.n ? `المشهد ${num(s.n)}` : ''); const q = $('q', c); q.textContent = s.say ?? ''; q.classList.toggle('on', !!s.say); $('h2', c).textContent = s.title; $('p', c).textContent = s.verse ?? ''; $('i', c).textContent = s.ref ?? ''; c.hidden = false; c.style.opacity = 1; this.load(0); }
  load(k) { $('.load span', this.e.card).style.width = `${k * 100}%`; } async uncard() { this.e.card.style.opacity = 0; await new Promise((r) => setTimeout(r, 900)); this.e.card.hidden = true; }
  reset() { this.line(null); this.hint(null); this.eye(null); this.points([]); this.e.acts.textContent = ''; }
}
