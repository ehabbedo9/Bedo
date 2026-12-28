// Development view: shows characters in a real sky. Not part of the game build.
import * as T from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { Human, mergeMoves } from '../src/engine/human.js'; import { Film } from '../src/engine/film.js'; import { loadSky } from '../src/engine/sky.js';
const q = new URLSearchParams(location.search), A = '/assets/', L = new GLTFLoader(), tl = new T.TextureLoader();
const r = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NoToneMapping; r.info.autoReset = true; document.body.append(r.domElement);
const s = new T.Scene(), cam = new T.PerspectiveCamera(+(q.get('fov') || 40), innerWidth / innerHeight, 0.05, 200), film = new Film(r); film.size(innerWidth, innerHeight);
const tx = (p, srgb) => { const t = tl.load(A + 'tex/' + p); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = T.SRGBColorSpace; return t; }, tex = { linen: tx('linen_gray.jpg', 1), linenN: tx('linen_nor.jpg') };
const moves = mergeMoves(await Promise.all(['Walk_Kneel', 'Idle_Weep', 'Talk_Sit'].map((n) => L.loadAsync(`${A}people/moves_${n}.glb`))));
const sky = await loadSky(r, A + 'sky/', q.get('sky') || 'qwantani_afternoon', { yaw: +(q.get('yaw') || 0) }); s.add(sky.group); s.environment = sky.env;
const sun = new T.DirectionalLight(sky.sun?.color ?? 0xffffff, sky.sun ? sky.sun.power * +(q.get('sun') || .55) : 0); sun.position.copy(sky.sun?.dir ?? new T.Vector3(0, 1, 0)).multiplyScalar(12); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 30 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; s.add(sun);
const P = JSON.parse(q.get('p') || '[{"n":"jesus"}]'), H = [];
for (const p of P) { const g = await L.loadAsync(`${A}people/${p.n}.glb`); const h = new Human(g, moves, tex, p); h.at(p.x || 0, 0, p.z || 0, p.yaw || 0); s.add(h.root); H.push(h); if (p.arm) for (const [k, v] of Object.entries(p.arm)) h.arm(k, v); if (p.freeze) h.freeze(p.freeze[0], p.freeze[1]); }
window.shot = (c, t, steps = 40, dt = 0.05) => { for (const h of H) if (c.look) h.lookAt(new T.Vector3(...c.look)); for (let i = 0; i < steps; i++) for (const h of H) h.update(dt); cam.position.set(...c.cam); cam.lookAt(...t); film.render(s, cam, 0.016); film.render(s, cam, 0.016); return [film.tris, film.calls]; };
window.H = H; window.film = film; window.ready = 1;
