import { copyFileSync, mkdirSync, rmSync, createReadStream } from 'node:fs';
import { defineConfig } from 'vite';

// Relative URLs and no CDN: everything ships inside the APK.
// The face reader's runtime is taken from its package instead of being committed; it loads only if the player turns the camera on.
const FROM = 'node_modules/@mediapipe/tasks-vision/wasm/', FILES = ['vision_wasm_internal.js', 'vision_wasm_internal.wasm'];
const face = { name: 'face-runtime', closeBundle() { if (process.env.VITE_NO_CAMERA === '1') { rmSync('dist/assets/face', { recursive: true, force: true }); return; } mkdirSync('dist/assets/face', { recursive: true }); for (const f of FILES) copyFileSync(FROM + f, 'dist/assets/face/' + f); },
  configureServer(s) { s.middlewares.use((q, r, next) => { const f = FILES.find((n) => q.url.split('?')[0].endsWith('/assets/face/' + n)); if (!f) return next(); r.setHeader('content-type', f.endsWith('js') ? 'text/javascript' : 'application/wasm'); createReadStream(FROM + f).pipe(r); }); } };
export default defineConfig({ base: './', plugins: [face], build: { target: 'es2022', chunkSizeWarningLimit: 1200 } });
