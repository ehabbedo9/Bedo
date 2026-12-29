import * as T from 'three';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

import { skinMaterial, eyeMaterial, hairMaterial, clothMaterial, who } from './looks.js';

const V = () => new T.Vector3(), Q = () => new T.Quaternion();
const a = V(), b = V(), c = V(), d = V(), e = V(), q0 = Q(), q1 = Q(), q2 = Q();

// ---------- once per loaded character ----------
export function prepare(scene, name) {
  scene.traverse((n) => { if (!n.isSkinnedMesh) return; n.userData.kind = n.material.name.replace(/[.\d_]+$/, ''); if (n.userData.kind === 'Cloth') n.material.normalMap.anisotropy = 4; });
  scene.userData.who = name;
}
// ---------- people ----------
const CROSSFADE = 0.45;
export class Human {
  constructor(gltf, moves, tex, o = {}) {
    this.o = o; this.root = new T.Group(); this.body = cloneSkinned(gltf.scene); this.root.add(this.body); this.bones = {}; this.meshes = [];
    this.body.traverse((n) => {
      if (n.isBone) this.bones[n.name] = n;
      if (!n.isMesh) return;
      const k = n.userData.kind, name = gltf.scene.userData.who;
      n.material = k === 'Skin' ? skinMaterial(name, tex, o) : k === 'Hair' ? hairMaterial(name, tex, o) : k === 'Cloth' ? clothMaterial(o, tex, n.material.normalMap) : eyeMaterial(tex);
      if (k === 'Cloth') this.cloth = n.material; if (k === 'Skin') this.skin = n.material;
      n.castShadow = k !== 'Eyes'; n.receiveShadow = true;
      if (k === 'Hair') n.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map: tex.hair, alphaTest: 0.35, side: T.DoubleSide });
      if (n.morphTargetDictionary) (this.morphs ??= []).push(n);
      n.boundingSphere = new T.Sphere(new T.Vector3(0, 0.9, 0), 1.7); n.computeBoundingSphere = () => {};
      this.meshes.push(n);
    });
    // IK needs shoulder → elbow → wrist lengths
    this.body.updateMatrixWorld(true);
    this.hipY = this.bones.Hips.position.y; this.restHip = this.bones.Hips.position.clone();
    this.headRest = this.bones.Head.getWorldQuaternion(Q()).invert();
    this.mixer = new T.AnimationMixer(this.body); this.acts = {}; this.moves = moves;
    this.face = { blink: 0, talk: 0, sorrow: o.sorrow ?? 0, smile: o.smile ?? (gltf.scene.userData.who === 'jesus' ? 0.18 : 0) };
    this.nextBlink = 1 + Math.random() * 4; this.blinkT = -1; this.talking = 0; this.phase = Math.random() * 10;
    this.look = { at: null, k: 0, want: 0, p: V() }; this.arms = { Left: null, Right: null }; this.lean = 0; this.nod = 0; this.tuck = o.tuck ?? 0.13; this.out = o.out ?? OUT[gltf.scene.userData.who] ?? 0; this.fix = [];
    if (o.scale) this.body.scale.setScalar(o.scale);
    if (o.build !== 0) { for (const k of ['LeftShoulder', 'RightShoulder']) this.bones[k].scale.setScalar(0.9); this.bones.Head.scale.setScalar(1.045); }
    this.play(o.clip ?? 'Clasp', 0, o.at);
  }
  play(name, fade = CROSSFADE, at, speed = 1) {
    const clip = this.moves.clips[name];
    let act = this.acts[name];
    if (!act) {
      const k = this.hipY / this.moves.hipY;
      const cl = clip.clone();
      for (const t of cl.tracks) if (t.name.endsWith('.position')) t.values = t.values.map((v) => v * k);
      act = this.acts[name] = this.mixer.clipAction(cl);
    }
    if (this.cur === act) return act;
    act.reset(); act.enabled = true; act.setEffectiveTimeScale(speed); act.setEffectiveWeight(1); act.setLoop(ONCE.has(name) ? T.LoopOnce : PINGPONG.has(name) ? T.LoopPingPong : T.LoopRepeat, Infinity); act.clampWhenFinished = true;
    act.time = at ?? (ONCE.has(name) ? 0 : Math.random() * clip.duration); act.play();
    if (this.cur && fade) this.cur.crossFadeTo(act, fade, false); else if (this.cur) this.cur.stop();
    this.cur = act; this.clip = name; return act;
  }
  freeze(name, at) { const x = this.play(name, 0, at); x.time = at; x.paused = true; return this; }
  at(x, y, z, yaw = 0) { this.root.position.set(x, y, z); this.root.rotation.y = yaw; return this; }
  faceTo(p) { this.root.rotation.y = Math.atan2(p.x - this.root.position.x, p.z - this.root.position.z); return this; }
  lookAt(t, k = 1) { this.look.at = t; this.look.want = t ? k : 0; return this; }
  // target in the body's own space: x = to its left, y = up, z = forward
  arm(side, p, w = 1, pole) { this.arms[side] = p ? { p: new T.Vector3(...p), w: this.arms[side]?.w ?? 0, want: w, pole: pole && new T.Vector3(...pole) } : this.arms[side] && { ...this.arms[side], want: 0 }; return this; }
  headPos(out = V()) { return this.bones.Head.getWorldPosition(out).add(d.set(0, 0.07, 0)); }
  // open(): how far the mouth is open right now, read from the recording; without one the lips move by themselves.
  speak(open, sec) { this.talking = sec; this.mouth = open; }
  // walk in a straight line to a point; resolves on arrival
  walkTo(x, z, { speed = 1, stop = 'Clasp', face } = {}) {
    this.play('Walk', 0.35, undefined, speed);
    return new Promise((r) => { this.go = { x, z, v: 1.03 * speed * (this.hipY / this.moves.hipY), r, stop, face }; });
  }
  update(dt) {
    if (!this.root.visible) return;
    if (this.go) {
      const g = this.go, p = this.root.position, dx = g.x - p.x, dz = g.z - p.z, L = Math.hypot(dx, dz), yaw = Math.atan2(dx, dz);
      let dy = yaw - this.root.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.root.rotation.y += dy * Math.min(1, dt * 5);
      const s = Math.min(L, g.v * dt); p.x += (dx / (L || 1)) * s; p.z += (dz / (L || 1)) * s;
      if (this.groundY) p.y = this.groundY(p.x, p.z);
      if (L < 0.03) { this.go = null; this.play(g.stop, 0.5); if (g.face) this.turn = g.face; g.r(); }
    }
    if (this.turn) {
      const p = this.root.position; let dy = Math.atan2(this.turn.x - p.x, this.turn.z - p.z) - this.root.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      this.root.rotation.y += dy * Math.min(1, dt * 2.4); if (Math.abs(dy) < 0.02) this.turn = null;
    }
    this.mixer.update(dt); this.phase += dt;
    if (this.clip !== 'Walk') this.bones.Hips.position.x = this.restHip.x;
    this.bones.Hips.position.z = this.restHip.z;
    const B = this.bones, br = Math.sin(this.phase * 1.5) * 0.012;
    B.Spine1.quaternion.multiply(q0.setFromAxisAngle(a.set(1, 0, 0), br + this.lean * 0.5)); B.Spine.quaternion.multiply(q0.setFromAxisAngle(a, this.lean * 0.5));
    if (this.nod) B.Head.quaternion.multiply(q0.setFromAxisAngle(a.set(1, 0, 0), this.nod));
    for (const [n, x, y, z] of this.fix) B[n].quaternion.multiply(q0.setFromEuler(new T.Euler(x, y, z)));
    if (this.clip === 'Clasp' || this.clip === 'Stand' || this.clip === 'Walk') { B.LeftArm.quaternion.premultiply(q0.setFromAxisAngle(a.set(0, 0, 1), -this.tuck)); B.RightArm.quaternion.premultiply(q0.setFromAxisAngle(a, this.tuck)); }
    this.root.updateMatrixWorld(true);
    // head follows a target, shared between neck and head, inside human limits
    const L = this.look; L.k += (L.want - L.k) * Math.min(1, dt * 2.2);
    if (L.k > 0.004) {
      const t = L.at ? (L.at.isVector3 ? L.at : L.at.headPos ? L.at.headPos(c) : L.at.getWorldPosition(c)) : L.p; L.p.copy(t);
      this.headPos(b); this.root.getWorldQuaternion(q0); a.copy(L.p).sub(b).applyQuaternion(q0.invert());
      B.Head.getWorldQuaternion(q1).multiply(this.headRest); d.set(0, 0, 1).applyQuaternion(q1).applyQuaternion(q0); // where the head points now, in body space
      let yaw = Math.atan2(a.x, a.z), pit = -Math.atan2(a.y, Math.hypot(a.x, a.z)); const yaw0 = Math.atan2(d.x, d.z), pit0 = -Math.asin(T.MathUtils.clamp(d.y, -1, 1));
      if (Math.abs(yaw) < 2.3) {
        yaw = (T.MathUtils.clamp(yaw, -1.15, 1.15) - yaw0) * L.k; pit = (T.MathUtils.clamp(pit, -0.6, 0.65) - pit0) * L.k; this.root.getWorldQuaternion(q0);
        for (const [n, w] of [['Neck', 0.35], ['Neck1', 0.25], ['Head', 0.4]]) {
          q1.setFromEuler(new T.Euler(pit * w, yaw * w, 0, 'YXZ')); q1.premultiply(q0).multiply(q2.copy(q0).invert()); // rotation in body space, expressed in the world
          B[n].getWorldQuaternion(q2); q2.premultiply(q1); B[n].parent.getWorldQuaternion(q1); B[n].quaternion.copy(q1.invert().multiply(q2)); B[n].updateMatrixWorld(true);
        }
      }
    }
    // the walks and gestures were recorded with a man of another build: folded hands are held clear of the belly
    if (this.out && (this.clip === 'Clasp' || this.clip === 'Think')) for (const s of ['Left', 'Right']) if (!this.arms[s] || this.arms[s].w < 0.5) { const p = this.root.worldToLocal(B[s + 'Hand'].getWorldPosition(V())); if (p.z > 0) { p.z += this.out; this.reach(s, { p, w: 1 }); } }
    for (const s of ['Left', 'Right']) { const A = this.arms[s]; if (A) { A.w += (A.want - A.w) * Math.min(1, dt * 3); if (A.w > 0.004) this.reach(s, A); } }
    // face
    const F = this.face; this.nextBlink -= dt; if (this.nextBlink < 0) { this.blinkT = 0; this.nextBlink = 2 + Math.random() * 4.5; }
    let bl = F.blink; if (this.blinkT >= 0) { this.blinkT += dt; const u = this.blinkT / 0.2; bl = Math.max(bl, u < 1 ? Math.sin(Math.PI * u) : 0); if (u >= 1) this.blinkT = -1; }
    this.talking = Math.max(0, this.talking - dt); const w = this.phase, tk = this.talking > 0 ? this.mouth ? this.mouth() * 0.52 : Math.max(0, 0.3 + 0.34 * Math.sin(w * 11.3) * Math.sin(w * 4.1 + 1) + 0.24 * Math.sin(w * 17.7)) : 0; F.talk += (tk - F.talk) * Math.min(1, dt * 16); this.lip = this.talking > 0 ? (this.lip ?? 0) + (Math.max(0, Math.sin(w * 5.3) * Math.sin(w * 2.1 + 2)) * 0.7 - (this.lip ?? 0)) * Math.min(1, dt * 10) : (this.lip ?? 0) * Math.max(0, 1 - dt * 8);
    if (this.cloth) { const h = this.bones.Hips.getWorldPosition(a).y - this.root.getWorldPosition(b).y, k = T.MathUtils.clamp((0.86 - h / (this.hipY * (this.o.scale ?? 1))) / 0.26, 0, 1); this.cloth.userData.u.lap.value = k; }
    for (const m of this.morphs ?? []) { const D = m.morphTargetDictionary, I = m.morphTargetInfluences; I[D.blink] = Math.max(bl, 0.09); I[D.talk] = F.talk; I[D.round] = this.lip; I[D.sorrow] = F.sorrow; I[D.smile] = F.smile * (1 - 0.6 * Math.min(1, F.talk * 2)); }
  }
  // two-bone reach
  reach(s, A) {
    const B = this.bones, up = B[s + 'Arm'], lo = B[s + 'ForeArm'], ha = B[s + 'Hand'], sg = s === 'Left' ? 1 : -1;
    const S = up.getWorldPosition(V()), El = lo.getWorldPosition(V()), Ha = ha.getWorldPosition(V()), Tg = this.root.localToWorld(A.p.clone());
    const l1 = S.distanceTo(El), l2 = El.distanceTo(Ha), dir = Tg.clone().sub(S), D = Math.min(dir.length(), (l1 + l2) * 0.998); dir.normalize();
    const pole = (A.pole ? A.pole.clone() : new T.Vector3(sg * 0.6, -1, -0.35)).transformDirection(this.root.matrixWorld); pole.addScaledVector(dir, -pole.dot(dir)).normalize();
    const cosA = T.MathUtils.clamp((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1), E2 = S.clone().addScaledVector(dir, l1 * cosA).addScaledVector(pole, l1 * Math.sqrt(1 - cosA * cosA)), H2 = S.clone().addScaledVector(dir, D);
    const aim = (bone, from, to, want) => {
      q0.setFromUnitVectors(a.copy(to).sub(from).normalize(), b.copy(want).sub(from).normalize()); q1.identity().slerp(q0, A.w);
      bone.getWorldQuaternion(q2); q2.premultiply(q1); bone.parent.getWorldQuaternion(q0); bone.quaternion.copy(q0.invert().multiply(q2)); bone.updateMatrixWorld(true);
    };
    aim(up, S, El, E2); lo.getWorldPosition(El); ha.getWorldPosition(Ha); aim(lo, El, Ha, H2);
  }
  dispose() { this.mixer.stopAllAction(); this.mixer.uncacheRoot(this.body); this.root.removeFromParent(); for (const m of this.meshes) { m.material.dispose(); m.skeleton?.dispose(); } }
}

