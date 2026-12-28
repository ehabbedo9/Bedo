import * as T from 'three';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

import { growBeard, beardMaterial } from './beard.js';

const V = () => new T.Vector3(), Q = () => new T.Quaternion();
const a = V(), b = V(), c = V(), d = V(), e = V(), q0 = Q(), q1 = Q(), q2 = Q();
const HEX = (h) => new T.Color(h);

// ---------- materials ----------
// Light that wraps red-first around the terminator: a cheap stand-in for scattering under skin.
function skinMaterial(src, o) {
  const m = src.clone();
  m.roughness = o.skinRough ?? 0.56; m.color = HEX(o.skin ?? 0xffffff); m.normalScale = new T.Vector2(0.7, 0.7); m.envMapIntensity = 0.85;
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', T.ShaderChunk.lights_physical_pars_fragment.replace(
      'reflectedLight.directDiffuse += irradiance * diffuseBRDF',
      'vec3 wrapNL = clamp( ( vec3( dot( geometryNormal, directLight.direction ) ) + vec3( .22, .07, .04 ) ) / vec3( 1.22, 1.07, 1.04 ), 0., 1. ); reflectedLight.directDiffuse += wrapNL * directLight.color * diffuseBRDF'));
  };
  m.customProgramCacheKey = () => 'skin';
  return m;
}
function hairMaterial(src, o) {
  const m = src.clone();
  m.transparent = false; m.alphaTest = 0.42; m.alphaToCoverage = true; m.side = T.DoubleSide; m.roughness = 0.82; m.envMapIntensity = 0.45; m.color = HEX(o.hair ?? 0xffffff);
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= vec3( .4, .33, .27 ); reflectedLight.indirectSpecular *= .35;').replace('#include <alphatest_fragment>', 'if ( vMapUv.x > .75 && vMapUv.y > .5 ) diffuseColor.a *= .52; else if ( vMapUv.x > .5 && vMapUv.y > .5 ) diffuseColor.a *= .86;\ndiffuseColor.a = clamp( ( diffuseColor.a - .42 ) / max( fwidth( diffuseColor.a ), .001 ) + .5, 0., 1. );\nif ( diffuseColor.a < .02 ) discard;'); }; m.customProgramCacheKey = () => 'hair2';
  return m;
}
// One draw call for robe, mantle, belt and metal. Vertex colour: r = fold shading, g = which piece, b = hem dust.
function clothMaterial(o, tex) {
  const m = new T.MeshStandardMaterial({ map: tex.linen, normalMap: tex.linenN, roughness: 1, side: T.DoubleSide, vertexColors: true, envMapIntensity: 0.8 });
  m.normalScale = new T.Vector2(0.55, 0.55);
  const u = {
    cRobe: { value: HEX(o.robe ?? 0xb7a27e) }, cMantle: { value: HEX(o.mantle ?? 0x7a4a36) }, cBelt: { value: HEX(o.belt ?? 0x4a2f1c) }, cMetal: { value: HEX(o.metal ?? 0x6b6257) },
    stripe: { value: o.stripe ?? 0 }, dust: { value: HEX(o.dust ?? 0x9c8163) }, dustK: { value: o.dustK ?? 0.55 }, wet: { value: 0 },
  };
  m.userData.u = u;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vRest; uniform vec3 cRobe, cMantle, cBelt, cMetal, dust; uniform float stripe, dustK, wet; float metalK, fold;')
      .replace('#include <map_fragment>', `
        vec3 pc = vColor.rgb; float part = floor( pc.g * 4. + .5 ); fold = pc.r;
        vec3 weave = texture2D( map, vMapUv * 9. ).rgb; float slub = texture2D( map, vMapUv * vec2( 1.7, 2.3 ) ).g;
        vec3 base = part < .5 ? cRobe : part < 1.5 ? cMantle : part < 2.5 ? cBelt : cMetal;
        metalK = step( 2.5, part ); if ( metalK > .5 ) { float by = fract( vRest.y * 17. ); base *= vRest.y < 1.5 ? mix( .3, 1., smoothstep( .02, .14, by ) * smoothstep( 1., .93, by ) ) : 1.; }
        if ( part > .5 && part < 1.5 && stripe > 0. ) { float sx = smoothstep( .35, .5, abs( fract( vRest.x * 9. + vRest.z * 3. ) - .5 ) ); base = mix( base, cRobe * .8, sx * stripe ); }
        vec3 cl = base * mix( weave * 1.5 * mix( .8, 1.12, slub ), vec3( .8 + .4 * slub ), metalK );
        cl *= mix( .42, 1.06, fold * fold );
        cl = mix( cl, dust * .8, pc.b * dustK * ( .55 + .9 * slub ) );
        float wl = smoothstep( wet + .06, wet - .06, vRest.y ) * step( .001, wet ); cl *= mix( 1., .58, wl );
        if ( ! gl_FrontFacing ) cl *= .5; diffuseColor.rgb = cl;`)
      .replace('#include <color_fragment>', '')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( .96, .80, wl ), .5 + .3 * weave.g, metalK );')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalK * .85;')
      .replace('#include <normal_fragment_maps>', T.ShaderChunk.normal_fragment_maps.replace(/vNormalMapUv/g, '( vNormalMapUv * 9. )'))
      // soft fuzz at grazing angles, as on wool and coarse linen
      .replace('#include <opaque_fragment>', 'float fz = pow( 1. - abs( dot( normalize( vViewPosition ), normal ) ), 3. ); outgoingLight += ( 1. - metalK ) * fz * .10 * diffuseColor.rgb * ( irradianceFuzz() );\n#include <opaque_fragment>')
      .replace('void main() {', 'vec3 irradianceFuzz() { return ambientLightColor + vec3( .8 ); }\nvoid main() {');
  };
  m.customProgramCacheKey = () => 'cloth5';
  return m;
}

