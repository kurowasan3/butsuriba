// 数式入力・採点の分類の通し操作（v0.7.1。Playwright・Chromium）
//   node tests/e2e_grading.mjs          SHOTS=フォルダ を付けるとスクリーンショットを保存
// PC の幅（1280）とスマートフォンの幅（390）× ライト・ダーク の4通りで：
//   1. 書き方の説明が出る・横にはみ出さない
//   2. 単位を換算して正解（1.2 cm → 12 mm）・丸めの境目は「判定できない」で自己採点に回す（誤りに数えない）
//   3. 単位の次元の誤り（J）・符号の誤り を分けて知らせる。LaTeX の入力
//   4. 典型的な誤答と一致したら、誤概念の「候補」を出す（予測の誤概念の記録 misc には入れない）
//   5. 記録 vd（欄ごとの判定）を残す
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
import { launchBrowser } from './browser.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = process.env.SHOTS || null;
let failed = 0, passed = 0;
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise(r => srv.listen(0, r));
const U = `http://localhost:${srv.address().port}/`;
const b = await launchBrowser();
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };

for (const [w, h, theme] of [[390, 844, 'light'], [390, 844, 'dark'], [1280, 900, 'light'], [1280, 900, 'dark']]) {
  const tag = `${w}px・${theme === 'dark' ? 'ダーク' : 'ライト'}`;
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, serviceWorkers: 'block', colorScheme: theme });
  const page = await ctx.newPage();
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  page.on('dialog', d => d.accept());
  const rec = () => page.evaluate(() => JSON.parse(localStorage.getItem('celestia.v1') || '{}'));
  const shot = async (n) => out && page.screenshot({ path: `${out}/g-${w}-${theme}-${n}.png`, fullPage: true });
  const noOverflow = () => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1);
  await page.goto(U + '#settings'); await page.waitForTimeout(800);
  await page.locator(`#theme button[data-t="${theme}"]`).click(); await page.waitForTimeout(200);
  ok(await page.evaluate(() => document.documentElement.dataset.theme) === theme, `${tag}：テーマ`);

  // ---- THM-HET-204：(1) 12 mm (2) 2.4 mm (3)(4) 記述（自己採点）
  await page.goto(U + '#ids=THM-HET-204'); await page.waitForTimeout(1800);
  ok(await page.locator('.fmt-note').count() === 1, `${tag}：書き方の説明（最初の入力欄の下に1つ）`);
  await page.locator('.fmt-note summary').click();
  ok((await page.locator('.fmt-note').innerText()).includes('72 km/h'), `${tag}：説明を開ける`);
  ok(await noOverflow(), `${tag}：横にはみ出さない（説明を開いたとき）`);
  const inputs = page.locator('#inputs input.answer-input');
  await inputs.nth(0).fill('12 J');
  await inputs.nth(1).fill('2.4');
  await page.locator('#conf button').nth(1).click();
  await page.click('#judge'); await page.waitForTimeout(400);
  ok((await page.locator('#inputs .field[data-k="0"] .inline-err').innerText()).includes('単位の誤り'), `${tag}：J を入れると「単位の誤り」`);
  ok(await page.evaluate(() => document.querySelector('[data-pv="0"]').textContent.includes('J') && !!document.querySelector('[data-pv="0"] .mathrm, [data-pv="0"] .mord.mathrm')), `${tag}：プレビューで J を単位として見せる`);
  ok(await page.locator('#inputs .field[data-k="1"].is-ok').count() === 1, `${tag}：(2) 2.4 は正解`);
  await shot('1-unit');
  await inputs.nth(0).fill('-12');
  await page.click('#judge'); await page.waitForTimeout(400);
  ok((await page.locator('#inputs .field[data-k="0"] .inline-err').innerText()).includes('符号の誤り'), `${tag}：-12 は「符号の誤り」`);
  await inputs.nth(0).fill('1.2 cm');
  await page.click('#judge'); await page.waitForTimeout(800);
  ok(await page.locator('#inputs .field[data-k="0"].is-ok').count() === 1, `${tag}：1.2 cm → 12 mm に換算して正解`);
  // 記述の小問は、聞かれないまま終わらず、自己採点で聞く
  const ask = await page.locator('#feedback').innerText();
  const key = await page.locator('#feedback .anskey').innerText();
  ok(key.includes('大きくなる') && !key.includes('解説を参照'), `${tag}：自己採点の小問の答に、解答例をそのまま出す`);
  ok(await page.locator('#self button').count() >= 2 && ask.includes('自己採点の小問（(3)(4)）'), `${tag}：記述の小問 (3)(4) を自己採点で聞く`);
  await page.locator('#self button[data-g="full"]').click(); await page.waitForTimeout(400);
  ok(await page.locator('.verdict').count() === 1 && (await page.locator('.verdict').innerText()).length > 0, `${tag}：全問正解で答え合わせへ`);
  let st = await rec();
  const lg = (st.log || []).filter(x => x.p === 'THM-HET-204').pop();
  ok(lg && lg.vd === 'cc--' && lg.sg === 'full', `${tag}：記録に欄ごとの判定 vd（${lg && lg.vd}）`);
  ok(await noOverflow(), `${tag}：横にはみ出さない（答え合わせ）`);

  // ---- 丸めの境目：2.45 は判定できない → 自己採点で聞く（誤りに数えない）
  if (w === 390 && theme === 'light') {
    await page.goto(U + '#ids=THM-HET-204'); await page.waitForTimeout(1800);
    await inputs.nth(0).fill('\\frac{12}{1}');
    await inputs.nth(1).fill('2.45');
    await page.locator('#conf button').nth(1).click();
    await page.click('#judge'); await page.waitForTimeout(800);
    ok(await page.locator('#inputs .field[data-k="1"].is-unk').count() === 1 && (await page.locator('#inputs .field[data-k="1"] .inline-err').innerText()).includes('自動では判定できない'), '丸めの境目は「判定できない」（×にしない）');
    ok(await page.locator('#inputs .field[data-k="0"].is-ok').count() === 1, 'LaTeX の \\frac{12}{1} を読む');
    ok(await page.locator('#self button').count() >= 2 && (await page.locator('#feedback').innerText()).includes('(2)') && (await page.locator('#autores').innerText()).includes('自己採点'), '判定できなかった小問 (2) を自己採点で聞く（結果の表示にも書く）');
    await shot('2-unknown');
    await page.locator('#self button[data-g="full"]').click(); await page.waitForTimeout(400);
    st = await rec();
    const l2 = (st.log || []).filter(x => x.p === 'THM-HET-204').pop();
    ok(l2.vd === 'cx--' && l2.sg === 'full', `判定不能は記録で x・自己採点で正解にできる（${l2.vd} ${l2.sg}）`);

    // ---- 典型的な誤答 → 誤概念の候補（misc には入れない）
    await page.goto(U + '#ids=WAV-CON-101'); await page.waitForTimeout(1800);
    const ins = page.locator('#inputs input.answer-input');
    await ins.nth(0).fill('2'); await ins.nth(1).fill('1/2'); await ins.nth(2).fill('λ'); await ins.nth(3).fill('0');
    await page.locator('#conf button').nth(1).click();
    await page.click('#judge'); await page.waitForTimeout(400);
    await page.click('#giveup'); await page.waitForTimeout(800);
    if (await page.locator('#self button').count()) { await page.locator('#self button[data-g="part"]').click(); await page.waitForTimeout(400); }
    ok(await page.locator('.hint-mc').count() === 1 && (await page.locator('.hint-mc').innerText()).includes('候補'), '典型的な誤答と一致 → 誤概念の「候補」を出す');
    st = await rec();
    const l3 = (st.log || []).filter(x => x.p === 'WAV-CON-101').pop();
    ok(l3 && Array.isArray(l3.mh) && l3.mh[0].mc === 'MC-WAVE-SPEED-FREQ' && l3.mh[0].cf === 'match', '記録に候補 mh（誤概念・小問・一致）');
    ok(!st.misc || !st.misc['MC-WAVE-SPEED-FREQ'], '採点の結果から、予測の誤概念の記録（misc）には入れない');
    await shot('3-candidate');
  }
  ok(errs.length === 0, `${tag}：コンソールのエラーなし（${errs.slice(0, 3).join(' / ')}）`);
  await ctx.close();
}
await b.close(); srv.close();
console.log(`e2e_grading: ${passed} 件 OK${failed ? `、${failed} 件失敗` : ''}`);
process.exitCode = failed ? 1 : 0;
