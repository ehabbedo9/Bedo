// node dev/shot.mjs out.png 'query' '{"cam":[..]}' '[target]' [w] [h]   (several shots separated by '--')
import { createRequire } from 'module'; import { createServer } from 'vite'; const { chromium } = createRequire('/')('playwright');
const port = 5200 + Math.floor(Math.random() * 700), v = await createServer({ server: { port, strictPort: true, hmr: false }, logLevel: 'error', optimizeDeps: { include: ['three'] } }); await v.listen();
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const jobs = process.argv.slice(2).join('\u0001').split('\u0001--\u0001').map((x) => x.split('\u0001'));
for (const [out, q, c, t, w = 720, h = 720] of jobs) { const p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('console', (m) => m.type() === 'error' && console.log(m.text().slice(0, 600))); p.on('pageerror', (e) => console.log(String(e.stack).slice(0, 500)));
  await p.goto(`http://localhost:${port}/dev/${q.startsWith('sets=') ? 'sets' : 'people'}.html?${q}`); await p.waitForFunction('window.ready', null, { timeout: 25000 }); console.log(out, JSON.stringify(await p.evaluate(([c, t]) => window.shot(c, t), [JSON.parse(c), JSON.parse(t)]))); await p.screenshot({ path: out }); await p.close(); }
await b.close(); await v.close(); process.exit(0);