// ---------- once per loaded character ----------
// A veil hangs from the head but rests on the back and hips; weighting it to the chest alone made it stick out like a board when someone kneels.
export function prepare(scene, name) {
  scene.traverse((n) => {
    if (!n.isSkinnedMesh || n.material.name.replace(/[.\d_]+$/, '') !== 'Cloth' || n.geometry.userData.veil) return; const g = n.geometry, B = n.skeleton.bones, id = (k) => B.findIndex((b) => b.name === k), P = g.attributes.position, S = g.attributes.skinIndex, W = g.attributes.skinWeight, C = g.attributes.color, head = id('Head'), sp = id('Spine1'), chain = ['Spine1', 'Spine', 'LowerBack', 'Hips'].map(id);
    const inv = n.skeleton.boneInverses.map((m) => new T.Matrix4().copy(m).invert().elements[13]), Y = chain.map((k) => inv[k]); Y[0] = inv[id('Neck')] - 0.06; let count = 0; const si = new Uint16Array(P.count * 4), sw = new Float32Array(P.count * 4);
    for (let i = 0; i < P.count; i++) { let only = Math.floor(C.getY(i) * 4 + 0.5) === 1; for (let c = 0; c < 4; c++) { si[i * 4 + c] = S.getComponent(i, c); sw[i * 4 + c] = W.getComponent(i, c); if (sw[i * 4 + c] > 0.01 && si[i * 4 + c] !== head && si[i * 4 + c] !== sp) only = false; }
      const y = P.getY(i); if (!only || y > Y[0]) continue; count++; let k = 0; while (k < 2 && y < Y[k + 1]) k++; const f = T.MathUtils.clamp((Y[k] - y) / (Y[k] - Y[k + 1]), 0, 1); si.set([chain[k], chain[k + 1], 0, 0], i * 4); sw.set([1 - f, f, 0, 0], i * 4); }
    if (count > 40) { g.setAttribute('skinIndex', new T.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(sw, 4)); } g.userData.veil = true;
  });
  scene.traverse((n) => { // short hair sits a little proud of the skull, and a mantle a little proud of the robe, so neither shows through the other
    if (!n.isSkinnedMesh || n.geometry.userData.proud) return; const k = n.material.name.replace(/[.\d_]+$/, ''), g = n.geometry, P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, U = g.attributes.uv, a = new T.Vector3(), b = new T.Vector3(); g.userData.proud = true;
    if (k === 'Hair' && SHORT[name.replace('_lo', '')]) { const c = new T.Vector3(); let m = 0; for (let i = 0; i < P.count; i++) if (U.getX(i) < 0.5) { c.add(a.fromBufferAttribute(P, i)); m++; } c.divideScalar(m); c.y -= 0.03; for (let i = 0; i < P.count; i++) if (U.getX(i) < 0.5) { a.fromBufferAttribute(P, i); b.copy(a).sub(c).normalize(); a.addScaledVector(b, SHORT[name.replace('_lo', '')]); P.setXYZ(i, a.x, a.y, a.z); } P.needsUpdate = true; }
    if (k === 'Cloth') { for (let i = 0; i < P.count; i++) if (Math.floor(C.getY(i) * 4 + 0.5) === 1) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(N, i); a.addScaledVector(b, 0.011); P.setXYZ(i, a.x, a.y, a.z); } P.needsUpdate = true; }
  });
  growBeard(scene, name);
}
const SHORT = { peter: 0.011, judas: 0.004, soldier: 0.003, boy: 0.003 };

