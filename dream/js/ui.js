// ui.js: everything written on the glass in front of the dream
import { FORMS, CARDS, SHOP, WORLDS, ar } from './data.js';
const $ = i => document.getElementById(i); let A, cur = [], choosing = null, open = 0, last = {};
const set = (e, t) => { if (last[e] !== t) { last[e] = t; $(e).textContent = t; } };
// one painted piece as a small picture
function art([sheet, k], px) { const m = A.map[sheet], r = m[k + 1], f = px / Math.max(r[2], r[3]), d = document.createElement('span'); d.className = 'art'; d.style.cssText = `width:${r[2] * f}px;height:${r[3] * f}px;background:url(${A.img(sheet)}) ${-r[0] * f}px ${-r[1] * f}px/${m[0][0] * f}px ${m[0][1] * f}px no-repeat`; return d; }
function horse(i, w) { const d = document.createElement('span'), f = w / 584; d.className = 'art'; d.style.cssText = `width:${w}px;height:${470 * f}px;background:url(${A.img('b' + (i + 1))}) ${-584 * 2 * f}px ${-10 * f}px/${2336 * f}px ${1152 * f}px no-repeat`; return d; }
export function progress(p) { $('bar').style.transform = `scaleX(${p})`; }
export function fail() { $('load').classList.add('bad'); $('loadt').textContent = 'الحلم ماحمّلش. اقفل الصفحة وافتحها تاني.'; }
export function setup(a) {
  A = a; $('go').onclick = A.play; $('again').onclick = A.play; $('back').onclick = A.home; $('res').onclick = A.resume; $('quit').onclick = A.home; $('pause').onclick = A.pause;
  for (const b of document.querySelectorAll('.snd')) { b.onclick = () => { A.sound(); snd(); }; } snd();
  for (const i of document.querySelectorAll('.song input')) i.onchange = async () => { const f = i.files[0]; i.value = ''; if (!f) return; song('…'); const ok = await A.own(f); song(ok ? f.name : ''); if (!ok) for (const e of document.querySelectorAll('.song span')) e.textContent = 'الملف ده مااشتغلش، جرّب MP3'; };
  for (const b of document.querySelectorAll('.unsong')) b.onclick = () => { A.own(null); song(''); };
}
export function song(n) { for (const e of document.querySelectorAll('.song span')) e.textContent = n ? 'أغنيتك: ' + n.replace(/\.[^.]+$/, '').slice(0, 24) : 'شغّل أغنيتك'; for (const b of document.querySelectorAll('.unsong')) b.hidden = !n; }
function snd() { for (const b of document.querySelectorAll('.snd')) { b.setAttribute('aria-pressed', A.soundOn()); b.querySelector('path').setAttribute('d', A.soundOn() ? 'M4 9v6h4l6 5V4L8 9H4zm13-.5a5 5 0 0 1 0 7M19.500 6a8.500 8.500 0 0 1 0 12' : 'M4 9v6h4l6 5V4L8 9H4zm13 .5 5 5m0-5-5 5'); } }
export function show(s, save) {
  document.body.dataset.s = s; $('load').hidden = s !== 'wait'; $('title').hidden = s !== 'title'; $('hud').hidden = !['play', 'pause', 'cards'].includes(s); $('stop').hidden = s !== 'pause'; $('over').hidden = s !== 'over'; if (s !== 'cards') $('cards').hidden = true;
  if (s === 'wait') $('loadt').textContent = 'الحلم بيجهز…';
  if (s === 'title') { $('tb').textContent = save.best ? `أحسن رقم ليك ${ar(save.best)}` : 'من مُهرة صغيرة لحد تنين بتلات روس'; $('title').focus?.(); }
}
export function hearts(n, max) { const h = $('hearts'); h.setAttribute('aria-label', `القلوب ${ar(Math.max(0, n))}`); h.replaceChildren(...Array.from({ length: max }, (_, i) => { const d = art(['i1', 1], 30); if (i >= n) d.classList.add('off'); return d; })); if (n < max) { h.classList.remove('ouch'); void h.offsetWidth; h.classList.add('ouch'); } }
export function form(i) { $('next').replaceChildren(horse(i < 7 ? i + 1 : 1, 62)); $('next').title = i < 7 ? FORMS[i + 1].name : 'حلم جديد'; }
export function hud(g, mul, cd, ev) {
  set('score', ar(g.score)); const p = Math.min(1, g.xp / g.need); $('xp').style.transform = `scaleX(${p})`; $('xpw').classList.toggle('near', p > .85); const m = Math.floor(mul); set('mul', m > 1 ? `×${ar(m)}` : ''); $('dashb').style.setProperty('--c', cd > 0 ? 1 - cd : 1);
  const c = [['mag', 'مغناطيس', 9], ['giant', 'عملاق', 8], ['x2', 'النقط ×٢', 12], ['slowT', 'الوقت بطيء', 5]].filter(x => g[x[0]] > 0), k = c.map(x => x[0]).join(); if (last.pw !== k) { last.pw = k; $('pw').replaceChildren(...c.map(x => { const e = document.createElement('li'); e.textContent = x[1]; e.append(document.createElement('i')); return e; })); } c.forEach((x, i) => { $('pw').children[i].lastChild.style.transform = `scaleX(${Math.min(1, g[x[0]] / x[2])})`; });
  const q = ev ? Math.max(0, 1 - ev.t / ev.d.d) : 0; $('evb').style.transform = `scaleX(${q})`; set('evn', ev ? ev.d.t : ''); $('evw').classList.toggle('on', !!ev);
}
let tt, st; const pop = (e, ms) => { e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); return setTimeout(() => e.classList.remove('on'), ms); };
export function toast(t, s) { $('tt').textContent = t; $('ts').textContent = s || ''; clearTimeout(tt); tt = pop($('toast'), 2300); }
export function shout(t, d = 1) { $('shout').textContent = t; clearTimeout(st); st = pop($('shout'), d * 1000); }
export function evolved(n, s, w) { $('en').textContent = n; $('es').textContent = s; $('ew').textContent = w; clearTimeout(tt); $('toast').classList.remove('on'); pop($('evo'), 2600); }
export function tap(k, on) { $(k === 'j' ? 'jumpb' : 'dashb').classList.toggle('on', on); }
export function cards(list, have, done) { const big = innerHeight < 480 ? 84 : 120; choosing = done; open = performance.now(); cur = list; $('cl').replaceChildren(...list.map((k, i) => { const c = CARDS[k], b = document.createElement('button'), h = document.createElement('b'), p = document.createElement('small'), n = have[k] || 0; b.style.animationDelay = i * .08 + 's'; h.textContent = c.t; p.textContent = c.s; const pic = document.createElement('span'); pic.className = 'pic'; pic.append(art(c.art, big)); b.append(pic, h, p); if (n) { const l = document.createElement('em'); l.textContent = `مستوى ${ar(n + 1)}`; b.append(l); } b.onclick = () => choose(i); return b; })); show('cards'); $('cards').hidden = false; }
export function choose(i) { if (!choosing || !cur[i] || performance.now() - open < 450) return; const f = choosing; choosing = null; $('cards').hidden = true; show('play'); f(cur[i]); }
function shop(save) { $('wal').textContent = `معاك ${ar(save.stars)} فراشة`; $('sl').replaceChildren(...SHOP.map(s => { const n = save.up[s.id] || 0, c = s.cost[n], b = document.createElement('button'), t = document.createElement('b'), p = document.createElement('small'); t.textContent = s.t; p.textContent = c == null ? 'وصلت للآخر' : `${ar(c)} فراشة`; b.append(art(s.art, 44), t, p); b.disabled = c == null || save.stars < c; b.onclick = () => { if (A.buy(s.id)) shop(save); }; return b; })); }
export function over(g, save, first) { show('over'); $('oh').textContent = first ? 'رقم قياسي جديد!' : 'صحيت من الحلم'; $('os').textContent = ar(g.score); $('ob').textContent = first ? '' : `أحسن رقم ليك ${ar(save.best)}`; $('of').replaceChildren(horse(g.form, innerHeight < 480 ? 120 : 190)); $('ol').textContent = `وصلت لـ«${FORMS[g.form].name}» في «${WORLDS[g.world].name}»${g.loop ? `، الحلم رقم ${ar(g.loop + 1)}` : ''}. لمّيت ${ar(g.got)} فراشة وكسّرت ${ar(g.smashed)} نجمة.`; const near = Math.max(0, g.need - g.xp) / g.need; $('on').textContent = near < .35 && g.form < 7 ? `كان فاضلك ${ar(Math.ceil(near * 100))}٪ وتبقى «${FORMS[g.form + 1].name}»` : ''; shop(save); }
