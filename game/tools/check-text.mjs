// node tools/check-text.mjs   Every line shown with a Gospel reference must be word for word in the Bible text shipped in this repository.
import { readFileSync, readdirSync } from 'fs'; import { fileURLToPath } from 'url'; import { dirname, join } from 'path';
const here = dirname(fileURLToPath(import.meta.url)), bible = join(here, '../../app/src/main/assets/bible'), scenes = join(here, '../src/scenes');
const BOOKS = { متى: 'b39', مرقس: 'b40', لوقا: 'b41', يوحنا: 'b42', 'يوحنا الأولى': 'b61' }, cache = {}, num = (s) => +s.replace(/[٠-٩]/g, (c) => '٠١٢٣٤٥٦٧٨٩'.indexOf(c));
const book = (b) => (cache[b] ??= JSON.parse(readFileSync(join(bible, `${b}.json`), 'utf8')));
const chapters = (j) => (Array.isArray(j) ? j : j.chapters ?? Object.values(j).find(Array.isArray)), text = (v) => (typeof v === 'string' ? v : v.text ?? v.t ?? '');
const norm = (s) => s.normalize('NFC').replace(/\u0640|\u200f|\u200e|[«»]/g, '').replace(/\s+/g, ' ').trim(), bare = (s) => norm(s).replace(/[\u064b-\u0652\u0670]/g, '').replace(/[^\u0621-\u064a ]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/\s+/g, ' ').trim();
let ok = 0, soft = 0; const bad = [];
for (const f of readdirSync(scenes).filter((f) => /^(s\d+|title)\.js$/.test(f)).sort()) {
  const src = readFileSync(join(scenes, f), 'utf8');
  for (const m of src.matchAll(/ref:\s*'([^']+)'/g)) {
    const r = m[1].match(/^(.+?) ([٠-٩]+): ([٠-٩]+)(?:\s*[-–،]\s*([٠-٩]+))?/); if (!r) { bad.push([f, m[1], 'unreadable reference']); continue; }
    const strings = [...src.slice(Math.max(0, m.index - 700), m.index).matchAll(/'((?:[^'\\\n]|\\.)*)'/g)].map((x) => x[1]).filter((x) => /[\u064b-\u0652]/.test(x) && x.length > 5), line = strings.at(-1); if (!line) { bad.push([f, m[1], 'no line before the reference']); continue; }
    const C = chapters(book(BOOKS[r[1]]))[num(r[2]) - 1], from = num(r[3]), to = r[4] ? num(r[4]) : from, verse = norm((Array.isArray(C) ? C : C.verses).slice(from - 1, to).map(text).join(' ')), want = norm(line);
    if (verse.includes(want)) ok++; else if (bare(verse).includes(bare(line))) { soft++; bad.push([f, m[1], 'vowels or punctuation differ', want, verse]); } else bad.push([f, m[1], 'NOT IN THE VERSE', want, verse]);
  }
}
for (const b of bad) console.log(b.join('\n   '), '\n'); console.log(`${ok} lines match the text exactly, ${soft} differ only in vowels or punctuation, ${bad.length - soft} do not match`); process.exit(bad.length ? 1 : 0);
