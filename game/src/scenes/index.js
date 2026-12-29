import s1 from './s1.js'; import s2 from './s2.js'; import s3 from './s3.js'; import s4 from './s4.js'; import s5 from './s5.js'; import s6 from './s6.js'; import s7 from './s7.js'; import s8 from './s8.js'; import s9 from './s9.js'; import s0 from './s0.js'; import s10 from './s10.js'; export { default as TITLE } from './title.js';
export const SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]; SCENES.forEach((s, i) => (s.n = i + 1));
// The nine scenes stand between two short ones: an old man begins to tell them, and a morning by the lake ends them.
export const FIRST = -1, LAST = SCENES.length, at = (i) => (i === FIRST ? s0 : i === LAST ? s10 : SCENES[i]);
