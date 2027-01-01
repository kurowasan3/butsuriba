// 設問の取り込みを直した4問（v0.7.2・Phase 2-0）を、ブラウザで確かめる
//   ・問題文に小問がすべて番号つきで出る（直す前は本文に断片として残り、番号も入力欄もなかった）
//   ・人が答えを確かめるまで自己採点：記述式の設定でも入力欄が出ず、「自己採点します」と画面に出る
//   ・答え合わせで、答えの枠と小問ごとの解説が出る
//   ・記録は自己採点として残る（md: self・in: 0・欄ごとの自動判定 vd なし）＝自動採点の正誤と混ざらない
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
import { launchBrowser } from './browser.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// 自己採点のまま残す問題（PHY-THD-046・PHY-ESF-008・PHY-ACC-001 は main の修正 32dc24e で採点用の答えが付いたので外した。v0.7.4）
const CASES = { 'PHY-MAG-003': 7 };
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise(r => srv.listen(0, r));
const U = `http://localhost:${srv.address().port}/`;
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const b = await launchBrowser();
try {
  for (const [w, h] of [[390, 844], [1280, 900]]) {
    const page = await b.newPage({ viewport: { width: w, height: h } });
    const errs = []; page.on('pageerror', e => errs.push(e.message));
    page.on('dialog', d => d.accept());
    for (const [ID, n] of Object.entries(CASES)) {
      const tag = `${ID}（幅 ${w}）`;
      await page.goto(U + '#ids=' + ID); await page.waitForTimeout(1800);
      const settings = await page.evaluate(() => (JSON.parse(localStorage.getItem('celestia.v1') || '{}').settings || {}).answer || 'input');
      ok(settings === 'input', `${tag}：解答の形式は既定の記述式のまま`);
      const labels = await page.locator('.qhtml .lb, .q .lb').allInnerTexts();
      const want = Array.from({ length: n }, (_, i) => `(${i + 1})`);
      ok(JSON.stringify(labels) === JSON.stringify(want), `${tag}：小問が (1)〜(${n}) の番号つきで出る ${JSON.stringify(labels)}`);
      ok(!(await page.content()).includes('\\textbf{'), `${tag}：問題文に \\textbf{…} の断片が残っていない`);
      ok(await page.locator('#inputs').count() === 0, `${tag}：入力欄が出ない（自動採点しない）`);
      ok((await page.locator('.pen').innerText()).includes('自己採点'), `${tag}：自己採点であることが画面に出る`);
      await page.locator('#conf button').nth(1).click();
      await page.click('#reveal'); await page.waitForTimeout(600);
      ok((await page.locator('.ans-callout .aa').innerText()).includes(`(${n})`), `${tag}：答えの枠に (${n}) までの答え`);
      ok((await page.locator('#self button').count()) === 3, `${tag}：自己採点のボタン`);
      const before = await page.evaluate(() => ((JSON.parse(localStorage.getItem('celestia.v1') || 'null') || {}).log || []).length);
      await page.locator('#self button[data-g="part"]').click(); await page.waitForTimeout(500);
      const st = await page.evaluate(() => JSON.parse(localStorage.getItem('celestia.v1')));
      const g = st.log.at(-1);
      ok(st.log.length === before + 1 && g.p === ID, `${tag}：記録が1件増える`);
      const solText = await page.locator('.sol').innerText();
      ok(want.every(x => solText.includes(x)), `${tag}：解説に (1)〜(${n}) の見出しがすべて出る`);
      ok(g.md === 'self' && g.in === 0 && g.vd === undefined && g.sg === 'part', `${tag}：自己採点として記録（md ${g.md}・in ${g.in}・vd ${g.vd}・sg ${g.sg}）`);
    }
    ok(errs.length === 0, `幅 ${w}：ページのエラーなし ${errs.join(' / ')}`);
    await page.close();
  }
} finally { await b.close(); srv.close(); }
console.log(`${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
