// S2（電磁気・熱・原子）のシミュレーションをブラウザで開いて確かめる（Playwright・Chromium。v0.7.5）
//   node tests/e2e_sim_s2.mjs        SHOTS=フォルダ を付けるとスクリーンショットを保存（390px・PC 幅、ライト・ダーク）
//   ・一覧に出て、#sim=<ID> でプレーヤーが開き、アニメーションが描かれ、グラフが 2 つ以上あり、横にはみ出さない
//   ・スライダーを端から端まで動かしてもエラーにならない
//   ・適用範囲の注意：elm.hall は発展の注意を出し、近似を使えない条件（金属）では時間変化のグラフと数値を止める
//   data/knowledge.json は書き換えない。配信するときだけ、登録簿を content/simulations.json の今の中身にする（data を作り直す前でも確かめられるように）
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
import { launchBrowser } from './browser.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = process.env.SHOTS || null;
const IDS = ['elm.hall', 'atom.hydrogen', 'elm.lc', 'thermo.maxwell', 'thermo.cycle', 'elm.generator', 'elm.transformer', 'elm.capacitor', 'elm.wheatstone', 'thermo.adiabatic', 'atom.xray'];
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  if (p === '/data/knowledge.json') {
    const k = JSON.parse(fs.readFileSync(f, 'utf8')); k.simulations = JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations;
    r.writeHead(200, { 'Content-Type': 'application/json' }); return r.end(JSON.stringify(k));
  }
  r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise(r => srv.listen(0, r));
const U = `http://localhost:${srv.address().port}/`;
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const b = await launchBrowser();
for (const [vw, vh, tag] of [[390, 844, 'm'], [1280, 900, 'd']]) for (const scheme of ['light', 'dark']) {
  const ctx = await b.newContext({ viewport: { width: vw, height: vh }, colorScheme: scheme });
  const page = await ctx.newPage();
  await page.addInitScript(() => { if (navigator.serviceWorker) navigator.serviceWorker.register = () => Promise.resolve(); });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const where = `${vw}px・${scheme}`;
  if (tag === 'm' && scheme === 'light') {
    await page.goto(U + '#sim'); await page.waitForTimeout(1200);
    const hrefs = await page.locator('a.sim-card').evaluateAll(as => as.map(a => a.getAttribute('href')));
    ok(IDS.every(id => hrefs.includes(`#sim=${id}`)), `一覧に ${IDS.length} 個のシミュレーションが出る`);
  }
  for (const id of IDS) {
    await page.goto(U + '#sim=' + id); await page.waitForTimeout(900);
    if (!(await page.locator('.sp-canvas').count())) { ok(false, `${id}：プレーヤーが開く（${where}）`); continue; }
    const played = !(await page.locator('.sp-bar').isHidden());
    if (played) { await page.locator('.sp-play').click(); await page.waitForTimeout(600); await page.locator('.sp-play').click(); }
    // アニメーションが描かれている（いろいろな色の画素がある）
    const ink = await page.locator('.sp-canvas').evaluate(c => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, seen = new Set(); for (let i = 0; i < d.length; i += 4 * 7) seen.add(`${d[i] >> 4},${d[i + 1] >> 4},${d[i + 2] >> 4}`); return seen.size; });
    ok(ink > 8, `${id}：アニメーションが描かれる（色 ${ink}）（${where}）`);
    if (played) ok(+(await page.locator('.sp-seek').inputValue()) > 0, `${id}：再生すると時刻が進む（${where}）`);
    ok(await page.locator('.sp-plots canvas').count() >= 2, `${id}：グラフが 2 つ以上（${where}）`);
    ok(!(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)), `${id}：横にはみ出さない（${where}）`);
    if (out) await page.screenshot({ path: `${out}/${id}-${tag}-${scheme}.png`, fullPage: true });
    if (tag === 'm' && scheme === 'light') {
      for (const inp of await page.locator('.sp-param input').all()) { await inp.evaluate(e => { e.value = e.max; e.dispatchEvent(new Event('input')); }); await inp.evaluate(e => { e.value = e.min; e.dispatchEvent(new Event('input')); }); }
      await page.evaluate(() => localStorage.clear());
    }
  }
  // 適用範囲の注意（elm.hall）
  if (tag === 'm') {
    await page.goto(U + '#sim=elm.hall'); await page.waitForTimeout(900);
    ok((await page.locator('.sp-warn .sp-adv').innerText()).includes('発展'), `elm.hall：プレーヤーに発展の注意（${where}）`);
    ok(await page.locator('.sp-plots canvas').count() === 2 && !(await page.locator('.sp-stopped').count()), `elm.hall：近似を使える条件では時間変化のグラフを出す（${where}）`);
    await page.locator('input[data-k="metal"]').evaluate(e => { e.value = 1; e.dispatchEvent(new Event('input')); }); await page.waitForTimeout(200);
    const warn = await page.locator('.sp-warn').innerText(), cells = await page.locator('.sp-readout tbody').first().innerText();
    ok(await page.locator('.sp-plots canvas').count() === 0 && warn.includes('金属') && warn.includes('グラフ'), `elm.hall：金属ではグラフを止め、理由を出す（${where}）`);
    ok(/ホール電場 E_y\s*—/.test(cells) && !/キャリアの速度 v_x\s*—/.test(cells), `elm.hall：金属では発展の量の数値を出さず、定常の量は出す（${where}）`);
    await page.locator('input[data-k="metal"]').evaluate(e => { e.value = 0; e.dispatchEvent(new Event('input')); }); await page.waitForTimeout(200);
    ok(await page.locator('.sp-plots canvas').count() === 2, `elm.hall：条件を戻すとグラフも戻る（${where}）`);
    await page.evaluate(() => localStorage.clear());
    await page.goto(U + '#sim=atom.xray'); await page.waitForTimeout(800);
    for (const [k, v] of [['Z', 42], ['V', 10]]) await page.locator(`input[data-k="${k}"]`).evaluate((e, x) => { e.value = x; e.dispatchEvent(new Event('input')); }, v);
    await page.waitForTimeout(200);
    ok((await page.locator('.sp-warn').innerText()).includes('特性X線（K系列）は出ません'), `atom.xray：電圧が足りないと特性X線が出ないと注意（${where}）`);
    await page.evaluate(() => localStorage.clear());
  }
  ok(errs.length === 0, `エラーが出ない（${where}）${errs.slice(0, 3).join(' / ')}`);
  await ctx.close();
}
await b.close(); srv.close();
console.log(`e2e_sim_s2：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
