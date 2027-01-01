// move.js: how each creature moves through the air. The same rules drive the hero and the pilot that tests the levels.
// v: first kick, up: pull while the finger stays down, cut: pull after letting go, down: pull when falling, n: jumps, kick: thrown forward
export const MOVES = [
  { v: 1150, up: 1500, cut: 5000, down: 2700, max: 1500, n: 2, air: .95 },                     // foal: light, long hang
  { v: 1030, up: 1650, cut: 5600, down: 3300, max: 1700, n: 2, air: .92, kick: 640 },          // wolf: low and thrown forward
  { v: 980, up: 1300, cut: 4000, down: 2200, max: 1300, n: 3, air: .98, glide: -240 },         // griffin: three wing beats and a glide
  { v: 1480, up: 2050, cut: 5400, down: 4300, max: 2200, n: 2, air: .82 },                     // lion: high and heavy
  { rise: 2700, sink: -2300, top: 900, low: -820, turn: 1.25 },                                // sea dragon: swims, slow to turn
  { rise: 1500, sink: -2500, top: 980, low: -900, turn: 1, tap: 760, hover: 90 },              // galaxy dragon: wing beats, then hangs still
  { rise: 4700, sink: -4300, top: 1180, low: -1350, turn: 1.1 },                               // king: heavy, dives fast
  { rise: 5200, sink: -4200, top: 1150, low: -1100, turn: 1.9 }                                // three heads: answers at once
];
export const peak = f => MOVES[f].v ** 2 / 2 / MOVES[f].up, airTime = f => { const m = MOVES[f]; return m.v / m.up + Math.sqrt(2 * peak(f) / m.down); };
export const tapHeight = f => { const m = MOVES[f], u = m.v - m.up * .07; return m.v * .07 + u * u / 2 / m.cut; };
// one small step of a jump: s = { y, vy, hold }
export function leap(s, down, dt, f, low = 1) {
  const m = MOVES[f]; if (!down) s.hold = false; let gr = s.vy > 0 ? (s.hold ? m.up : m.cut) : m.down; if (s.hold && Math.abs(s.vy) < 240) gr *= .6; if (s.vy > 0 && !s.hold) gr = m.cut * Math.min(1, .45 + s.vy / 900);
  const v0 = s.vy; s.vy -= gr * low * dt; if (m.glide && down && s.vy < m.glide) s.vy += (m.glide - s.vy) * (1 - Math.exp(-dt * 11)); if (s.vy < -m.max) s.vy = -m.max; s.y += (v0 + s.vy) / 2 * dt;
}
// one small step of flying
export function soar(s, down, dt, f) {
  const m = MOVES[Math.max(4, f)], v0 = s.vy; let a = down ? m.rise : m.sink; if (a * s.vy < 0) a *= m.turn; if (m.hover && down) { s.vy += (m.hover - s.vy) * (1 - Math.exp(-dt * (s.vy > m.hover ? 3.2 : 9))); } else s.vy += a * dt * (1 - Math.min(.85, Math.max(0, a > 0 ? s.vy / m.top : s.vy / m.low)) ** 2);
  s.vy = Math.max(m.low, Math.min(m.top, s.vy)); s.y += (v0 + s.vy) / 2 * dt;
}
// where a moving star will be after d more seconds
export function where(t, d) { const q = t.t + d; if (t.or) { const a = t.orb + q * 1.5; return [t.cx + Math.cos(a) * t.or, t.cy + Math.sin(a) * t.or]; } return [t.x + (t.vx || 0) * d, t.bob ? t.y0 + t.bob * Math.sin(q * t.bf) : t.y]; }
