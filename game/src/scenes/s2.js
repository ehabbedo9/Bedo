import { J, HEAVEN, inner } from './lib.js';
export default {
  title: 'النهر', verse: 'حِينَئِذٍ جَاءَ يَسُوعُ مِنَ الْجَلِيلِ إِلَى الْأُرْدُنِّ إِلَى يُوحَنَّا لِيَعْتَمِدَ مِنْهُ.', ref: 'متى ٣: ١٣', say: 'ثلاثون سنة من الصمت… ثم جاء إلى النهر.', old: ['f1', 0.9, { exposure: 0.94 }], mood: 'river', next: ['wonder'], shots: ['2a', '2b', '2c', '2d', '2e', '2f', '2g', '2h', '2i', '2j'],
  async run(d, { audio, stage: s }) {
    const j = J(), bap = { n: 'يوحنا', on: true }, wet = { ripple: 0.6 }; s.reset(wet); s.weather(['dust', 0.5, [1, 0.86, 0.6]]); s.shot('2a');
    audio.mix({ water: 1, birds: 0.7, wind: 0.25, crowd: 0.2 }); audio.play('river'); await d.wait(0.6); await d.open(); await d.wait(1.6);
    await d.think('مشيتُ يومين لأسمع الرجل الذي يصرخ في البرية.'); await d.shot('2b', { mix: 1.2 }); await d.say(bap, 'توبوا! هيّئوا الطريق!'); await d.shot('2c', { mix: 0.9 }); await d.think('ثم سكت فجأة، ونظر خلفي.');
    await d.tap({ at: s.mark('2c', 0), label: 'من هذا؟' }, { hint: 'التفِت' }); audio.swell(20, 3); await d.shot('2d', { mix: 1.2, z: 1.02, z2: 1.2 }); await d.wait(1);
    await d.say({ ...bap, on: false, gold: true, voice: 'word' }, 'هُوَذَا حَمَلُ اللهِ الَّذِي يَرْفَعُ خَطِيَّةَ الْعَالَمِ!', { ref: 'يوحنا ١: ٢٩' }); await d.wait(0.8); await d.think('كان يمشي كمن يعرف إلى أين يذهب.'); await d.wait(1);
    await d.shot('2e', { mix: 1.8 }); await d.wait(0.6); await d.say({ n: 'يوحنا', gold: true, at: [0.35, 0.4] }, 'أَنَا مُحْتَاجٌ أَنْ أَعْتَمِدَ مِنْكَ، وَأَنْتَ تَأْتِي إِلَيَّ!', { ref: 'متى ٣: ١٤' }); await d.shot('2f'); await d.say(j, 'اسْمَحِ الْآنَ، لِأَنَّهُ هَكَذَا يَلِيقُ بِنَا أَنْ نُكَمِّلَ كُلَّ بِرٍّ', { ref: 'متى ٣: ١٥' });
    await d.shot('2g', { mix: 1.6, z: 1.04, z2: 1.16, drift: 8 }); audio.splash(0.5); await d.wait(2.6); await d.blink(async () => { audio.splash(1); audio.mix({ water: 1.2 }, 0.4); s.weather(['drop', 0.5, [0.9, 0.85, 0.75]], ['dust', 0.5, [1, 0.86, 0.6]]); s.shot('2h', { z: 1.16, z2: 1.04, drift: 10 }); }, { min: 1.1 });
    audio.splash(0.8); audio.play('wonder', 2.5, { to: 9 }); audio.mix({ water: 0.3 }, 2); await d.wait(4.2); s.weather(['dust', 0.7, [1, 0.9, 0.7]]); await d.shot('2i', { mix: 2.4, z: 1.25, z2: 1.02, drift: 12 }); await d.wait(1.8);
    await d.say(HEAVEN, 'هَذَا هُوَ ابْنِي الْحَبِيبُ الَّذِي بِهِ سُرِرْتُ', { ref: 'متى ٣: ١٧', sec: 6 }); await d.wait(1.2); audio.mix({ water: 1, birds: 0.6, wind: 0.25 }, 3); audio.play('river', 5, { to: 9 });
    await d.shot('2j', { mix: 2, z: 1.0, z2: 1.16 }); await d.wait(1.6); await d.think('مرّ بي. نظر إليّ، كأنه يعرف اسمي.'); d.keep('s2'); await d.blink(null, { hint: 'انظر إليه، ثم ارمِش', lines: [inner('الماء يقطر من ثوبه. وأنا نسيتُ لماذا جئت.')] }); await d.fade(1, 0.4);
  },
};
