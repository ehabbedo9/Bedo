// node dev/memory.mjs <scene> …   Opens each scene as a phone would and adds up the pictures and buffers it asks the graphics chip for.
import { createRequire } from 'module'; import { createServer } from 'vite'; const { chromium } = createRequire('/')('playwright');
const port = 5900 + Math.floor(Math.random() * 3000), v = await createServer({ server: { port, strictPort: true, hmr: false }, logLevel: 'error', optimizeDeps: { include: ['three'] } }); await v.listen();
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const n of process.argv.slice(2)) { const cx = await b.newContext({ viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2.5 }), p = await cx.newPage();
  await p.addInitScript(() => { const P = WebGL2RenderingContext.prototype, live = (window.__live = new Map()); let on = {}, unit = 0; const size = (f) => ({ 0x8058: 4, 0x8c43: 4, 0x881a: 8, 0x8814: 16, 0x8229: 1, 0x822b: 2, 0x81a6: 4, 0x88f0: 4, 0x8cac: 4, 0x8c3a: 4, 0x8c3d: 4, 0x822d: 2, 0x822f: 4, 0x1908: 4 })[f] ?? 4;
    const key = (t) => unit + ':' + (t >= 0x8515 && t <= 0x851a ? 0x8513 : t), set = (t, bytes, img) => { const x = on[key(t)]; if (x) live.set(x, { b: bytes, img: img || live.get(x)?.img }); };
    const w = (name, f) => { const o = P[name]; P[name] = function (...a) { f(a); return o.apply(this, a); }; };
    w('activeTexture', ([u]) => (unit = u)); w('bindTexture', ([t, x]) => (on[key(t)] = x)); w('deleteTexture', ([x]) => live.delete(x));
    w('texStorage2D', ([t, l, f, W, H]) => { let s = 0; for (let i = 0; i < l; i++) s += Math.max(1, W >> i) * Math.max(1, H >> i) * size(f); set(t, s * (t === 0x8513 ? 6 : 1)); });
    w('texImage2D', (a) => { if (a.length >= 9 && a[1] === 0) set(a[0], a[3] * a[4] * size(a[2])); }); w('texSubImage2D', ([t]) => { const x = live.get(on[key(t)]); if (x) x.img = true; }); });
  await p.goto(`http://localhost:${port}/?test`); await p.waitForFunction('window.__ready', null, { timeout: 30000 });
  const r = await p.evaluate(async (n) => { const g = window.__game; g.setPausedForScreenshot(true); g.play(n - 1); while (g.state().scene === undefined) await new Promise((r) => setTimeout(r, 50)); while (!document.querySelector('#card').hidden) await new Promise((r) => setTimeout(r, 50)); for (let i = 0; i < 120; i++) { g.step(0.05, i % 20 === 0); await new Promise((r) => setTimeout(r, 0)); } let img = 0, rt = 0; for (const x of window.__live.values()) x.img ? (img += x.b) : (rt += x.b); return { scene: n, pictures: Math.round(img / 1048576), buffers: Math.round(rt / 1048576), dpr: g.state().dpr }; }, +n);
  console.log(JSON.stringify(r)); await cx.close(); }
await b.close(); await v.close(); process.exit(0);
