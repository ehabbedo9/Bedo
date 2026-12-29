// Lists every spoken line of the nine scenes, in order: scene, speaker, text.
import fs from 'node:fs';
export function lines() {
  const out = [];
  for (let i = 1; i <= 9; i++) {
    const t = fs.readFileSync(new URL(`../../src/scenes/s${i}.js`, import.meta.url), 'utf8');
    const re = /d\.(say|think)\(((?:[^'()]|\([^()]*\))*?)'((?:[^'\\]|\\.)*)'|text: '((?:[^'\\]|\\.)*)'/g; let m;
    const names = Object.fromEntries([...t.matchAll(/(\w+) = \{ n: '([^']+)'/g)].map((x) => [x[1], x[2]]));
    while ((m = re.exec(t))) {
      const text = m[3] ?? m[4], arg = m[2] ?? '';
      // An object literal such as { n: 'name', h: …, gold: true } holds a quoted name before the text.
      let who = 'me', txt = text;
      if (m[1] === 'say') {
        const rest = t.slice(m.index); const q = [...rest.slice(0, 700).matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((x) => x[1]);
        const head = rest.slice(6, rest.indexOf("'"));
        if (/\{ n: $/.test(head) || /voice\($/.test(head)) { who = q[0]; txt = q[1]; if (txt === 'heaven' || txt === 'word') txt = q[2]; }
        else if (/voice: $/.test(head)) { who = head; txt = q[1]; }
        else who = head;
        const k = /\.\.\.(\w+)/.exec(who)?.[1] ?? /^(\w+)/.exec(who)?.[1]; who = names[k] ?? { j: 'يسوع', J: 'يسوع', BOOK: 'book', HEAVEN: 'heaven', YOU: 'you' }[k] ?? who;
        re.lastIndex = m.index + 6 + rest.slice(6).indexOf(txt) + txt.length + 1;
      }
      out.push({ scene: i, who, text: txt });
    }
  }
  return out;
}
if (process.argv[1]?.endsWith('lines.mjs')) { const L = lines(); let a = 0; const by = {}; for (const l of L) { a += l.text.length; const b = (by[l.who] ??= [0, 0, 0]); b[0]++; b[1] += l.text.length; b[2] += l.text.replace(/[\u064B-\u0652\u0670]/g, '').length; console.log(l.scene, l.who, '|', l.text); } console.log(by, L.length, a); }
