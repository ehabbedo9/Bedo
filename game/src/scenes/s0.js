import { JOHN } from './lib.js';
// The frame of the whole story: John, very old, by a small fire at dusk, tells it to whoever sits down beside him.
export default {
  label: 'تمهيد', title: 'العجوز', verse: 'الَّذِي سَمِعْنَاهُ، الَّذِي رَأَيْنَاهُ بِعُيُونِنَا، الَّذِي شَاهَدْنَاهُ، وَلَمَسَتْهُ أَيْدِينَا', ref: 'يوحنا الأولى ١: ١', mood: 'home', shots: ['f1', 'f2'],
  async run(d, { audio, stage: s }) {
    audio.mix({ night: 0.45, fire: 0.8, wind: 0.35 }); audio.play('home'); await d.title(this, 5); s.reset({ flick: 1 }); s.weather(['ember', 0.8, [1, 0.55, 0.2]], ['dust', 0.15, [1, 0.8, 0.6]]); s.shot('f1', { z: 1.02, z2: 1.12 }); await d.wait(0.6); await d.open(); await d.wait(2.4);
    await d.say(JOHN, 'اقترب يا بُنيّ. لم يعد بصري كما كان.'); await d.wait(0.6); await d.shot('f2', { mix: 1.8 }); await d.say(JOHN, 'لكنني كلما أغمضتُ عينيّ… رأيتُه.'); await d.wait(1.8); await d.shot('f1', { z: 1.12, z2: 1.2 });
    await d.say(JOHN, 'اسمي يوحنا. مشيتُ معه، وأكلتُ معه، وأسندتُ رأسي إلى صدره.'); await d.wait(0.5); await d.say(JOHN, 'أغمِض عينيك معي… وسأُريك ما رأيناه.'); s.shot('f2', { mix: 2.2, z: 1.12 }); audio.swell(6.5, 3); await d.hold(4.6, null, { hint: 'اضغط العين واتركها مغمضة' }); audio.mix({ night: 0.3 }, 2); await d.fade(1, 0.5);
  },
};
