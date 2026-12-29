import * as T from 'three'; import { flame, glow, motes, flicker } from '../engine/fx.js';
export { T }; export const V = (x, y, z) => new T.Vector3(x, y, z);
// Undyed wool and linen, madder, walnut and a little indigo: what the region could dye in the first century.
export const WEAR = {
  jesus: { robe: 0xb09c7a, mantle: 0x70402f }, baptist: { robe: 0x574532, belt: 0x2f1d10 }, peter: { robe: 0x5e5746 }, john: { robe: 0x857b68 }, judas: { robe: 0x5d4836 }, andrew: { robe: 0x7a6c4c, mantle: 0x43423e },
  joseph: { robe: 0x725a46, mantle: 0x483a30, stripe: 0.5 }, elder: { robe: 0x857657, mantle: 0x4e463a, stripe: 0.4 }, shepherd: { robe: 0x5f4f3b, mantle: 0x6b4c34 }, mary_young: { robe: 0x7f7c74, mantle: 0x35506f }, mary: { robe: 0x4d4944, mantle: 0x3a3e42 }, magdalene: { robe: 0x6a3a2c, mantle: 0x74493f }, woman: { robe: 0x5f6052, mantle: 0x765948 }, boy: { robe: 0x7c6c4d }, soldier: { robe: 0x5c211c },
};
export const put = (s, n, x, z, yaw = 0, o = {}) => s.person(n, { ...(n === 'jesus' ? { sorrow: 0.34, smile: 0.22 } : {}), ...WEAR[n.replace('_lo', '')], x, z, yaw, ...o });
// yaw that makes someone at (x,z) face the point (tx,tz)
export const to = (x, z, tx = 0, tz = 0) => Math.atan2(tx - x, tz - z);
export const J = (h) => ({ n: 'يسوع', h, gold: true, voice: 'word' });
export const BOOK = { n: '', gold: true, voice: 'word' }, HEAVEN = { n: '', gold: true, voice: 'heaven' };
export const me = (t) => ({ n: 'أنت' }), YOU = { n: 'أنت' };
// A flat stone under someone who sits.
export const stones = async (s) => { const S = await s.set('seat', { env: 0.8 }), m = S.root.children[0]; S.root.visible = false; const top = new T.Box3().setFromObject(m).max.y, all = []; s.things.push({ dispose: () => all.forEach((x) => x.removeFromParent()) }); return (h, k = 1.15) => { const c = m.clone(), y = 0.38 + h.root.position.y; c.scale.set(k, y / top, k); c.rotation.y = h.root.position.x * 7; c.position.copy(h.root.position); c.position.y = 0; c.position.x -= Math.sin(h.root.rotation.y) * 0.1; c.position.z -= Math.cos(h.root.rotation.y) * 0.1; s.scene.add(c); all.push(c); return c; }; };
export const small = (r, h, color, p) => { const m = new T.Mesh(new T.SphereGeometry(r, 20, 14).scale(1, h / r / 2, 1), new T.MeshStandardMaterial({ color, roughness: 0.95 })); if (p) m.position.set(...p); m.castShadow = true; return m; };
// A small fire of brushwood in a ring of stones, with its light, its breath and its sparks.
export const hearth = async (s, [x, y, z], { k = 0.5, power = 8, color = 0xffba7c } = {}) => {
  const camp = await s.set('camp', { at: [x, y, z] }), f = s.keep(flame(k)), g = s.keep(glow(0xff9450, 1.5, 0.16)), sp = s.keep(motes(30, [0.7, 2.6, 0.7], { color: 0xffa050, size: 0.012, k: 1.5, rise: 0.7 })), l = s.point([x, y + 0.55, z + 0.05], color, power, 10); const o = { k: 1, level: (q) => (o.k = q), hide: () => [camp.root, f, g, sp].forEach((m) => (m.visible = false)), move: (a, b) => { camp.root.position.set(a, y, b); f.position.set(a, y + 0.08, b); g.position.set(a, y + 0.35, b); sp.position.set(a, y + 0.2, b); l.position.set(a, y + 0.55, b + 0.05); } }; o.move(x, z);
  s.ticks.add((dt, t) => { l.intensity = power * o.k * flicker(t, 1.5); f.u.k.value = o.k; g.u.k.value = 0.18 * o.k * flicker(t, 1.4); }); return o; };
// Wet sand and pebbles running down under the water. edge: where the water starts (z).
export const shore = async (s, { edge = -5.2, color = 0xffffff } = {}) => {
  const [a, b] = await Promise.all(['sand', 'sand_n'].map((n) => s.tl.loadAsync(`${s.base}tex/${n}.webp`))); for (const t of [a, b]) { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; } a.colorSpace = T.SRGBColorSpace;
  const g = new T.PlaneGeometry(64, 40, 96, 60).rotateX(-Math.PI / 2), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) + 11; const w = Math.sin(x * 0.55 + z * 0.4) * 0.5 + Math.sin(x * 0.21 - z * 0.9 + 1) * 0.5, near = Math.exp(-(x * x + (z + 1.6) ** 2) / 14); p.setXYZ(i, x, 0.012 + 0.05 * w * (1 - near) + (z > 3 ? (z - 3) * 0.05 : 0) - 0.16 * T.MathUtils.smoothstep(edge + 0.9 + w * 0.45 - z, 0, 3.4), z); uv.setXY(i, x / 3.4 + z * 0.06, z / 3.4 - x * 0.05); } g.computeVertexNormals();
  const m = new T.MeshStandardMaterial({ map: a, normalMap: b, color, roughness: 0.95, envMapIntensity: 0.9 }), u = { edge: { value: edge } }; m.normalScale.set(0.9, 0.9);
  m.onBeforeCompile = (q) => { Object.assign(q.uniforms, u); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; uniform float edge; float wetK;').replace('#include <map_fragment>', 'vec3 s1 = texture2D( map, vMapUv ).rgb, s2 = texture2D( map, vMapUv.yx * .37 + .4 ).rgb, s3 = texture2D( map, vMapUv * .11 + .2 ).rgb; wetK = smoothstep( edge + 2.4, edge + .7, vP.z + ( s3.g - .4 ) * 2.4 ); vec3 sc = s1 * mix( vec3( 1. ), s2 / .32, .45 ) * mix( .72, 1.25, s3.g * 1.5 ); diffuseColor.rgb *= sc * mix( 1., .46, wetK );').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( .96, .34, wetK );'); };
  const o = new T.Mesh(g, m); o.receiveShadow = true; return s.keep(o); };
