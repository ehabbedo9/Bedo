// pilot.js: plays by trying short plans against the same movement rules. It runs the title screen and checks that every stretch can be beaten.
import { leap, soar, where, MOVES } from './move.js';
const DT = 1 / 45;
function fate(w, c, far) { // how long this plan stays alive
  const h = w.h, s = { y: h.y, vy: h.vy, hold: h.hold }, m = MOVES[w.form]; let x = h.x, on = h.on, jumps = h.jumps, air = h.air, dash = h.dash, cd = h.cd, kick = h.kick || 0, redo = h.redo, j = c.j, d = c.d, j2 = c.j2; const gone = c.gone; gone.clear(); c.auto = -1;
  for (let t = 0; t < far; t += DT) {
    const down = w.fly ? (c.up ? t < c.k : t >= c.k) && t < c.e || (c.up && t >= c.e) : t < c.k || (c.j >= 0 && t >= c.j && t < c.j + c.hd) || (c.j2 >= 0 && t >= c.j2 && t < c.j2 + c.hd);
    if (w.fly && MOVES[w.form].tap && down && !c.was) s.vy = Math.max(s.vy * .35, 0) + MOVES[w.form].tap; c.was = down;
    if (d >= 0 && t >= d && cd <= 0) { d = -1; dash = w.dashLen; cd = w.dashCd + dash; s.vy = 0; if (!on && redo) { redo = false; jumps = Math.min(jumps, w.jumps - 1); } }
    for (let k = 0; k < 2; k++) { const q = k ? j2 : j; if (q >= 0 && t >= q && !w.fly) { if (on || (air < .1 && jumps === 0)) { s.vy = m.v; jumps = 1; } else if (jumps < w.jumps) { s.vy = m.v * m.air; jumps = Math.max(1, jumps) + 1; } else { k ? j2 = -1 : j = -1; continue; } on = false; s.hold = true; kick = m.kick || 0; k ? j2 = -1 : j = -1; } }
    const v = w.v + (dash > 0 ? w.dashV : 0) + kick, was = s.y; x += v * DT; cd -= DT; dash -= DT; kick *= Math.exp(-DT * 1.5);
    if (w.fly) { if (dash <= 0) soar(s, down, DT, w.form); const o = w.under(x), lo = o ? w.top(o, x) + 25 : w.lo; if (s.y < lo) { s.y = lo; s.vy = Math.max(0, s.vy); } if (s.y > w.hi) { s.y = w.hi; s.vy = Math.min(0, s.vy); } }
    else {
      if (!on) { air += DT; if (!(dash > 0 && s.vy === 0)) leap(s, down, DT, w.form, w.low); }
      let land = null, yy = 0; for (const o of w.isl) { if (x < o.x0 - 30 || x > o.x1 + 20) continue; const y = w.top(o, x); if (on ? Math.abs(y - was) < 90 : (s.vy <= 0 && was >= y - 50 && s.y <= y) || (dash > 0 && s.y < y && s.y > y - 110)) if (!land || y > yy) { land = o; yy = y; } }
      if (land) { on = true; s.y = yy; s.vy = 0; jumps = 0; air = 0; redo = true; kick *= .9; } else if (on) { on = false; air = 0; s.vy = 0; }
      if (s.y < w.lo) return t;
    }
    const hy = s.y + 98; for (const q of w.foes) { if (gone.has(q)) continue; const p = where(q, t); if (Math.abs(p[0] - x - 20) > 330) continue; if (Math.hypot(p[0] - x - 20, p[1] - hy) < 60 * q.s + 58 * h.s + 12) { if (w.pow > t) gone.add(q); else if (dash > 0 && !q.blk) gone.add(q); else if (!q.blk && cd <= 0) { gone.add(q); dash = w.dashLen; cd = w.dashCd + dash; s.vy = 0; if (c.auto < 0) c.auto = t; } else return t; } }
  }
  if (!w.fly && !on) { let ok = false; for (const o of w.isl) if (o.x1 > x + 60 && o.x0 < x + w.v * .55 && w.top(o, Math.max(x, o.x0)) < s.y + 60) ok = true; if (!ok) return far - .5; } return far;
}
// plans that spend less come first: a second jump and a dash are kept for when they are needed
const gone = new Set(), cheap = (a, w) => { for (const c of a) c.cost = Math.random() * .8 + (c.d >= 0 ? 1.2 : 0) + (c.j2 >= 0 ? 2 : 0) + (c.j >= 0 && !w.h.on ? 1.6 : 0); return a.sort((p, q) => p.cost - q.cost); };
function plans(w) {
  const a = [], D = w.h.cd > .5 ? [-1] : [-1, Math.max(0, w.h.cd), .14, .3, .5];
  if (w.fly) { for (const up of [true, false]) for (const k of [.06, .14, .26, .42, .65, 2]) for (const e of [k + .25, k + .6, 9]) for (const d of D) a.push({ up, k, e, d, j: -1, j2: -1 }); return a; }
  const K = w.h.hold && w.h.vy > 0 ? [0, .1, .22, .4, .8] : [0]; for (const k of K) for (const d of D) { a.push({ k, j: -1, hd: 0, j2: -1, d }); for (const j of [0, .08, .18, .32, .5, .8, 1.15]) for (const hd of [.06, .2, .4, .8]) for (const j2 of [-1, j + .4, j + .75]) a.push({ k, j, hd, j2, d }); } return a;
}
export function pilot(w) {
  const far = w.far || 1.7, still = w.fly ? { up: w.h.y < w.want, k: 9, e: 9, d: -1, j: -1, j2: -1 } : { k: w.h.hold && w.h.vy > 0 ? .3 : 0, j: -1, hd: 0, j2: -1, d: -1 }; let best = null, bt = -1; for (const c of [still, ...cheap(plans(w), w)]) { c.gone = gone; c.was = w.down; const t = fate(w, c, far); if (t > bt) { bt = t; best = c; if (t >= far) break; } }
  const c = best, down = w.fly ? (c.up ? 0 < c.k : 0 >= c.k) : c.k > 0 || c.j === 0; return { jump: !w.fly && c.j === 0 || (w.fly && down && !w.down), down, hd: c.j === 0 ? c.hd : c.k, dash: c.d === 0 || (c.d > 0 && c.d <= .02) || (c.auto >= 0 && c.auto < .1), life: bt };
}