// ---------- people ----------
const CROSSFADE = 0.45;
export class Human {
  constructor(gltf, moves, tex, o = {}) {
    this.o = o; this.root = new T.Group(); this.body = cloneSkinned(gltf.scene); this.root.add(this.body); this.bones = {}; this.meshes = [];
    this.body.traverse((n) => {
      if (n.isBone) this.bones[n.name] = n;
      if (!n.isMesh) return;
      const k = n.material.name.replace(/[.\d_]+$/, '');
      n.material = k === 'Skin' ? skinMaterial(n.material, o) : k === 'Hair' ? hairMaterial(n.material, o) : k === 'Cloth' ? clothMaterial(o, tex) : k === 'Beard' ? beardMaterial(n.userData.rgb) : n.material;
      if (k === 'Eyes') { n.material = n.material.clone(); n.material.roughness = 0.12; n.material.envMapIntensity = 1.2; }
      if (k === 'Cloth') this.cloth = n.material; if (k === 'Beard') this.beard = n;
      n.castShadow = k !== 'Eyes' && k !== 'Beard'; n.receiveShadow = true;
      if (k === 'Hair') n.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map: n.material.map, alphaTest: 0.42 });
      if (n.morphTargetDictionary) (this.morphs ??= []).push(n);
      n.boundingSphere = new T.Sphere(new T.Vector3(0, 0.9, 0), 1.7); n.computeBoundingSphere = () => {};
      this.meshes.push(n);
    });
    // IK needs shoulder → elbow → wrist lengths
    this.body.updateMatrixWorld(true);
    this.hipY = this.bones.Hips.position.y; this.restHip = this.bones.Hips.position.clone();
    this.headRest = this.bones.Head.getWorldQuaternion(Q()).invert();
    this.mixer = new T.AnimationMixer(this.body); this.acts = {}; this.moves = moves;
    this.face = { blink: 0, talk: 0, sorrow: o.sorrow ?? 0, smile: o.smile ?? 0 };
    this.nextBlink = 1 + Math.random() * 4; this.blinkT = -1; this.talking = 0; this.phase = Math.random() * 10;
    this.look = { at: null, k: 0, want: 0, p: V() }; this.arms = { Left: null, Right: null }; this.lean = 0; this.nod = 0; this.tuck = o.tuck ?? 0.13; this.fix = [];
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
  say(sec) { this.talking = Math.max(this.talking, sec); }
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
    for (const s of ['Left', 'Right']) { const A = this.arms[s]; if (A) { A.w += (A.want - A.w) * Math.min(1, dt * 3); if (A.w > 0.004) this.reach(s, A); } }
    // face
    const F = this.face; this.nextBlink -= dt; if (this.nextBlink < 0) { this.blinkT = 0; this.nextBlink = 2 + Math.random() * 4.5; }
    let bl = F.blink; if (this.blinkT >= 0) { this.blinkT += dt; const u = this.blinkT / 0.2; bl = Math.max(bl, u < 1 ? Math.sin(Math.PI * u) : 0); if (u >= 1) this.blinkT = -1; }
    this.talking = Math.max(0, this.talking - dt); const w = this.phase, tk = this.talking > 0 ? Math.max(0, 0.3 + 0.34 * Math.sin(w * 11.3) * Math.sin(w * 4.1 + 1) + 0.24 * Math.sin(w * 17.7)) : 0; F.talk += (tk - F.talk) * Math.min(1, dt * 16);
    for (const m of this.morphs ?? []) { const D = m.morphTargetDictionary, I = m.morphTargetInfluences; I[D.blink] = bl; I[D.talk] = F.talk; I[D.sorrow] = F.sorrow; I[D.smile] = F.smile; }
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
const CUTS = { Clasp: ['Idle', 4.8, 8.0], Stand: ['Talk', 0.1, 5.0], Speak: ['Talk', 5.4, 12.0], Think: ['Sit', 3.5, 7.0], Mourn: ['Weep', 0.1, 2.9], KneelDown: ['Kneel', 0, 2.1], KneelHold: ['Kneel', 1.6, 3.5], Rise: ['Kneel', 3.6, 5.6] };
export const PINGPONG = new Set(['Clasp', 'Stand', 'Think', 'Mourn', 'KneelHold']), ONCE = new Set(['KneelDown', 'Rise']);
export function mergeMoves(gltfs) {
  const src = {}, clips = {}; let hipY = 1;
  for (const g of gltfs) { g.scene.traverse((n) => { if (n.name === 'Hips') hipY = n.position.y; }); for (const c of g.animations) src[c.name] = c; }
  clips.Walk = src.Walk;
  for (const [n, [from, a, b]] of Object.entries(CUTS)) clips[n] = T.AnimationUtils.subclip(src[from], n, Math.round(a * 30), Math.round(b * 30), 30);
  return { clips, hipY, src };
}
