import * as T from 'three';
export { T }; export const V = (x, y, z) => new T.Vector3(x, y, z);
// Undyed wool and linen, madder, walnut and a little indigo: what the region could dye in the first century.
export const WEAR = {
  jesus: { robe: 0xb09c7a, mantle: 0x70402f }, baptist: { robe: 0x574532, belt: 0x2f1d10 }, peter: { robe: 0x5e5746 }, john: { robe: 0x857b68 }, judas: { robe: 0x5d4836 }, andrew: { robe: 0x7a6c4c, mantle: 0x43423e },
  joseph: { robe: 0x725a46, mantle: 0x483a30, stripe: 0.5 }, elder: { robe: 0x857657, mantle: 0x4e463a, stripe: 0.4 }, shepherd: { robe: 0x5f4f3b, mantle: 0x6b4c34 }, mary_young: { robe: 0x7c5d55, mantle: 0x3f5068 }, mary: { robe: 0x4d4944, mantle: 0x3a3e42 }, magdalene: { robe: 0x6a3a2c, mantle: 0x74493f }, woman: { robe: 0x5f6052, mantle: 0x765948 }, boy: { robe: 0x7c6c4d }, soldier: { robe: 0x5c211c },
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
