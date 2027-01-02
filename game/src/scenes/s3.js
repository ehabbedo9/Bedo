import { J, BOOK, inner } from './lib.js';
export default {
  title: 'العاصفة', verse: 'فَحَدَثَ نَوْءُ رِيحٍ عَظِيمٌ، فَكَانَتِ الْأَمْوَاجُ تَضْرِبُ إِلَى السَّفِينَةِ حَتَّى صَارَتْ تَمْتَلِئُ.', ref: 'مرقس ٤: ٣٧', say: 'كنتُ معه في السفينة تلك الليلة.', old: ['f1', 0.8, { exposure: 0.88 }], mood: 'storm', next: ['calm'], shots: ['3a', '3b', '3c', '3d', '3e', '3f', '3g'],
  async run(d, { audio, stage: s }) {
    const j = J(), pet = { n: 'بطرس', on: true }, an = { n: 'أندراوس' }; const bolt = (k = 1) => { audio.thunder(k); const e = s.u.exposure.value; d.tween(0.6, (x) => (s.u.exposure.value = e * (1 + 0.8 * k * (1 - x) ** 2)), (x) => x).catch(() => {}); };
    s.reset({ ripple: 0.8 }); s.weather(['rain', 0.55, [0.62, 0.72, 0.85]]); s.sway = 5; s.shake = 0.6; s.shot('3a'); audio.mix({ gale: 1, waves: 1, rain: 1 }, 1); audio.play('storm'); audio.soon('calm'); await d.wait(0.6); await d.open(); bolt(0.7); await d.wait(1);
    await d.say(pet, 'تمسّك! الموج يدخل علينا!'); await d.think('صيادون منذ الصغر، ولم نرَ البحر هكذا.');
    await d.seek([{ at: s.mark('3a', 0), label: 'الماء يعلو', see: async () => { audio.splash(1); await d.shot('3b', { mix: 0.6 }); await d.say(an, 'السفينة تمتلئ! لن تحتمل طويلًا!'); await d.shot('3a', { mix: 0.7 }); } }, { at: s.mark('3a', 1), label: 'المؤخَّر', see: async () => { bolt(0.6); await d.shot('3c', { mix: 1 }); await d.say(BOOK, 'وَكَانَ هُوَ فِي الْمُؤَخَّرِ عَلَى وِسَادَةٍ نَائِمًا.', { ref: 'مرقس ٤: ٣٨' }); await d.wait(0.6); await d.shot('3a', { mix: 0.7 }); } }]);
    await d.shot('3c', { mix: 0.9, z: 1.1 }); await d.think('كيف ينام؟ كيف ينام الآن؟'); await d.tap({ at: s.mark('3c', 0), label: 'أيقِظه' }); await d.say({ n: 'أنت', gold: true }, 'يَا مُعَلِّمُ، أَمَا يَهُمُّكَ أَنَّنَا نَهْلِكُ؟', { ref: 'مرقس ٤: ٣٨' }); bolt(1);
    await d.blink(async () => { s.shot('3d', { z: 1.02, z2: 1.14, drift: 9 }); }); await d.wait(1.3); bolt(0.8); await d.say(j, 'اسْكُتْ! اِبْكَمْ!', { ref: 'مرقس ٤: ٣٩', sec: 3.4 }); audio.mix({ waves: 0.25, wind: 0.2 }, 2.5); audio.play('silence');
    await d.tween(4.5, (k) => { s.sway = 5 - 4 * k; s.shake = 0.6 * (1 - k); for (const a of s.air) a.k = 0.55 * Math.max(0, 1 - k * 1.8); }); s.weather();
    await d.blink(async () => { s.shot('3g', { z: 1.02, z2: 1.14, drift: 20, look: { ripple: 0.35 } }); s.weather(['dust', 0.4, [1, 0.82, 0.55]]); }, { min: 1.2 }); await d.wait(1.4); await d.say(BOOK, 'فَسَكَنَتِ الرِّيحُ وَصَارَ هُدُوءٌ عَظِيمٌ.', { ref: 'مرقس ٤: ٣٩' }); audio.play('calm', 4); audio.swell(5.5, 3); await d.wait(2.6);
    await d.shot('3e', { mix: 2.4, look: { ripple: 0.35 } }); await d.wait(2.2); await d.say(j, 'مَا بَالُكُمْ خَائِفِينَ هَكَذَا؟ كَيْفَ لَا إِيمَانَ لَكُمْ؟', { ref: 'مرقس ٤: ٤٠' }); d.keep('s3'); await d.wait(0.8); await d.shot('3f', { look: { ripple: 0.35 } }); await d.say({ ...pet, gold: true }, 'مَنْ هُوَ هَذَا؟ فَإِنَّ الرِّيحَ أَيْضًا وَالْبَحْرَ يُطِيعَانِهِ!', { ref: 'مرقس ٤: ٤١' }); await d.shot('3e', { mix: 1.8, z: 1.12, look: { ripple: 0.35 } });
    await d.blink(null, { hint: 'اسمع السكون، ثم ارمِش', lines: [inner('خفتُ من البحر. ثم خفتُ أكثر حين سكت.')] }); await d.fade(1, 0.4);
  },
};