// Sub-clips cut from the captures (seconds). Ping-pong clips breathe back and forth without a visible loop point.
const OUT = { mary: 0.09, mary_young: 0.09, magdalene: 0.09, woman: 0.09, boy: 0.04, soldier: 0.09 };
const CUTS = { Clasp: ['Idle', 4.8, 8.0], Stand: ['Talk', 0.1, 5.0], Speak: ['Talk', 5.4, 12.0], Think: ['Sit', 3.5, 7.0], Mourn: ['Weep', 0.1, 2.9], KneelDown: ['Kneel', 0, 2.1], KneelHold: ['Kneel', 1.6, 3.5], Rise: ['Kneel', 3.6, 5.6] };
export const PINGPONG = new Set(['Clasp', 'Stand', 'Think', 'Mourn', 'KneelHold']), ONCE = new Set(['KneelDown', 'Rise']);
export function mergeMoves(gltfs) {
  const src = {}, clips = {}; let hipY = 1;
  for (const g of gltfs) { g.scene.traverse((n) => { if (n.name === 'Hips') hipY = n.position.y; }); for (const c of g.animations) src[c.name] = c; }
  clips.Walk = src.Walk;
  for (const [n, [from, a, b]] of Object.entries(CUTS)) clips[n] = T.AnimationUtils.subclip(src[from], n, Math.round(a * 30), Math.round(b * 30), 30);
  return { clips, hipY, src };
}
