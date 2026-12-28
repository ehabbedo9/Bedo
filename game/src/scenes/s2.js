import { V, put, to, J, HEAVEN, T } from './lib.js'; import { glow, shallows, shaft, dove, motes } from '../engine/fx.js';
export default {
  title: 'النهر', verse: 'حِينَئِذٍ جَاءَ يَسُوعُ مِنَ الْجَلِيلِ إِلَى الْأُرْدُنِّ إِلَى يُوحَنَّا لِيَعْتَمِدَ مِنْهُ.', ref: 'متى ٣: ١٣', cast: ['jesus', 'baptist', 'woman', 'elder_lo', 'shepherd_lo', 'boy'],
  async load({ stage: s }) {
    const w = { s }, sky = await s.sky('lakeside', { yaw: 1.15, sun: 0.5, env: 1.5 }); w.sky = sky;
    w.bap = put(s, 'baptist', -0.35, -3.7, 0.25, { clip: 'Stand', y: -0.78 }); w.j = put(s, 'jesus', 3.4, -1.9, -1.2, { clip: 'Clasp', mantle: 0x70402f }); w.bap.cloth.userData.u.wet.value = 0.98;
    w.crowd = [put(s, 'woman', -2.35, -2.2, to(-2.35, -2.2, -0.35, -3.7), { clip: 'Clasp' }), put(s, 'elder_lo', -3.0, -2.9, to(-3, -2.9, -0.35, -3.7), { clip: 'Stand' }), put(s, 'boy', -1.75, -1.75, to(-1.75, -1.75, -0.35, -3.7), { clip: 'Stand' }), put(s, 'shepherd_lo', 2.5, -2.6, to(2.5, -2.6, -0.35, -3.7), { clip: 'Clasp' })];
    w.water = s.keep(shallows({ sky, at: [0, -6.0], r: 6.4, sun: sky.sun?.dir })); w.water.ring(0, -0.35, -3.7, 0.55);
    w.shaft = s.keep(shaft(0xfff0cf, 1.5, 15, 0)); w.shaft.position.set(0.35, 6.8, -3.75); w.glow = s.keep(glow(0xfff1d6, 13, 0, { hard: 1.6, rays: 0.4 })); w.glow.position.set(0.35, 9, -12); w.dove = s.keep(dove()); w.dove.position.set(0.35, 9, -8); w.dove.visible = false;
    s.light(sky.sun.dir, sky.sun.color, sky.sun.power * 0.75, 6); s.aim(V(0, 0.4, -3.2)); s.view([0, 1.62, 0.2], 0.0, -0.05, { limY: 1.3, limP: 0.5, fov: 46 }); return w;
  },
  async run(d, w, { audio, stage: s }) {
    const j = J(w.j), bap = { n: 'يوحنا', h: w.bap }, sh = (x, z) => -0.8 * T.MathUtils.smoothstep(-z, 2.2, 3.5);
    audio.mix({ water: 1, birds: 0.7, wind: 0.25, crowd: 0.2 }); audio.play('river'); await d.wait(0.6); await d.open(); await d.wait(1.4);
    await d.think('مشيتُ يومين لأسمع الرجل الذي يصرخ في البرية.'); await d.say(bap, 'توبوا! هيّئوا الطريق!'); await d.think('ثم سكت فجأة، ونظر خلفي.');
    w.bap.lookAt(w.j); w.crowd.forEach((h) => h.lookAt(w.j)); await d.tap({ at: w.j, label: 'من هذا؟' }, { hint: 'التفِت' });
    await d.say({ ...bap, gold: true, voice: 'word' }, 'هُوَذَا حَمَلُ اللهِ الَّذِي يَرْفَعُ خَطِيَّةَ الْعَالَمِ!', { ref: 'يوحنا ١: ٢٩', look: false }); w.j.groundY = sh; s.focus(w.j, 1.4); w.j.lookAt(w.bap); let ar = false; w.j.walkTo(0.42, -3.6, { stop: 'Clasp', face: V(-0.35, 0, -3.7) }).then(() => (ar = true));
    await d.wait(1.2); await d.think('كان يمشي كمن يعرف إلى أين يذهب.', { look: false }); s.ticks.add(() => { const p = w.j.root.position; if (p.y < -0.1) { w.water.ring(1, p.x, p.z, 0.7); w.j.cloth.userData.u.wet.value = Math.max(w.j.cloth.userData.u.wet.value, -p.y + 0.16); } }); await d.until(() => ar, 14); w.bap.lookAt(w.j);
    await d.say({ ...bap, gold: true }, 'أَنَا مُحْتَاجٌ أَنْ أَعْتَمِدَ مِنْكَ، وَأَنْتَ تَأْتِي إِلَيَّ!', { ref: 'متى ٣: ١٤' }); await d.say(j, 'اسْمَحِ الْآنَ، لِأَنَّهُ هَكَذَا يَلِيقُ بِنَا أَنْ نُكَمِّلَ كُلَّ بِرٍّ', { ref: 'متى ٣: ١٥' });
    w.bap.faceTo(w.j.root.position); w.bap.arm('Right', [-0.12, 1.42, 0.62]); w.bap.arm('Left', [0.16, 1.2, 0.6]); s.focus(V(0.2, 0.5, -4.2)); await d.wait(1.6);
    await d.blink(async () => { w.j.root.position.y = -1.95; w.j.cloth.userData.u.wet.value = 3; w.j.play('Clasp', 0); w.j.lookAt(null); w.bap.arm('Right', [-0.05, 0.85, 0.5]); w.bap.lean = 0.35; audio.splash(1); audio.mix({ water: 1.2 }, 0.4); }, { min: 0.7 });
    w.water.ring(2, 0.42, -3.6, 1.4); await d.wait(1.5); audio.splash(0.8); w.bap.arm('Right', [-0.1, 1.35, 0.6]); w.bap.lean = 0.05; w.j.face.blink = 1; await d.tween(2.4, (k) => (w.j.root.position.y = -1.95 + 1.15 * k)); w.water.ring(2, 0.42, -3.6, 0.5); await d.wait(0.5); w.bap.arm('Right', null); w.bap.arm('Left', null);
    audio.play('wonder'); audio.mix({ water: 0.3 }, 2); w.dove.visible = true; s.focus(V(0.35, 3.4, -5), 0.9); w.j.face.blink = 0; w.j.lookAt(V(0.5, 7, -3)); w.crowd.forEach((h) => h.lookAt(V(0.35, 6, -6)));
    await d.tween(3, (k) => { w.shaft.u.k.value = 0.5 * k; w.glow.u.k.value = 0.6 * k; s.film.u.bloom.value = 0.35 + 0.25 * k; s.film.u.exposure.value = 1 + 0.1 * k; }); d.tween(6, (k) => { const a = (1 - k) * 5; w.dove.position.set(0.5 + Math.sin(a) * 1.5 * (1 - k), 7.4 - 5.65 * k, -4.4 - 2.4 * (1 - k)); w.dove.rotation.y = a * 0.7 + 0.4; }, (x) => x).catch(() => {});
    await d.wait(2.4); await d.say(HEAVEN, 'هَذَا هُوَ ابْنِي الْحَبِيبُ الَّذِي بِهِ سُرِرْتُ', { ref: 'متى ٣: ١٧', sec: 6 }); s.focus(w.j, 1); await d.tween(3, (k) => { w.shaft.u.k.value = 0.5 * (1 - k); w.glow.u.k.value = 0.6 * (1 - k); w.dove.position.y = 1.75 + k * 5; w.dove.position.z = -4.4 - k * 5; }); w.dove.visible = false; audio.mix({ water: 1, birds: 0.6, wind: 0.25 }, 3); audio.play('river');
    w.crowd.forEach((h) => h.lookAt(w.j)); w.j.lookAt(s.cam); ar = false; w.j.walkTo(0.62, -1.25, { stop: 'Clasp', face: V(0, 0, 0.2) }).then(() => (ar = true)); await d.until(() => ar, 12); w.j.face.smile = 0.5; s.focus(w.j, 1.8); await d.wait(1.2); await d.think('مرّ بي. نظر إليّ، كأنه يعرف اسمي.');
    await d.blink(null, { hint: 'انظر إليه، ثم ارمِش', lines: [{ who: { n: '' }, text: 'الماء يقطر من ثوبه. وأنا نسيتُ لماذا جئت.', hush: true, look: false, after: 2.5 }] }); await d.fade(1, 0.4);
  },
};
