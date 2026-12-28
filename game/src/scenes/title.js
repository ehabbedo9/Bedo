import { V, put } from './lib.js'; import { motes } from '../engine/fx.js';
export default { title: 'شهود النور', cast: ['jesus'],
  async load({ stage: s }) { const w = {}, sky = await s.sky('aarfontein_dirt_road', { yaw: 0.4, gain: 0.72, tint: [1.08, 0.88, 0.7], sat: 0.85, env: 0.6, sun: 0.42 }); w.j = put(s, 'jesus', -1.0, -3.6, Math.PI - 0.25, { clip: 'Stand' }); s.keep(motes(60, [7, 2.6, 6], { color: 0xffe0b0, k: 0.7 })).position.set(0, 0.2, -3); s.light(sky.sun.dir, sky.sun.color, sky.sun.power * 0.42, 5); s.aim(V(-0.8, 0.8, -3.4)); s.view([0, 1.55, 0], 0, -0.02, { fov: 40 }); return w; },
  async run(d, w, { audio }) { audio.mix({ wind: 0.6, birds: 0.4 }); audio.play('hill'); await d.open(); await d.until(() => false); } };
