// Who speaks. on: this person is in the picture, so the picture speaks with the voice.
export const J = (on = true) => ({ n: 'يسوع', gold: true, voice: 'word', on }), JOHN = { n: 'يوحنا', on: true };
export const BOOK = { n: '', gold: true, voice: 'word' }, HEAVEN = { n: '', gold: true, voice: 'heaven' }, YOU = { n: 'أنت' };
// A line that comes by itself while the eyes are kept open.
export const inner = (text, after = 2.5) => ({ who: { n: '', inner: true }, text, after });
// Between two memories we are always back at the old man's fire. It burns lower every time; the last one is told at dawn.
export async function opening(d, s, { stage, audio }) {
  if (!s.old) return; const [shot, fire, look] = s.old; stage.reset({ flick: fire }); stage.shot(shot, { look: { flick: fire, ...look } }); stage.weather(['ember', 0.75 * fire, [1, 0.55, 0.2]], ['dust', 0.14, [1, 0.8, 0.6]]);
  audio.mix({ night: 0.45, fire: 0.75 * fire + 0.1, wind: 0.3 }, 2); audio.play('home', 4); await d.wait(0.5); await d.open(); await d.wait(1.5); await d.say(JOHN, s.say); await d.wait(0.7); d.after(stage.keep(), 0.8, 1.6); audio.lid(); audio.play(s.mood, 3); if (s.next) audio.soon(...s.next); await d.title(s); stage.weather(); stage.reset();
}
