// Look-and-speed test scene: one character, one place, touch controls. Not the game itself.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const $ = (id) => document.getElementById(id);
const WALK_SPEED = 1.02; // metres per second, measured from the motion capture

const GradeShader = {
  uniforms: { tDiffuse: { value: null } },
  vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse;varying vec2 v;
    void main(){vec3 c=texture2D(tDiffuse,v).rgb;float l=dot(c,vec3(.2126,.7152,.0722));
    c=mix(vec3(l),c,.92);c*=mix(vec3(.93,.98,1.08),vec3(1.06,1.,.92),smoothstep(0.,.6,l));
    vec2 d=v-.5;c*=1.-.55*dot(d,d);gl_FragColor=vec4(c,1.);}`,
};

async function start() {
  const renderer = new T.WebGLRenderer({ powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.8;
  document.body.prepend(renderer.domElement);

  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(38, 1, 0.1, 150);
  const [env, gltf, groundMap, groundNormal, linen, linenNormal] = await Promise.all([
    new HDRLoader().loadAsync('assets/env.hdr'),
    new GLTFLoader().loadAsync('assets/man.glb'),
    ...['ground_diff', 'ground_nor', 'linen_gray', 'linen_nor'].map((n) => new T.TextureLoader().loadAsync(`assets/${n}.jpg`)),
  ]);
  for (const [t, n] of [[groundMap, 40], [groundNormal, 40], [linen, 9], [linenNormal, 9]]) {
    t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(n, n); t.anisotropy = 4;
  }
  groundMap.colorSpace = linen.colorSpace = T.SRGBColorSpace;
  env.mapping = T.EquirectangularReflectionMapping;
  scene.background = scene.environment = env;
  scene.environmentIntensity = 0.65;
  scene.fog = new T.Fog(0xc9b79b, 12, 60);

  const ground = new T.Mesh(new T.PlaneGeometry(120, 120).rotateX(-Math.PI / 2),
    new T.MeshStandardMaterial({ map: groundMap, normalMap: groundNormal, roughness: 1 }));
  ground.receiveShadow = true;
  scene.add(ground);

  const sun = new T.DirectionalLight(0xffd2a0, 4);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2, near: 0.5, far: 12 });
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target);

  const man = gltf.scene;
  scene.add(man);
  const cloth = { Robe: 0xcdb892, Mantle: 0x8a4a33, Belt: 0x4a2f1c };
  man.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false;
    const m = o.material;
    if (cloth[m.name]) {
      m.side = T.DoubleSide; m.map = linen; m.normalMap = linenNormal; m.normalScale.set(0.6, 0.6);
      m.color.set(cloth[m.name]);
    } else if (/Hair|Beard|Moustache|Brows|Lashes/.test(m.name)) {
      m.transparent = false; m.alphaTest = 0.4; m.side = T.DoubleSide; m.roughness = 0.85; m.envMapIntensity = 0.4;
    }
  });

  const mixer = new T.AnimationMixer(man);
  const clip = (n) => mixer.clipAction(gltf.animations.find((a) => a.name === n));
  const walk = clip('Walk'), kneel = clip('Kneel');
  kneel.setLoop(T.LoopOnce); kneel.clampWhenFinished = true;
  walk.play(); walk.paused = true;
  let kneeling = false;
  $('kneel').addEventListener('pointerdown', () => {
    if (kneeling) return;
    kneeling = true; kneel.reset().play(); kneel.crossFadeFrom(walk, 0.4);
  });
  mixer.addEventListener('finished', () => { kneeling = false; walk.reset().play(); walk.crossFadeFrom(kneel, 0.5); });

  // Touch: left stick moves, dragging anywhere else orbits.
  const stick = { id: null, x: 0, y: 0 }, orbit = { id: null, x: 0, y: 0, yaw: 0.6, pitch: 0.12 };
  const moveStick = (e) => {
    const r = $('stick').getBoundingClientRect();
    let x = (e.clientX - r.left - r.width / 2) / 45, y = (e.clientY - r.top - r.height / 2) / 45;
    const l = Math.max(1, Math.hypot(x, y)); stick.x = x / l; stick.y = y / l;
    $('nub').style.transform = `translate(${stick.x * 35}px,${stick.y * 35}px)`;
  };
  addEventListener('pointerdown', (e) => {
    if (e.target.closest('#stick')) { stick.id = e.pointerId; moveStick(e); }
    else if (e.target.id !== 'kneel') Object.assign(orbit, { id: e.pointerId, x: e.clientX, y: e.clientY });
  });
  addEventListener('pointermove', (e) => {
    if (e.pointerId === stick.id) moveStick(e);
    else if (e.pointerId === orbit.id) {
      orbit.yaw -= (e.clientX - orbit.x) * 0.006;
      orbit.pitch = T.MathUtils.clamp(orbit.pitch + (e.clientY - orbit.y) * 0.004, 0.02, 0.9);
      orbit.x = e.clientX; orbit.y = e.clientY;
    }
  });
  const release = (e) => {
    if (e.pointerId === stick.id) { stick.id = null; stick.x = stick.y = 0; $('nub').style.transform = ''; }
    if (e.pointerId === orbit.id) orbit.id = null;
  };
  addEventListener('pointerup', release); addEventListener('pointercancel', release);

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new T.Vector2(256, 256), 0.25, 0.6, 0.9));
  composer.addPass(new ShaderPass(GradeShader));
  composer.addPass(new OutputPass());

  let ratio = Math.min(devicePixelRatio, 1.5);
  const resize = () => {
    renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight);
    composer.setPixelRatio(ratio); composer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  };
  addEventListener('resize', resize); resize();

  const target = new T.Vector3(), dir = new T.Vector3();
  let last = performance.now(), frames = 0, since = last;
  renderer.setAnimationLoop((now) => {
    const dt = Math.min(0.05, Math.max(0, (now - last) / 1000)); last = now;
    const push = kneeling ? 0 : Math.hypot(stick.x, stick.y);
    walk.paused = push < 0.1 && !kneeling;
    if (push >= 0.1) {
      dir.set(stick.x, 0, stick.y).applyAxisAngle(T.Object3D.DEFAULT_UP, orbit.yaw).normalize();
      const want = Math.atan2(dir.x, dir.z);
      const diff = Math.atan2(Math.sin(want - man.rotation.y), Math.cos(want - man.rotation.y));
      man.rotation.y += diff * Math.min(1, dt * 7);
      walk.timeScale = 0.6 + push * 0.6;
      man.position.x += Math.sin(man.rotation.y) * WALK_SPEED * walk.timeScale * dt;
      man.position.z += Math.cos(man.rotation.y) * WALK_SPEED * walk.timeScale * dt;
    }
    mixer.update(dt);
    // The ground tiles every 3 m, so it can follow the character in whole tiles without a visible jump.
    ground.position.set(Math.round(man.position.x / 3) * 3, 0, Math.round(man.position.z / 3) * 3);
    sun.target.position.copy(man.position); sun.position.copy(man.position).add(dir.set(-4, 3.5, 2.5));
    target.copy(man.position); target.y = 0.95;
    const d = 4.4, c = Math.cos(orbit.pitch);
    camera.position.set(target.x + Math.sin(orbit.yaw) * d * c, target.y + Math.sin(orbit.pitch) * d, target.z + Math.cos(orbit.yaw) * d * c);
    camera.lookAt(target);
    composer.render(dt);
    frames++;
    if (now - since > 1000) {
      const fps = Math.round(frames * 1000 / (now - since));
      $('fps').textContent = `${fps} فريم/ث · دقة ${ratio.toFixed(2)}`;
      // Trade resolution for speed on slower phones.
      if (fps < 33 && ratio > 0.75) { ratio = Math.max(0.75, ratio - 0.15); resize(); }
      frames = 0; since = now;
    }
  });
  $('load').remove();
  window.__test = { man, get kneeling() { return kneeling; } };
}

start().catch((e) => { console.error(e); $('load').textContent = `حصلت مشكلة في التحميل: ${e.message}`; });
