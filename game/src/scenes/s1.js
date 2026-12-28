import { V, put, to, BOOK, HEAVEN, T, stones } from './lib.js'; import { flame, glow, motes, flicker } from '../engine/fx.js';
export default {
  title: 'المذود', verse: 'وَأَضْجَعَتْهُ فِي الْمِذْوَدِ، إِذْ لَمْ يَكُنْ لَهُمَا مَوْضِعٌ فِي الْمَنْزِلِ.', ref: 'لوقا ٢: ٧', cast: ['shepherd', 'elder', 'mary_young', 'joseph'],
  async load({ stage: s }) {
    const w = { s }, sky = await s.sky('rogland_moonlit_night', { yaw: 2, gain: 0.2, tint: [0.74, 0.87, 1.13], sat: 0.42, env: 0.34, shadow: 0.55, moon: { dir: [-0.55, 0.75, 0.3], color: 0x9db8ff, power: 0.8 } });
    const [camp, lie, stand, cave, baby] = await Promise.all([s.set('camp', { at: [0, 0, -1.9] }), s.set('sheep_lie'), s.set('sheep_stand'), s.set('stable', { baked: true }), s.set('baby', { rough: 0.8 })]);
    // ---- the cave, lit by itself
    camp.root.visible = lie.root.visible = stand.root.visible = false; sky.group.visible = false; baby.root.visible = false; w.room = s.roomLight([0, 1.1, -0.9], 1, false); sky.group.visible = camp.root.visible = lie.root.visible = stand.root.visible = true; cave.root.visible = false;
    baby.root.position.set(-0.02, 0.5, -1.62); baby.root.rotation.y = Math.PI / 2; baby.root.rotation.order = 'YXZ'; baby.root.rotation.x = 0.0;
    w.mary = put(s, 'mary_young', -0.95, -1.75, to(-0.95, -1.75, 0, -1.55), { clip: 'KneelHold', smile: 0.45 }); w.mary.lean = -0.3; w.joseph = put(s, 'joseph', 0.85, -2.25, to(0.85, -2.25, 0, -1.4), { clip: 'Clasp', smile: 0.2 });
    // ---- the field
    w.flock = []; for (const [x, z, r, k, up] of [[2.5, -3.4, 0.7, 1, 1], [-2.9, -3.7, 2.2, 0.95, 0], [3.6, -5.6, -1, 1, 0], [1.3, -5.4, 2.8, 0.9, 0], [-1.2, -6.4, 0.4, 1, 1], [-4.2, -6.2, 1.4, 1, 0], [4.8, -3.6, 1.9, 0.92, 0], [-0.2, -8.2, 1, 1, 0], [-5.4, -4.2, -0.5, 0.96, 1], [2.6, -8.4, 2, 1, 0]]) { const src = up ? stand : lie, m = src.root.children[0].clone(); m.position.set(x, 0, z); m.rotation.y = r; m.scale.setScalar(k); s.scene.add(m); w.flock.push(m); } lie.root.visible = stand.root.visible = false; s.things.push({ dispose: () => w.flock.forEach((m) => m.removeFromParent()) });
    w.elder = put(s, 'elder', 1.25, -2.35, to(1.25, -2.35, 0, -1.7), { clip: 'Think' }); w.shep = put(s, 'shepherd', -1.25, -2.35, to(-1.25, -2.35, 0, -1.7), { clip: 'Think' });
    const st = await stones(s); w.stones = [st(w.elder), st(w.shep)]; const f = s.keep(flame(0.62)); f.position.set(0, 0.08, -1.9); w.fire = s.point([0, 0.55, -1.85], 0xffba7c, 9, 10); const g = s.keep(glow(0xff7a2c, 1.9, 0.2)); g.position.set(0, 0.35, -1.9); const sp = s.keep(motes(36, [0.7, 2.6, 0.7], { color: 0xffa050, size: 0.012, k: 1.6, rise: 0.7 })); sp.position.set(0, 0.2, -1.9); w.fireStuff = [f, g, sp, camp.root];
    s.ticks.add((dt, t) => { w.fire.intensity = (w.cave ? 0 : 9) * (w.low ?? 1) * flicker(t, 1.5); f.u.k.value = w.low ?? 1; g.u.k.value = 0.2 * (w.low ?? 1) * flicker(t, 1.4); cave.u.flick.value = flicker(t * 0.8, 0.55) - 1; });
    // ---- glory
    w.glory = s.keep(glow(0xffefd0, 15, 0, { hard: 1.5, rays: 0.5 })); w.glory.position.set(0.3, 5.2, -13); w.core = s.keep(glow(0xffffff, 3.6, 0, { hard: 2.4 })); w.core.position.set(0.3, 5, -12.6); w.hosts = Array.from({ length: 26 }, (_, i) => { const o = s.keep(glow(0xfff2d8, 1.1 + (i % 5) * 0.35, 0)); const a = -1.35 + (i / 25) * 2.7; o.position.set(Math.sin(a) * (17 + (i % 3) * 3), 5 + ((i * 7) % 11) * 0.75, -Math.cos(a) * (17 + (i % 4) * 2)); return o; });
    Object.assign(w, { sky, den: cave, baby }); w.mary.root.visible = w.joseph.root.visible = false; s.film.u.glow.value = 0.45; s.view([0, 1.0, 0.35], 0, -0.03, { limY: 1.3, limP: 0.6, fov: 50 }); return w;
  },
  async run(d, w, { audio, stage: s }) {
    const elder = { n: 'الراعي الشيخ', h: w.elder }, shep = { n: 'راعٍ', h: w.shep };
    audio.mix({ night: 1, fire: 1, wind: 0.35, sheep: 0.6 }); audio.play('night'); await d.wait(0.8); await d.open(); await d.wait(1.2);
    await d.think('كنتُ أصغر الرعاة. قالوا لي: احرس النار، ولا تنَم.'); await d.say(elder, 'البرد شديد الليلة. قرّب يديك من النار يا بُنيّ.'); await d.say(shep, 'هل عددتَ الغنم؟');
    await d.seek([{ at: V(2.5, 0.8, -3.4), label: 'خروف', see: () => d.think('واحد…') }, { at: V(-2.9, 0.5, -3.7), label: 'خروف', see: () => d.think('اثنان…') }], { hint: 'اسحب بإصبعك لتنظر حولك، والمس النقاط المضيئة' });
    s.focus(V(0, 0.5, -1.9), 0.8); await d.think('العدّ يجلب النوم. ثقلت عيناي.');
    await d.blink(async () => { w.low = 0.45; w.elder.face.blink = 1; w.elder.nod = 0.25; w.shep.face.blink = 1; w.shep.nod = 0.25; }, { hint: 'اضغط العين لترمش. كل رمشة تمضي بالزمن' });
    await d.wait(0.8); await d.think('خمدت النار. نام الجميع إلا أنا.'); s.focus(V(0.3, 3.2, -13), 0.9);
    await d.blink(async () => { w.elder.face.blink = w.shep.face.blink = 0; w.elder.nod = w.shep.nod = 0; }, { hint: 'ارمِش' }); audio.play('wonder'); audio.mix({ wind: 0.5 }, 2);
    const g0 = w.sky.u.gain.value, L = s.sun.intensity; w.elder.lookAt(w.core); w.shep.lookAt(w.core); s.light(V(0.1, 0.55, -1), new T.Color(0xffe6bd), 0.01);
    await d.tween(3.2, (k) => { w.glory.u.k.value = 0.85 * k; w.core.u.k.value = 2.4 * k; w.sky.u.gain.value = g0 * (1 + 2.6 * k); w.sky.u.tint.value.set(0.74 + 0.36 * k, 0.87 + 0.1 * k, 1.13 - 0.35 * k); s.sun.intensity = 3.4 * k; s.film.u.bloom.value = 0.35 + 0.35 * k; });
    await d.say(HEAVEN, 'لَا تَخَافُوا! فَهَا أَنَا أُبَشِّرُكُمْ بِفَرَحٍ عَظِيمٍ يَكُونُ لِجَمِيعِ الشَّعْبِ:', { ref: 'لوقا ٢: ١٠' }); await d.say(HEAVEN, 'أَنَّهُ وُلِدَ لَكُمُ الْيَوْمَ فِي مَدِينَةِ دَاوُدَ مُخَلِّصٌ هُوَ الْمَسِيحُ الرَّبُّ.', { ref: 'لوقا ٢: ١١' }); await d.say(HEAVEN, 'وَهَذِهِ لَكُمُ الْعَلَامَةُ: تَجِدُونَ طِفْلًا مُقَمَّطًا مُضْجَعًا فِي مِذْوَدٍ', { ref: 'لوقا ٢: ١٢' });
    d.tween(4, (k) => w.hosts.forEach((o, i) => (o.u.k.value = 0.9 * Math.min(1, Math.max(0, k * 2.4 - i * 0.05))))).catch(() => {}); await d.say(HEAVEN, 'الْمَجْدُ لِلهِ فِي الْأَعَالِي، وَعَلَى الْأَرْضِ السَّلَامُ، وَبِالنَّاسِ الْمَسَرَّةُ', { ref: 'لوقا ٢: ١٤', sec: 6.5 });
    await d.tween(3, (k) => { const q = 1 - k; w.glory.u.k.value = 0.85 * q; w.core.u.k.value = 2.4 * q; w.hosts.forEach((o) => (o.u.k.value = 0.9 * q)); w.sky.u.gain.value = g0 * (1 + 2.6 * q); w.sky.u.tint.value.set(0.74 + 0.36 * q, 0.87 + 0.1 * q, 1.13 - 0.35 * q); s.sun.intensity = 3.4 * q + 0.02; s.film.u.bloom.value = 0.35 + 0.35 * q; }); s.light(V(-0.55, 0.75, 0.3), new T.Color(0x9db8ff), L); w.low = 0.8; w.elder.lookAt(null); w.shep.lookAt(w.elder);
    await d.say({ ...shep, gold: true }, 'لِنَذْهَبِ الْآنَ إِلَى بَيْتِ لَحْمٍ وَنَنْظُرْ هَذَا الْأَمْرَ الْوَاقِعَ الَّذِي أَعْلَمَنَا بِهِ الرَّبُّ', { ref: 'لوقا ٢: ١٥' });
    await d.blink(async () => { // ---- Bethlehem
      w.cave = true; [w.elder, w.shep].forEach((h) => (h.root.visible = false)); [...w.fireStuff, ...w.flock, ...w.stones].forEach((o) => (o.visible = false)); w.sky.disc.visible = false; w.den.root.visible = true; w.baby.root.visible = true; for (const h of [w.mary, w.joseph]) h.root.visible = true;
      s.scene.environment = w.room; s.scene.environmentIntensity = 2.4; s.sun.intensity = 0; s.point([-1.35, 1.45, -1.75], 0xffcb98, 9, 8); s.point([-0.7, 1.0, 0.5], 0xffd0a0, 4.5, 6); s.light(V(-0.7, 0.8, 0.1), new T.Color(0xffd8b0), 1.2, 3); s.shadowFloor(0.07, 0.4, 3); s.keep(motes(70, [4, 2.2, 4], { k: 0.5, size: 0.009 })).position.set(0, 0.1, -1.2);
      s.view([0.15, 1.3, 1.25], 0.06, -0.16, { limY: 1.1, limP: 0.5, fov: 48 }); w.mary.lookAt(w.baby.root); w.joseph.lookAt(w.baby.root); audio.mix({ room: 1, fire: 0.18, sheep: 0.25, night: 0.3 }, 1.5); audio.play('wonder');
    }, { min: 0.9, lines: [{ who: { n: '' }, text: 'ركضنا، والقمر معنا.', hush: true, look: false, after: 0.8 }] });
    await d.wait(1.6); await d.say(BOOK, 'وَوَجَدُوا مَرْيَمَ وَيُوسُفَ وَالطِّفْلَ مُضْجَعًا فِي الْمِذْوَدِ.', { ref: 'لوقا ٢: ١٦' });
    await d.seek([{ at: w.joseph, label: 'يوسف', see: () => d.think('رجل متعب. لم يجلس منذ دخلنا.') }, { at: w.mary, label: 'مريم', see: () => d.think('لم تسألنا من نحن. ابتسمت وأفسحت لنا مكانًا.') }]);
    await d.tap({ at: V(0.0, 0.62, -1.6), label: 'الطفل' }); const p0 = s.eye.p.clone(); s.focus(V(-0.02, 0.56, -1.62), 1.6); audio.mix({ room: 1 }, 3); await d.tween(4, (k) => s.eye.p.lerpVectors(p0, V(0.2, 1.2, -0.72), k)); await d.think('طفل مُقمَّط في مذود. كما قيل لنا تمامًا.');
    w.mary.lookAt(s.cam); await d.say(BOOK, 'وَأَمَّا مَرْيَمُ فَكَانَتْ تَحْفَظُ جَمِيعَ هَذَا الْكَلَامِ مُتَفَكِّرَةً بِهِ فِي قَلْبِهَا.', { ref: 'لوقا ٢: ١٩' }); w.mary.lookAt(w.baby.root);
    await d.blink(null, { hint: 'أبقِ عينيك مفتوحتين ما شئت، ثم ارمِش', lines: [{ who: { n: '' }, text: 'لا أريد أن أرمش. أعرف أن الرمشة ستأخذني من هنا.', hush: true, look: false, after: 2.5 }, { who: { n: '' }, text: 'نسيتُ أشياء كثيرة في عمري. لم أنسَ هذا الوجه.', hush: true, look: false, after: 2.5 }] }); await d.fade(1, 0.4);
  },
};
