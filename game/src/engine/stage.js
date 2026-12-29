import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Film } from './film.js'; import { loadSky } from './sky.js'; import { loadSet, leaves } from './sets.js'; import { Human, mergeMoves, prepare } from './human.js'; import { WHO, who } from './looks.js';

const clamp = T.MathUtils.clamp, damp = T.MathUtils.damp, v = new T.Vector3(), w = new T.Vector3(), q = new T.Quaternion(), m4 = new T.Matrix4(), RAD = Math.PI / 180;
// How much the machine is asked to do. `auto` starts from what the device looks like and then follows the frame rate.
export const LEVELS = { low: { dpr: 1, samples: 0, shadow: 512, dof: 0, rays: 0, green: 0.35, sky: 2048 }, medium: { dpr: 1.35, samples: 2, shadow: 1024, dof: 1, rays: 1, green: 0.65, sky: 4096 }, high: { dpr: 1.75, samples: 4, shadow: 1024, dof: 1, rays: 1, green: 1, sky: 6144 }, ultra: { dpr: 2, samples: 4, shadow: 2048, dof: 1, rays: 1, green: 1.3, sky: 6144 }, cinematic: { dpr: 2.5, samples: 8, shadow: 2048, dof: 1, rays: 1, green: 1.6, sky: 6144, hold: 1 } };
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// Renderer, camera (the witness's eyes), lights and the loaded world of the current scene.
export class Stage {
  constructor(canvas, base) {
    this.base = base; this.canvas = canvas; const r = (this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }));
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.SRGBColorSpace;
    this.mobile = matchMedia('(pointer: coarse)').matches; this.L = new GLTFLoader(); this.tl = new T.TextureLoader(); this.film = new Film(r);
    this.scene = new T.Scene(); this.rig = new T.Group(); this.cam = new T.PerspectiveCamera(50, 1, 0.05, 220); this.rig.add(this.cam); this.scene.add(this.rig);
    this.sun = new T.DirectionalLight(0xffffff, 0); this.sun.castShadow = true; this.sun.shadow.mapSize.set(1024, 1024); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.03; this.scene.add(this.sun, this.sun.target);
    this.front = new T.DirectionalLight(0xffffff, 0); this.front.position.set(-1.6, 1.1, 1.2); this.front.target.position.set(0, 0, -3); this.rig.add(this.front, this.front.target); // a soft light held near the eyes, so faces against the sun can still be read
    this.people = []; this.things = []; this.ticks = new Set(); this.gltf = new Map(); this.time = 0; this.slow = 0; this.wide = 1; this.ema = 16;
    this.eye = { p: new T.Vector3(0, 1.62, 0), yaw: 0, pitch: 0, dy: 0, dp: 0, ty: 0, tp: 0, limY: 1.2, limP: 0.5, fov: 48, sway: 1, shake: 0, idle: 9 };
    this.quality('auto'); addEventListener('resize', () => this.resize());
  }
  quality(name) {
    const auto = !LEVELS[name], weak = this.mobile && ((navigator.deviceMemory ?? 6) <= 3 || (navigator.hardwareConcurrency ?? 8) <= 4), L = (this.level = LEVELS[auto ? (weak ? 'low' : this.mobile ? 'medium' : 'high') : name]); this.levelName = auto ? 'auto' : name;
    this.dprMax = Math.min(devicePixelRatio || 1, L.dpr); if (name === 'cinematic') this.dprMax = Math.max(1, Math.min(L.dpr, (devicePixelRatio || 1) * 1.25)); this.dpr = this.dprMax; this.film.samples = Math.min(L.samples, this.r.capabilities.maxSamples ?? 4); this.film.dof = !!L.dof; this.film.shafts = !!L.rays; const sh = this.sun.shadow; if (sh.mapSize.x !== L.shadow) { sh.mapSize.set(L.shadow, L.shadow); sh.map?.dispose(); sh.map = null; } this.slow = 0; this.resize();
  }
  resize() {
    const W = innerWidth, H = innerHeight; this.r.setPixelRatio(this.dpr); this.r.setSize(W, H, false); this.film.size(Math.round(W * this.dpr), Math.round(H * this.dpr)); this.cam.aspect = W / H; this.lens();
  }
  lens() { // a tall phone still sees enough to the sides
    const f = this.eye.fov, a = this.cam.aspect, hWant = 2 * Math.atan(Math.tan((f * RAD) / 2) * 1.15 * this.wide); this.cam.fov = a >= 1.15 ? (2 * Math.atan(Math.tan((f * RAD) / 2) * this.wide)) / RAD : Math.min(82, (2 * Math.atan(Math.tan(hWant / 2) / a)) / RAD); this.cam.fov = Math.atan(Math.tan((this.cam.fov * RAD) / 2) * (this.eye.z ?? 1)) * 2 / RAD; this.cam.updateProjectionMatrix();
  }
  // Attention: the picture closes in on whoever speaks and the distance goes soft behind them.
  attend(t, min = 0.5) { this.near = t ? { t, min } : null; return this; }
  // ---------- loading ----------
  async boot() {
    const t = async (p, srgb, keep) => { const x = await this.tl.loadAsync(`${this.base}tex/${p}`); x.wrapS = x.wrapT = T.RepeatWrapping; x.anisotropy = 4; if (keep) x.flipY = false; if (srgb) x.colorSpace = T.SRGBColorSpace; return x; };
    const [a, b, hair, eye, pores, ...g] = await Promise.all([t('linen_gray.jpg', 1), t('linen_nor.jpg'), t('hair.webp', 0, 1), t('eye.webp', 1, 1), t('pores.webp'), ...['Walk_Kneel', 'Idle_Weep', 'Talk_Sit'].map((n) => this.L.loadAsync(`${this.base}people/moves_${n}.glb`))]); this.tex = { linen: a, linenN: b, hair, eye, pores, skins: {} }; this.moves = mergeMoves(g);
  }
  // Only the characters of the coming scene stay in memory.
  async cast(names) {
    for (const [k, g] of this.gltf) if (!names.includes(k)) { g.scene.traverse((n) => { if (n.isMesh) { n.geometry.dispose(); for (const x of Object.values(n.material)) if (x?.isTexture) { x.dispose(); x.source?.data?.close?.(); } n.material.dispose(); } }); this.gltf.delete(k); }
    const S = this.tex.skins, need = new Set(names.map((n) => WHO[who(n)].skin)); for (const k of Object.keys(S)) if (!need.has(k)) { for (const t of [S[k].map, S[k].normal]) { t.dispose(); } delete S[k]; }
    await Promise.all([...need].filter((k) => !S[k]).map(async (k) => { const [m, n] = await Promise.all([k, `${k}_n`].map((p) => this.tl.loadAsync(`${this.base}skin/${p}.webp`))); m.colorSpace = T.SRGBColorSpace; for (const t of [m, n]) { t.flipY = false; t.anisotropy = 4; } S[k] = { map: m, normal: n }; }));
    await Promise.all([...new Set(names)].filter((n) => !this.gltf.has(n)).map(async (n) => { const g = await this.L.loadAsync(`${this.base}people/${n}.glb`); prepare(g.scene, n); this.gltf.set(n, g); }));
  }
  person(n, o = {}) { const h = new Human(this.gltf.get(n), this.moves, this.tex, o); h.at(o.x ?? 0, o.y ?? 0, o.z ?? 0, o.yaw ?? 0); (o.on ?? this.scene).add(h.root); this.people.push(h); if (n.endsWith('_lo')) for (const m of h.meshes) if (m.material.name === 'Skin') m.castShadow = false; /* in a crowd the clothes and hair make the shadow */ return h; }
  async sky(name, { yaw = 0, gain = 1, tint = [1, 1, 1], sat = 1, env = 1, sun = 0.55, shadow = 0.62, moon } = {}) {
    const s = (this.skyNow = await loadSky(this.r, `${this.base}sky/`, name, { yaw, maxW: Math.min(this.level.sky, this.mobile ? 4096 : 6144) })); s.u.gain.value = gain; s.u.tint.value.set(...tint); s.u.sat.value = sat; s.shadow.material.opacity = shadow; this.scene.add(s.group); this.scene.environment = s.env; this.scene.environmentIntensity = env;
    if (s.sun && !moon) this.light(s.sun.dir, s.sun.color, s.sun.power * sun); else if (moon) this.light(new T.Vector3(...moon.dir), new T.Color(moon.color), moon.power); return s;
  }
  // A second sky inside one scene; the first is let go. Its light replaces the old one only where the scene asks.
  async skySwap(name, o = {}) { const old = this.skyNow, keep = [this.sun.intensity, this.sun.color.clone(), this.sunDir?.clone()]; const n = await this.sky(name, o); old?.dispose(); if (!o.relight) { this.sun.intensity = keep[0]; this.sun.color.copy(keep[1]); if (keep[2]) this.sunDir = keep[2]; } return n; }
  light(dir, color, power, size = 7) { this.sunDir = dir.clone().normalize(); this.film.sun = this.sunDir.clone().multiplyScalar(500); this.sun.color.copy(color); this.sun.intensity = power; Object.assign(this.sun.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: 40 }); this.sun.shadow.camera.updateProjectionMatrix(); this.aim(new T.Vector3(0, 0.6, -2.5)); }
  soften(k, color = 0xffd9b0) { this.front.intensity = k; this.front.color.set(color); }
  aim(p) { this.sun.target.position.copy(p); this.sun.position.copy(p).addScaledVector(this.sunDir, 18); }
  async set(name, o = {}) { const s = await loadSet(this.L, `${this.base}sets/`, name, o); for (const e of s.extra) if (e.material.name.startsWith('Leaf')) { const l = await leaves(`${this.base}tex/`, e); s.root.add(l); s.leaves = l; } (o.on ?? this.scene).add(s.root); if (o.at) s.root.position.set(...o.at); this.things.push(s); return s; }
  // Light people inside a finished-light room with the room itself.
  roomLight(p, k = 1, use = true) { const pm = new T.PMREMGenerator(this.r), vis = this.people.map((h) => h.root.visible); this.people.forEach((h) => (h.root.visible = false)); const e = pm.fromScene(this.scene, 0.03, 0.05, 60, { position: new T.Vector3(...p), size: 128 }); this.people.forEach((h, i) => (h.root.visible = vis[i])); pm.dispose(); this.things.push({ dispose: () => e.dispose() }); if (use) { this.scene.environment = e.texture; this.scene.environmentIntensity = k; } return e.texture; }
  shadowFloor(y = 0.012, k = 0.5, r = 6) { const s = new T.Mesh(new T.CircleGeometry(r, 32).rotateX(-Math.PI / 2), new T.ShadowMaterial({ color: 0x050301, opacity: k, polygonOffset: true, polygonOffsetFactor: -1 })); s.position.y = y; s.receiveShadow = true; this.scene.add(s); this.things.push({ dispose: () => { s.removeFromParent(); s.geometry.dispose(); s.material.dispose(); } }); return s; }
  point(p, color, power, dist = 8) { const l = new T.PointLight(color, power, dist, 1.8); l.position.set(...p); this.scene.add(l); this.things.push({ dispose: () => l.removeFromParent() }); return l; }
  keep(o, parent = this.scene) { parent.add(o.root ?? o); this.things.push({ dispose: () => { (o.root ?? o).removeFromParent(); o.dispose ? o.dispose() : o.traverse?.((n) => { n.geometry?.dispose(); n.material?.dispose?.(); }); } }); if (o.tick) this.ticks.add(o.tick); return o; }
  clear() {
    for (const h of this.people) h.dispose(); for (const t of this.things) t.dispose(); this.skyNow?.dispose(); this.skyNow = null; this.people = []; this.things = []; this.ticks.clear(); this.scene.environment = null; this.sun.intensity = 0; this.front.intensity = 0; this.rig.position.set(0, 0, 0); this.rig.rotation.set(0, 0, 0); this.scene.fog = null;
    this.film.reset(); this.film.u.dofK.value = 0; this.film.sun = null; this.focusOn = null; this.eye.shake = 0; this.eye.sway = 1; this.wideFocus = this.dofMax = undefined;
  }
  // ---------- the eyes ----------
  view(p, yaw = 0, pitch = 0, { limY = 1.2, limP = 0.5, fov = 48 } = {}) { const e = this.eye; e.p.set(...p); Object.assign(e, { yaw, pitch, dy: 0, dp: 0, ty: 0, tp: 0, limY, limP, fov }); this.focusOn = null; this.near = null; e.z = 1; this.lens(); this.place(); }
  drag(dx, dy) { const e = this.eye, k = (this.cam.fov * RAD) / innerHeight; e.ty = clamp(e.ty + dx * k * 1.15 * (this.invert ? -1 : 1), -e.limY, e.limY); e.tp = clamp(e.tp + dy * k * 1.15 * (this.invert ? -1 : 1), -e.limP, e.limP); e.idle = 0; }
  angles(t, out = {}) { this.pos(t, v); this.rig.worldToLocal(v); v.sub(this.eye.p); out.yaw = Math.atan2(-v.x, -v.z); out.pitch = Math.atan2(v.y, Math.hypot(v.x, v.z)); return out; }
  pos(t, out = new T.Vector3()) { return t.headPos ? t.headPos(out) : t.isVector3 ? out.copy(t) : Array.isArray(t) ? out.set(...t) : t.getWorldPosition(out); }
  // Where a sound at t sits between the ears.
  pan(t) { const a = this.angles(t); return Math.sin(wrap(a.yaw - this.eye.yaw - this.eye.dy)) * 0.45; }
  focus(t, k = 1) { this.focusOn = t ? { t, k } : null; return this; }
  // angle between the centre of view and a point
  off(t) { this.pos(t, v).sub(this.cam.getWorldPosition(w)).normalize(); this.cam.getWorldDirection(w); return Math.acos(clamp(v.dot(w), -1, 1)); }
  project(t, out) { this.pos(t, out).project(this.cam); this.pos(t, v); v.applyMatrix4(this.cam.matrixWorldInverse); out.behind = v.z > 0; return out; }
  place() { const e = this.eye, t = this.time, s = e.sway; this.cam.position.copy(e.p); this.cam.position.x += Math.sin(t * 0.53) * 0.008 * s; this.cam.position.y += Math.sin(t * 1.15) * 0.006 * s; const sh = e.shake; this.cam.rotation.set(e.pitch + e.dp + Math.sin(t * 0.71) * 0.004 * s + (Math.sin(t * 31) + Math.sin(t * 47)) * 0.004 * sh, e.yaw + e.dy + Math.sin(t * 0.47) * 0.005 * s + (Math.sin(t * 37) + Math.sin(t * 29)) * 0.004 * sh, Math.sin(t * 0.39) * 0.003 * s + Math.sin(t * 23) * 0.004 * sh, 'YXZ'); }
  // Single hairs cast their own shadow only on someone close enough for it to be seen.
  thin(dt) { if ((this.thinT = (this.thinT ?? 0) - dt) > 0) return; this.thinT = 0.3; this.cam.getWorldPosition(w); for (const h of this.people) { const on = this.level.shadow > 512 && (h === this.near?.t || h.root.getWorldPosition(v).distanceTo(w) < 3.4); for (const m of h.meshes) if (m.userData.kind === 'Hair') m.castShadow = on; } }
  update(dt) {
    this.time += dt; const e = this.eye; e.idle += dt;
    if (this.focusOn && e.idle > 1.6) { const a = this.angles(this.focusOn.t), k = Math.min(1, dt * 1.1 * this.focusOn.k * Math.min(1, (e.idle - 1.6) / 1.2)); e.ty += (clamp(wrap(a.yaw - e.yaw), -e.limY, e.limY) - e.ty) * k; e.tp += (clamp(a.pitch - e.pitch, -e.limP, e.limP) - e.tp) * k; }
    let z = 1, f = 3; if (this.near && e.idle > 0.8) { f = this.pos(this.near.t, v).distanceTo(this.cam.getWorldPosition(w)); const tan = Math.tan((this.cam.fov * RAD) / 2) / e.z; z = clamp(0.44 / f / tan, this.near.min, 1); } const z0 = e.z; e.z = damp(e.z, z, z < e.z ? 1.3 : 0.9, dt); if (Math.abs(e.z - z0) > 1e-5) this.lens(); if (this.skyNow) { const u = this.skyNow.u; u.soft.value = clamp((1 - e.z) * 2.4, 0, 1); if (this.near) u.foc.value += (f - u.foc.value) * Math.min(1, dt * 3); }
    { const u = this.film.u, t = this.near?.t ?? this.focusOn?.t; let g = this.wideFocus ?? 6; if (t) g = clamp(this.pos(t, v).distanceTo(this.cam.getWorldPosition(w)), 0.7, 9); u.foc.value = damp(u.foc.value, g, 2.6, dt); u.dofK.value = damp(u.dofK.value, t && e.idle > 0.4 ? this.dofMax ?? 0.85 : 0.35, 1.8, dt); }
    e.dy = damp(e.dy, e.ty, 11, dt); e.dp = damp(e.dp, e.tp, 11, dt);
    for (const f of this.ticks) f(dt, this.time); for (const h of this.people) h.update(dt); this.thin(dt); for (const t of this.things) if (t.leaves) t.leaves.userData.time.value = this.time; this.place(); this.rig.updateMatrixWorld(true);
  }
  render(dt) { const sh = this.sun.shadow; sh.autoUpdate = false; if (this.ema < 21 || (this.odd = !this.odd)) sh.needsUpdate = true; // a phone that falls behind redraws shadows every other frame
    this.film.render(this.scene, this.cam, dt); }
  // Keep the frame rate: resolution goes down first, and comes back when there is room.
  adapt(ms) { if (ms > 250 || this.level.hold) return; this.ema += (ms - this.ema) * 0.05; this.slow = this.ema > 30 ? this.slow + 1 : this.ema < 19 ? this.slow - 0.25 : this.slow * 0.98; if (this.slow > 45 && this.dpr > 0.75) { this.dpr = Math.max(0.75, this.dpr - 0.2); this.slow = 0; this.resize(); } else if (this.slow < -120 && this.dpr < this.dprMax) { this.dpr = Math.min(this.dprMax, this.dpr + 0.1); this.slow = 0; this.resize(); } }
}
