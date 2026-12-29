import { V, put, T } from './lib.js'; import { motes, mist, bokeh, flock } from '../engine/fx.js'; import { meadow } from '../engine/green.js';
export default { title: 'شهود النور', cast: ['jesus'],
  async load({ stage: s }) {
    const w = {}, sky = await s.sky('qwantani_sunset', { yaw: -2.22, gain: 0.30, tint: [1.08, 0.97, 0.90], sat: 1.12, env: 1.25 }); w.j = put(s, 'jesus', -1.05, -3.9, Math.PI - 0.35, { clip: 'Stand' }); s.light(sky.sun.dir, new T.Color(0xffb877), 4.4, 6); s.soften(0.9, 0xffd0a4); s.aim(V(-0.8, 0.8, -3.4));
    await meadow(s, [{ n: 640, x: [-9, 9], z: [-13, 0.6], mix: { 0: 5, 1: 4, 2: 1.6, 3: 2.4, 5: 1.4, 4: 0.8 }, size: [0.75, 1.25], tint: 0xf3dcb8, clear: [[-1.05, -3.9, 0.5], [0, 0.2, 0.9]] }, { n: 240, x: [-26, 26], z: [-30, -12], mix: { 0: 4, 1: 4, 6: 0.7 }, size: [1.2, 1.9], tint: 0xe8cfa6 }], { seed: 4 });
    s.keep(motes(60, [8, 2.6, 7], { color: 0xffe0b0, k: 0.6 })).position.set(0, 0.2, -3); s.keep(mist(12, [30, 1.2, 12], { color: 0xffcf9a, k: 0.2, size: 9 })).position.set(0, 0.3, -13); s.keep(bokeh(16, { color: 0xffc887, k: 0.1 }), s.cam); s.keep(flock(9, { at: [4, 13, -44] })); s.view([0, 1.45, 0.2], 0, 0.02, { fov: 40 }); s.wideFocus = 4; return w; },
  async run(d, w, { audio }) { audio.mix({ wind: 0.5, birds: 0.35 }); audio.play('title'); await d.open(); await d.until(() => false); } };
