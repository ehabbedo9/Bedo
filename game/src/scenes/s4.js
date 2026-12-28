import { V, put, to, J, T, stones } from './lib.js'; import { motes } from '../engine/fx.js';
export default {
  title: 'الجبل', verse: 'وَلَمَّا رَأَى الْجُمُوعَ صَعِدَ إِلَى الْجَبَلِ', ref: 'متى ٥: ١', cast: ['jesus', 'peter_lo', 'elder_lo', 'woman', 'boy', 'shepherd_lo', 'andrew_lo', 'joseph_lo', 'magdalene'],
  async load({ stage: s }) {
    const w = { s }, sky = await s.sky('qwantani_afternoon', { yaw: 0.6, sun: 0.5, env: 0.95 }); w.sky = sky; const rock = await s.set('rocks', { env: 0.7 }); w.rock = rock;
    w.j = put(s, 'jesus', 0.05, -3.2, 0, { clip: 'Think', y: 0.1 }); w.j.arm('Left', [0.3, 0.62, 0.42]); w.j.arm('Right', [-0.3, 0.62, 0.42]);
    const P = (n, x, z, clip, o) => put(s, n, x, z, to(x, z, 0.05, -3.55), { clip, ...o }); w.widow = P('woman', -1.75, -2.0, 'Mourn', { robe: 0x3a3733, mantle: 0x2c2926, sorrow: 0.9 }); w.poor = P('elder_lo', 1.75, -2.15, 'Think', { robe: 0x6b6151, mantle: 0x57503f }); w.child = P('boy', 0.95, -1.35, 'Think'); w.a = P('shepherd_lo', -2.75, -3.3, 'Stand', { sorrow: 0.2 }); w.b = P('andrew_lo', -3.35, -4.1, 'Stand');
    w.more = [P('peter_lo', 1.5, -4.0, 'Clasp'), P('joseph_lo', 2.7, -3.1, 'Stand', { robe: 0x6f6650, mantle: 0x3d4a45 }), P('magdalene', -0.95, -1.15, 'Think'), P('shepherd_lo', 3.7, -4.6, 'Clasp', { robe: 0x7c7058, mantle: 0x545a50 }), P('joseph_lo', -4.6, -5.2, 'Clasp', { robe: 0x64513d, mantle: 0x70634c })]; w.a.faceTo(V(-2.2, 0, -2)); w.b.faceTo(V(-3.6, 0, -2)); [w.poor, w.child, w.widow, ...w.more].forEach((h) => h.lookAt(w.j)); w.widow.lookAt(null);
    const st = await stones(s); st(w.j, 1.7); [w.poor, w.child, w.more[2]].forEach((h) => st(h)); s.keep(motes(50, [9, 2.4, 7], { color: 0xffedc4, size: 0.01, k: 0.5 })).position.set(0, 0.2, -3); s.light(sky.sun.dir, sky.sun.color, sky.sun.power * 0.5, 6.5); s.aim(V(0, 0.4, -2.8)); s.view([0, 1.12, 0.55], 0, 0.0, { limY: 1.35, limP: 0.45, fov: 46 }); return w;
  },
  async run(d, w, { audio, stage: s }) {
    const j = J(w.j), at = (h) => h; audio.mix({ wind: 0.6, birds: 0.45, crowd: 0.35 }); audio.play('hill'); await d.wait(0.6); await d.open(); s.focus(w.j, 0.7); await d.wait(1.6); await d.think('جلس على صخرة، لا على كرسي معلّم. وسكت الناس من تلقاء أنفسهم.'); audio.mix({ wind: 0.6, birds: 0.35, crowd: 0.08 }, 3);
    w.j.arm('Left', [0.42, 0.88, 0.45]); w.j.arm('Right', [-0.42, 0.88, 0.45]); const turn = (h) => { w.j.lookAt(h); };
    await d.seek([
      { at: w.poor, label: 'شيخ فقير', see: async () => { turn(w.poor); await d.think('لا يملك غير عصاه وثوب واحد.'); await d.say(j, 'طُوبَى لِلْمَسَاكِينِ بِالرُّوحِ، لِأَنَّ لَهُمْ مَلَكُوتَ السَّمَاوَاتِ.', { ref: 'متى ٥: ٣' }); w.poor.face.smile = 0.6; } },
      { at: w.widow, label: 'امرأة تبكي', see: async () => { turn(w.widow); await d.think('دفنت ابنها هذا الربيع. لم تكلّم أحدًا منذ ذلك اليوم.'); await d.say(j, 'طُوبَى لِلْحَزَانَى، لِأَنَّهُمْ يَتَعَزَّوْنَ.', { ref: 'متى ٥: ٤', look: true }); w.widow.lookAt(w.j); w.widow.face.sorrow = 0.45; } },
      { at: w.child, label: 'طفل', see: async () => { turn(w.child); await d.think('جاء وحده، وجلس في الصف الأول.'); await d.say(j, 'طُوبَى لِلْأَنْقِيَاءِ الْقَلْبِ، لِأَنَّهُمْ يُعَايِنُونَ اللهَ.', { ref: 'متى ٥: ٨' }); w.child.face.smile = 0.7; } },
      { at: w.a, label: 'أخَوان متخاصمان', see: async () => { turn(w.a); await d.think('أخَوان، يقف كل منهما وظهره للآخر.'); await d.say(j, 'طُوبَى لِصَانِعِي السَّلَامِ، لِأَنَّهُمْ أَبْنَاءَ اللهِ يُدْعَوْنَ.', { ref: 'متى ٥: ٩' }); w.a.turn = w.b.root.position; w.b.turn = w.a.root.position; w.a.lookAt(w.b); w.b.lookAt(w.a); } },
    ], { hint: 'انظر في وجوه الناس. لكل وجه كلمة' });
    s.focus(w.j, 0.8); turn(s.cam); await d.think('كأنه يقرأ ما في القلوب، ثم يقوله بصوت هادئ.');
    await d.blink(async () => { const u = w.sky.u; u.tint.value.set(1.12, 0.82, 0.6); u.gain.value = 0.62; s.sun.color.set(0xffa25c); s.sun.intensity *= 0.8; s.scene.environmentIntensity = 0.55; s.film.u.lightT.value.set(1.1, 0.98, 0.86); w.widow.play('Clasp', 0); w.widow.at(-1.75, 0, -2.0).faceTo(w.j.root.position); w.widow.face.sorrow = 0.1; w.j.play('Stand', 0); w.j.root.position.set(0.05, 0, -2.9); w.j.arm('Left', [0.3, 1.1, 0.42]); w.j.arm('Right', [-0.42, 1.18, 0.46]); w.j.lookAt(s.cam); w.a.at(-2.5, 0, -3.1).faceTo(V(0, 0, -2.9)); w.b.at(-3.0, 0, -3.3).faceTo(V(0, 0, -2.9)); w.a.turn = w.b.turn = null; w.a.lookAt(w.j); w.b.lookAt(w.j); }, { min: 0.6, hint: 'ارمِش' }); audio.play('calm');
    await d.wait(1.2); await d.think('مالت الشمس، ولم يقم أحد.'); await d.say(j, 'أَنْتُمْ نُورُ الْعَالَمِ. لَا يُمْكِنُ أَنْ تُخْفَى مَدِينَةٌ مَوْضُوعَةٌ عَلَى جَبَلٍ،', { ref: 'متى ٥: ١٤' }); await d.say(j, 'فَلْيُضِئْ نُورُكُمْ هَكَذَا قُدَّامَ النَّاسِ', { ref: 'متى ٥: ١٦' });
    await d.blink(null, { hint: 'أطِل النظر، ثم ارمِش', lines: [{ who: { n: '' }, text: 'قال: أنتم. وكان ينظر إليّ أنا.', hush: true, look: false, after: 2 }] }); await d.fade(1, 0.4);
  },
};
