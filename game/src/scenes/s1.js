import { BOOK, HEAVEN, inner } from './lib.js';
export default {
  title: 'المذود', verse: 'وَأَضْجَعَتْهُ فِي الْمِذْوَدِ، إِذْ لَمْ يَكُنْ لَهُمَا مَوْضِعٌ فِي الْمَنْزِلِ.', ref: 'لوقا ٢: ٧', say: 'هذه الليلة حكاها لي راعٍ عجوز، وهو يبكي.', old: ['f1', 1], mood: 'night', next: ['wonder', 'birth'], shots: ['1a', '1b', '1c', '1d', '1e', '1f', '1g', '1h', '1i', '1j', '1k'],
  async run(d, { audio, stage: s }) {
    const elder = { n: 'الراعي الشيخ', at: [0.25, 0.4] }, shep = { n: 'راعٍ', at: [0.75, 0.4] }, night = { flick: 1 }; s.reset(night); s.weather(['ember', 0.9, [1, 0.5, 0.18]]); s.shot('1a');
    audio.mix({ night: 1, fire: 1, wind: 0.35, sheep: 0.6 }); audio.play('night'); audio.soon('wonder', 'birth'); await d.wait(0.6); await d.open(); await d.wait(1.6);
    await d.think('كنتُ أصغر الرعاة. قالوا لي: احرس النار، ولا تنَم.'); await d.say(elder, 'البرد شديد الليلة. قرّب يديك من النار يا بُنيّ.'); await d.say(shep, 'هل عددتَ الغنم؟'); s.weather(); await d.shot('1b');
    await d.seek([{ at: s.mark('1b', 0), label: 'خروف', see: () => d.think('واحد…') }, { at: s.mark('1b', 1), label: 'خروف', see: () => d.think('اثنان…') }], { hint: 'اسحب بإصبعك لتنظر حولك، والمس النقاط المضيئة' });
    s.weather(['ember', 0.7, [1, 0.5, 0.18]]); await d.shot('1a', { z: 1.12 }); await d.think('العدّ يجلب النوم. ثقلت عيناي.');
    await d.blink(async () => { s.shot('1c', { look: { flick: 0.7 } }); s.weather(['ember', 0.3, [1, 0.45, 0.15]]); }, { hint: 'اضغط العين لترمش. كل رمشة تمضي بالزمن' });
    await d.wait(1); await d.think('خمدت النار. نام الجميع إلا أنا.');
    await d.blink(async () => { s.weather(); s.shot('1d', { z: 1.02, z2: 1.12, drift: 22, look: { exposure: 0.2, flick: 0 } }); }, { hint: 'ارمِش' }); audio.play('wonder', 3, { to: 28 }); audio.mix({ wind: 0.5 }, 2); s.weather(['dust', 0.7, [1, 0.78, 0.45]]); await d.film('exposure', 1, 4.2);
    await d.say(HEAVEN, 'لَا تَخَافُوا! فَهَا أَنَا أُبَشِّرُكُمْ بِفَرَحٍ عَظِيمٍ يَكُونُ لِجَمِيعِ الشَّعْبِ:', { ref: 'لوقا ٢: ١٠' }); await d.say(HEAVEN, 'أَنَّهُ وُلِدَ لَكُمُ الْيَوْمَ فِي مَدِينَةِ دَاوُدَ مُخَلِّصٌ هُوَ الْمَسِيحُ الرَّبُّ.', { ref: 'لوقا ٢: ١١' }); await d.say(HEAVEN, 'وَهَذِهِ لَكُمُ الْعَلَامَةُ: تَجِدُونَ طِفْلًا مُقَمَّطًا مُضْجَعًا فِي مِذْوَدٍ', { ref: 'لوقا ٢: ١٢' });
    s.shot('1e', { mix: 3, z: 1.22, z2: 1.02, drift: 14 }); audio.swell(3.6); await d.wait(4.8); await d.say(HEAVEN, 'الْمَجْدُ لِلهِ فِي الْأَعَالِي، وَعَلَى الْأَرْضِ السَّلَامُ، وَبِالنَّاسِ الْمَسَرَّةُ', { ref: 'لوقا ٢: ١٤', sec: 6.5 }); await d.wait(1.2);
    s.weather(['ember', 0.5, [1, 0.5, 0.18]]); await d.shot('1f', { mix: 2, look: night }); await d.wait(0.6); await d.say({ n: 'راعٍ', on: true, gold: true }, 'لِنَذْهَبِ الْآنَ إِلَى بَيْتِ لَحْمٍ وَنَنْظُرْ هَذَا الْأَمْرَ الْوَاقِعَ الَّذِي أَعْلَمَنَا بِهِ الرَّبُّ', { ref: 'لوقا ٢: ١٥' });
    await d.blink(async () => { s.shot('1g', { look: { flick: 0.5 } }); s.weather(['dust', 0.5, [1, 0.72, 0.4]]); audio.mix({ room: 1, fire: 0.18, sheep: 0.25, night: 0.3 }, 1.5); audio.play('birth', 3); }, { min: 0.9, lines: [inner('ركضنا، والقمر معنا.', 0.8)] });
    await d.wait(1.8); await d.say(BOOK, 'وَوَجَدُوا مَرْيَمَ وَيُوسُفَ وَالطِّفْلَ مُضْجَعًا فِي الْمِذْوَدِ.', { ref: 'لوقا ٢: ١٦' }); const lamp = { flick: 0.5 };
    await d.seek([{ at: s.mark('1g', 1), label: 'يوسف', see: async () => { await d.shot('1i', { look: lamp }); await d.think('رجل متعب. لم يجلس منذ دخلنا.'); await d.shot('1g', { look: lamp }); } }, { at: s.mark('1g', 0), label: 'مريم', see: async () => { await d.shot('1h', { look: lamp }); await d.think('لم تسألنا من نحن. ابتسمت وأفسحت لنا مكانًا.'); await d.wait(0.8); await d.shot('1g', { look: lamp }); } }]);
    await d.tap({ at: s.mark('1g', 2), label: 'الطفل' }); audio.mix({ room: 1 }, 3); audio.swell(9, 4); await d.shot('1j', { mix: 2.4, look: lamp }); await d.wait(1.8); await d.think('طفل مُقمَّط في مذود. كما قيل لنا تمامًا.'); d.keep('s1'); await d.wait(1.4);
    await d.shot('1k', { mix: 2, look: lamp }); await d.say(BOOK, 'وَأَمَّا مَرْيَمُ فَكَانَتْ تَحْفَظُ جَمِيعَ هَذَا الْكَلَامِ مُتَفَكِّرَةً بِهِ فِي قَلْبِهَا.', { ref: 'لوقا ٢: ١٩' });
    await d.blink(null, { hint: 'أبقِ عينيك مفتوحتين ما شئت، ثم ارمِش', lines: [inner('لا أريد أن أرمش. أعرف أن الرمشة ستأخذني من هنا.'), inner('نسيتُ أشياء كثيرة في عمري. لم أنسَ هذا الوجه.')] }); await d.fade(1, 0.4);
  },
};
