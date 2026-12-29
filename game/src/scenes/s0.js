import { V, put, to, T, stones, hearth } from './lib.js'; import { motes, mist, bokeh } from '../engine/fx.js'; import { meadow } from '../engine/green.js';
// The frame of the whole story: John, very old, by a small fire at dusk, tells it to whoever sits down beside him.
export default {
  label: 'تمهيد', title: 'العجوز', verse: 'الَّذِي سَمِعْنَاهُ، الَّذِي رَأَيْنَاهُ بِعُيُونِنَا، الَّذِي شَاهَدْنَاهُ، وَلَمَسَتْهُ أَيْدِينَا', ref: 'يوحنا الأولى ١: ١', mood: 'title', cast: ['elder'],
  async load({ stage: s }) {
    const w = { s }, sky = await s.sky('qwantani_dusk_2', { yaw: -1.8, gain: 0.30, tint: [1.0, 0.95, 1.02], sat: 1.05, env: 0.75, shadow: 0.5, moon: { dir: [-0.45, 0.6, 0.35], color: 0x9fb4e8, power: 0.7 } }); w.sky = sky;
    w.old = put(s, 'elder', 0.42, -2.75, to(0.42, -2.75, 0.02, -0.4), { clip: 'Think', robe: 0x9a8d74, mantle: 0x3d4652, stripe: 0.15, sorrow: 0.35, smile: 0.25 }); w.old.lookAt(null); const st = await stones(s); st(w.old, 1.5); w.fire = await hearth(s, [-0.25, 0, -1.95], { k: 0.55, power: 4.2 });
    w.green = await meadow(s, [{ n: 460, x: [-9, 9], z: [-12, 0.8], mix: { 0: 5, 1: 4, 2: 1.4, 3: 1.6, 5: 1 }, size: [0.65, 1.1], tint: 0xc9b493, clear: [[0.42, -2.75, 0.75], [-0.25, -1.95, 0.8], [0, 0.2, 0.9]] }, { n: 160, x: [-24, 24], z: [-28, -11], mix: { 0: 4, 1: 4, 6: 0.8 }, size: [1.2, 1.9], tint: 0xb09c84 }], { seed: 15, wind: 0.6 });
    s.keep(mist(12, [30, 1.1, 12], { color: 0x9a86a0, k: 0.20, size: 9 })).position.set(0, 0.2, -12); s.keep(motes(40, [7, 2.4, 6], { color: 0xffd0a0, size: 0.009, k: 0.5 })).position.set(0, 0.2, -3); s.keep(bokeh(12, { color: 0xffb478, k: 0.09 }), s.cam); s.soften(0.25, 0xffc89a); s.aim(V(0, 0.4, -2.5)); s.film.u.shadowT.value.set(0.9, 0.96, 1.14); s.film.u.hazeC.value.set(1, 0.78, 0.7);
    s.view([0, 1.06, 0.1], -0.10, 0.02, { limY: 1.2, limP: 0.5, fov: 44 }); return w;
  },
  async run(d, w, { audio, stage: s }) {
    const john = { n: 'يوحنا', h: w.old }; audio.mix({ night: 0.5, fire: 0.8, wind: 0.35 }); audio.play('title'); await d.wait(0.6); await d.open(); s.focus(w.old, 0.6); await d.wait(2.4); w.old.lookAt(s.cam);
    await d.say(john, 'اقترب يا بُنيّ. لم يعد بصري كما كان.'); await d.wait(0.6); d.keep('s0'); w.old.lookAt(null); await d.say(john, 'لكنني كلما أغمضتُ عينيّ… رأيتُه.'); w.old.face.blink = 1; await d.wait(1.6); w.old.face.blink = 0; w.old.lookAt(s.cam);
    await d.say(john, 'اسمي يوحنا. مشيتُ معه، وأكلتُ معه، وأسندتُ رأسي إلى صدره.'); w.old.face.smile = 0.6; await d.wait(0.5); await d.say(john, 'أغمِض عينيك معي… وسأُريك ما رأيناه.'); w.old.face.blink = 1;
    audio.swell(6.5, 3); await d.hold(4.6, null, { hint: 'اضغط العين واتركها مغمضة' }); audio.mix({ night: 0.3 }, 2); await d.fade(1, 0.5);
  },
};
