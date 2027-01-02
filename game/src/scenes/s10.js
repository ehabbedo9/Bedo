import { J, JOHN } from './lib.js';
// The last memory, and the morning after the telling.
export default {
  label: 'خاتمة', title: 'الشاطئ', verse: 'وَلَمَّا كَانَ الصُّبْحُ، وَقَفَ يَسُوعُ عَلَى الشَّاطِئِ', ref: 'يوحنا ٢١: ٤', say: 'وبعد أيام… عند البحيرة، قبل الشروق.', old: ['f3', 0.2, { exposure: 0.9, tint: [1.02, 0.97, 1.0] }], mood: 'shore', next: ['finale'], shots: ['aa', 'ab', 'ac', 'ad', 'ae', 'f4', 'f5'], memory: ['1j', '2j', '3e', '4h', '5a', '6h', '7j', '8b', '9e'],
  async run(d, { audio, stage: s }) {
    const j = J(), u = s.u, wet = { ripple: 0.25, flick: 0.4 }; await s.bring(this.memory); for (const n of this.memory) { const x = s.shots.get(n); if (!s.memory.includes(x)) s.memory.push(x); } const M = this.memory.map((n) => s.shots.get(n)); s.reset(wet); s.weather(['dust', 0.4, [1, 0.8, 0.6]]); s.shot('aa', { z: 1.0, z2: 1.12, look: { ...wet, exposure: 0.85 } }); audio.mix({ water: 0.9, fire: 0.55, birds: 0.2, wind: 0.2 }); audio.play('shore'); audio.soon('finale'); await d.wait(0.8); await d.open(); await d.wait(3);
    await d.say({ ...j, at: s.mark('aa', 0) }, 'هَلُمُّوا تَغَدَّوْا!', { ref: 'يوحنا ٢١: ١٢' }); await d.shot('ab', { mix: 1.8, look: wet }); await d.think('أنكرتُه ثلاث مرات. ومع ذلك أشعل لنا نارًا، وخبز لنا خبزًا.'); await d.tap({ at: s.mark('ab', 0), label: 'النار' }, { hint: 'مدّ يديك إلى الدفء' }); await d.think('لم أقدر أن أرفع عينيّ إليه.');
    await d.blink(async () => { s.shot('ac', { z: 1.0, z2: 1.14, drift: 24, look: { ...wet, exposure: 0.95 } }); }, { hint: 'ارفع عينيك إليه. ارمِش' });
    await d.wait(2.6); await d.say(j, 'يَا سِمْعَانُ بْنَ يُونَا، أَتُحِبُّنِي؟', { ref: 'يوحنا ٢١: ١٦' }); d.film('tears', 0.6, 3).catch(() => {}); await d.wait(1.8); await d.act('أنت تعرف أني أحبك', { low: true });
    await d.say({ n: 'بطرس', gold: true }, 'يَارَبُّ، أَنْتَ تَعْلَمُ كُلَّ شَيْءٍ. أَنْتَ تَعْرِفُ أَنِّي أُحِبُّكَ.', { ref: 'يوحنا ٢١: ١٧' }); await d.blink(async () => { u.tears.value = 0; s.shot('ad', { z: 1.0, z2: 1.12, look: { ripple: 0.25 } }); }, { min: 0.5, hint: 'امسح دموعك. ارمِش' }); await d.wait(1.4);
    await d.say(j, 'ارْعَ غَنَمِي.', { ref: 'يوحنا ٢١: ١٧', sec: 3 }); await d.think('لم يسألني لماذا هربت. سألني إن كنتُ أحبه.'); await d.wait(1.2);
    // ---- everything, once more, behind the lids
    const back = async () => { audio.play('finale', 5, { to: 38 }); const step = 3.4, T0 = d.t, at = (n) => d.until(() => d.t - T0 >= 1.2 + n * step); audio.mix({ water: 0.25 }, 3); await d.wait(1.2); d.drift(true, M); if (d.mem) Object.assign(d.mem, { k: 1, s: step, t: step });
      await at(4.4); await d.say(J(false), 'اذْهَبْ. إِيمَانُكَ قَدْ شَفَاكَ', { ref: 'مرقس ١٠: ٥٢' }); await at(7.05); await d.say(J(false), 'يَا أَبَتَاهُ، اغْفِرْ لَهُمْ، لِأَنَّهُمْ لَا يَعْلَمُونَ مَاذَا يَفْعَلُونَ', { ref: 'لوقا ٢٣: ٣٤' }); await at(8.55); await d.say(J(false), 'يَا مَرْيَمُ', { ref: 'يوحنا ٢٠: ١٦' }); await at(9.15); d.drift(false); await d.wait(0.6);
      s.shot('ae', { z: 1.0, z2: 1.14, drift: 26, look: { ripple: 0.25 } }); s.weather(['dust', 0.9, [1, 0.8, 0.5]]); audio.mix({ water: 0.6, birds: 0.9 }, 3); };
    await d.blink(back, { hint: 'أغمِض عينيك للمرة الأخيرة', lines: [] }); await d.wait(3.4); await d.say(j, 'وَهَا أَنَا مَعَكُمْ كُلَّ الْأَيَّامِ إِلَى انْقِضَاءِ الدَّهْرِ', { ref: 'متى ٢٨: ٢٠', sec: 6 }); await d.wait(2.4);
    // ---- the fire is out, the morning is here, and the story needs someone to carry it
    await d.blink(async () => { s.weather(['dust', 0.5, [1, 0.8, 0.6]]); s.shot('f4', { z: 1.0, z2: 1.12, drift: 24 }); audio.mix({ birds: 0.7, wind: 0.35 }, 3); }, { min: 1.1, hint: 'ارمِش' }); await d.wait(2.4); await d.say(JOHN, 'رأيتَه الآن… كما رأيناه.', { sec: 4 }); await d.wait(0.6); await d.say(J(false), 'طُوبَى لِلَّذِينَ آمَنُوا وَلَمْ يَرَوْا', { ref: 'يوحنا ٢٠: ٢٩' });
    await d.tap({ at: s.mark('f4', 0), label: 'خُذ السراج' }, { hint: 'مدّ يديك' }); await d.say(JOHN, 'والآن… أنتَ الشاهد.'); audio.swell(9, 3);
    await d.blink(async () => { s.shot('f5', { z: 1.0, z2: 1.16, drift: 40 }); }, { min: 1.4, hint: 'ارمِش' }); await d.wait(2.4); await d.say(J(false), 'فَلْيُضِئْ نُورُكُمْ هَكَذَا قُدَّامَ النَّاسِ', { ref: 'متى ٥: ١٦' }); await d.wait(1.4); await d.think('كنتَ هناك. رأيتَ بعيونهم. والآن افتح عينيك.', { sec: 6.5 }); await d.wait(3); await d.fade(1, 5);
  },
};
