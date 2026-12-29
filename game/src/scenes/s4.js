import { J, inner } from './lib.js';
export default {
  title: 'الجبل', verse: 'وَلَمَّا رَأَى الْجُمُوعَ صَعِدَ إِلَى الْجَبَلِ', ref: 'متى ٥: ١', say: 'كان يجلس، فنجلس حوله، وننسى الجوع والوقت.', old: ['f1', 0.7, { exposure: 0.82 }], mood: 'hill', next: ['calm'], shots: ['4a', '4b', '4c', '4d', '4e', '4f', '4g', '4h', '4i'],
  async run(d, { audio, stage: s }) {
    const j = J(), back = () => d.shot('4a', { mix: 1.2, z: 1.06 }); s.reset(); s.weather(['dust', 0.7, [1, 0.84, 0.55]]); s.shot('4a', { z: 1.0, z2: 1.12 }); audio.mix({ wind: 0.6, birds: 0.45, crowd: 0.35 }); audio.play('hill'); await d.wait(0.6); await d.open(); await d.wait(2);
    await d.think('جلس على صخرة، لا على كرسي معلّم. وسكت الناس من تلقاء أنفسهم.'); audio.mix({ wind: 0.6, birds: 0.35, crowd: 0.08 }, 3);
    // Each face has its word: we see the face, then hear what he says to it, then see what the word did.
    const face = (shot, thought, line, ref, then) => async () => { await d.shot(shot, { mix: 1.1 }); await d.think(thought); await d.shot('4b', { mix: 1 }); await d.say(j, line, { ref }); await d.shot(then ?? shot, { mix: 1.1, z: 1.14 }); await d.wait(1.6); await back(); };
    await d.seek([
      { at: s.mark('4a', 0), label: 'شيخ فقير', see: face('4c', 'لا يملك غير عصاه وثوب واحد.', 'طُوبَى لِلْمَسَاكِينِ بِالرُّوحِ، لِأَنَّ لَهُمْ مَلَكُوتَ السَّمَاوَاتِ.', 'متى ٥: ٣') },
      { at: s.mark('4a', 1), label: 'امرأة تبكي', see: face('4d', 'دفنت ابنها هذا الربيع. لم تكلّم أحدًا منذ ذلك اليوم.', 'طُوبَى لِلْحَزَانَى، لِأَنَّهُمْ يَتَعَزَّوْنَ.', 'متى ٥: ٤') },
      { at: s.mark('4a', 2), label: 'طفل', see: face('4e', 'جاء وحده، وجلس في الصف الأول.', 'طُوبَى لِلْأَنْقِيَاءِ الْقَلْبِ، لِأَنَّهُمْ يُعَايِنُونَ اللهَ.', 'متى ٥: ٨') },
      { at: s.mark('4a', 3), label: 'أخَوان متخاصمان', see: face('4f', 'أخَوان، يقف كل منهما وظهره للآخر.', 'طُوبَى لِصَانِعِي السَّلَامِ، لِأَنَّهُمْ أَبْنَاءَ اللهِ يُدْعَوْنَ.', 'متى ٥: ٩', '4g') },
    ], { hint: 'انظر في وجوه الناس. لكل وجه كلمة' });
    await d.blink(async () => { s.shot('4h', { z: 1.0, z2: 1.12 }); }, { min: 0.4, hint: 'ارمِش' }); audio.swell(3.4); await d.wait(4); await d.say(J(false), 'دَعُوا الْأَوْلَادَ يَأْتُونَ إِلَيَّ وَلَا تَمْنَعُوهُمْ', { ref: 'مرقس ١٠: ١٤' }); await d.think('ضحك الصغير. وضحك هو أيضًا.'); d.keep('s4'); await d.wait(1.2);
    await d.shot('4b', { mix: 1.6, z: 1.14 }); await d.think('كأنه يقرأ ما في القلوب، ثم يقوله بصوت هادئ.');
    await d.blink(async () => { s.shot('4i', { z: 1.0, z2: 1.14, drift: 22 }); s.weather(['dust', 0.6, [1, 0.66, 0.34]]); }, { min: 0.6, hint: 'ارمِش' }); audio.play('calm', 6, { to: 26 });
    await d.wait(1.6); await d.think('مالت الشمس، ولم يقم أحد.'); await d.say(j, 'أَنْتُمْ نُورُ الْعَالَمِ. لَا يُمْكِنُ أَنْ تُخْفَى مَدِينَةٌ مَوْضُوعَةٌ عَلَى جَبَلٍ،', { ref: 'متى ٥: ١٤' }); await d.say(j, 'فَلْيُضِئْ نُورُكُمْ هَكَذَا قُدَّامَ النَّاسِ', { ref: 'متى ٥: ١٦' });
    await d.blink(null, { hint: 'أطِل النظر، ثم ارمِش', lines: [inner('قال: أنتم. وكان ينظر إليّ أنا.', 2)] }); await d.fade(1, 0.4);
  },
};
