// 予測 → 実験 → 比較 → 考え方のくせ → 確かめ直し の通し操作（v0.7。Playwright・Chromium・スマートフォンの幅）
//   node tests/e2e_predict.mjs          SHOTS=フォルダ を付けるとスクリーンショットを保存
// 1. シミュレーションの「予測してから実験」：確定するまで結果が出ない → 外れる選択肢を選ぶ → 実験 → 比較と誤概念の記録
// 2. 「考え方のくせ」：記録が出る → 1日後には「確かめ直す」→ 別の問い（問題の予測）で正しく予測 → 状態が進む
// 3. 問題の中の予測（実験つき）・自由実験（範囲外の値は断る → 実験 → 判定）
// 4. 記録の形（予測は消えない・誤概念の n/last）と、再読み込みしても残ること
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
import { launchBrowser } from './browser.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = process.env.SHOTS || null;
const SHOT = !!out;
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
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, serviceWorkers: 'block' });
const page = await ctx.newPage();
const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
page.on('dialog', d => d.accept());
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const shot = async (n) => SHOT && page.screenshot({ path: `${out}/${n}.png`, fullPage: true });
const rec = () => page.evaluate(() => JSON.parse(localStorage.getItem('celestia.v1') || '{}'));

// ---- 1. シミュレーションのページから予測 → 実験
await page.goto(U + '#sim=atom.photoelectric'); await page.waitForTimeout(1800);
ok(await page.locator('#simexp .exp-row').count() >= 2, 'シミュレーションのページに「予測してから実験」の一覧（登録した実験＋自由実験）');
await page.locator('#simexp a[href="#exp=EXP-PHO-001"]').click(); await page.waitForTimeout(1200);
ok(await page.locator('.pred-card .pred-cond').count() === 1, '実験の条件（変える条件・測る量・そのほかの条件）を出す');
ok(await page.locator('.pred-go').isDisabled(), '選ぶまで確定できない');
ok(await page.locator('.pred-table').count() === 0 && await page.locator('.pred-verdict').count() === 0, '確定する前は結果を出さない');
await page.locator('.pred-choices .choice[data-c="c"]').click();   // 「変わらない（光の強さが同じなので）」＝誤概念
await page.fill('.pred-reason textarea', '光の強さが同じだから');
await shot('1-predict');
await page.click('.pred-go'); await page.waitForTimeout(300);
ok(await page.locator('.pred-run').count() === 1 && await page.locator('.pred-table').count() === 0, '確定後も、実験するまで結果は出さない');
let st = await rec();
ok(st.predictions && st.predictions.length === 1 && st.predictions[0].p === 'EXP-PHO-001' && st.predictions[0].ok === null && st.predictions[0].r === '光の強さが同じだから', '予測の確定を保存（結果はまだ null・理由つき）');
await page.click('.pred-run'); await page.waitForTimeout(1500);
ok(await page.locator('.pred-table tbody tr').count() === 2, '実験：2つの条件の測定値');
ok((await page.locator('.pred-rel').innerText()).includes('増えた'), '実験の結果：阻止電圧は大きくなった');
ok(await page.locator('.pred-card.is-ng .pred-verdict').count() === 1, '予測と違ったことを示す');
ok(await page.locator('.misc-card .misc-type').count() === 1, '誤概念のカード（種類つき）');
ok(await page.locator('.pred-laws a[href^="#law="]').count() >= 1, '関連する法則へのリンク');
ok(await page.locator('.pred-sim canvas').count() >= 1, '結果の下に2つの条件を切り替えられるシミュレーション');
await shot('2-compare');
st = await rec();
const p0 = st.predictions[0];
ok(p0.ok === false && p0.ran === 1 && p0.mc === 'MC-PHOTO-INTENSITY' && p0.res && p0.res.rel === 'up', '予測の記録に結果を書き足す');
const m0 = st.misc['MC-PHOTO-INTENSITY'];
ok(m0 && m0.n === 1 && m0.s === 'open' && m0.due > Date.now(), '誤概念を記録（n=1・翌日に確かめ直す）');

// ---- 2. 考え方のくせ → 1日後の確かめ直し
await page.goto(U + '#misc'); await page.waitForTimeout(1200);
ok(await page.locator('.misc-item[data-mc="MC-PHOTO-INTENSITY"]').count() === 1, '「考え方のくせ」に記録が出る');
// 時刻を進める代わりに、確かめ直す時期を過去にして再読み込み
await page.evaluate(() => { const s = JSON.parse(localStorage.getItem('celestia.v1')); s.misc['MC-PHOTO-INTENSITY'].due = Date.now() - 1000; localStorage.setItem('celestia.v1', JSON.stringify(s)); });
await page.goto(U + '#today'); await page.reload(); await page.waitForTimeout(1800);
ok(await page.locator('a.c-row[href="#misc"]').count() === 1, '「今日の学習」に確かめ直しの案内');
await page.goto(U + '#misc'); await page.waitForTimeout(1500);
const re = page.locator('.misc-item[data-mc="MC-PHOTO-INTENSITY"] a.btn[href^="#exp="]');
ok(await re.count() === 1, '「別の問いで予測し直す」');
const href = await re.getAttribute('href');
ok(href && !href.includes('EXP-PHO-001') && href.endsWith('~MC-PHOTO-INTENSITY'), `直前に外れた問いとは別の問いで確かめ直す（${href}）`);
await shot('3-misc');
await re.click(); await page.waitForTimeout(1800);
ok((await page.locator('.kicker').first().innerText()).includes('確かめ直し'), '確かめ直しのページ');
// 正解の選択肢を選ぶ（問題の予測なので、answer は data から）
const id = href.slice(5).split('~')[0];
const unit = JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'), 'utf8')).problems.find(e => e.id === id);
let answer;
if (unit) answer = JSON.parse(fs.readFileSync(path.join(root, `data/f-${unit.f}.json`), 'utf8'))[id].predict.answer;
else answer = JSON.parse(fs.readFileSync(path.join(root, 'content/experiments.json'), 'utf8')).experiments.find(x => x.id === id).answer;
await page.locator(`.pred-choices .choice[data-c="${answer}"]`).click();
await page.click('.pred-go'); await page.waitForTimeout(200);
await page.click('.pred-run'); await page.waitForTimeout(1500);
ok(await page.locator('.pred-card.is-ok').count() === 1 && (await page.locator('.pred-recheck').innerText()).includes('正しく予測'), '確かめ直しで正しく予測できた');
st = await rec();
const m1 = st.misc['MC-PHOTO-INTENSITY'];
ok(m1.s === 'checking' && m1.n === 1 && m1.chk.length === 1 && m1.chk[0].ok === true, '確かめ直しの結果を記録（n は増えない・1回確かめられた）');
ok(st.predictions.length === 2 && st.predictions[1].re === 'MC-PHOTO-INTENSITY', '確かめ直しの予測も記録（re つき）');
await shot('4-recheck');
// 同じ画面で「もう一度予測する」→ 正しく答えても、確かめ直しとしては数えない（数秒で「確かめられた」にしない）
await page.click('.pred-again'); await page.waitForTimeout(200);
await page.locator(`.pred-choices .choice[data-c="${answer}"]`).click();
await page.click('.pred-go'); await page.waitForTimeout(200);
await page.click('.pred-run'); await page.waitForTimeout(1500);
st = await rec();
ok(st.misc['MC-PHOTO-INTENSITY'].s === 'checking' && st.misc['MC-PHOTO-INTENSITY'].chk.length === 1 && st.predictions.length === 3 && !st.predictions[2].re, 'やり直しは予測として残すが、確かめ直しには数えない');
// 時期の前に確かめ直しのリンクを開いても、練習として記録するだけ
await page.goto(U + href.replace('#', '#')); await page.reload(); await page.waitForTimeout(1500);
ok((await page.locator('.exp-page').innerText()).includes('練習として記録'), '時期の前の確かめ直しは「練習」と知らせる');
await page.locator(`.pred-choices .choice[data-c="${answer}"]`).click();
await page.click('.pred-go'); await page.waitForTimeout(200); await page.click('.pred-run'); await page.waitForTimeout(1500);
st = await rec();
ok(st.misc['MC-PHOTO-INTENSITY'].s === 'checking' && st.misc['MC-PHOTO-INTENSITY'].chk.length === 1, '時期の前の確かめ直しは状態を進めない');

// ---- 3. 問題の中の予測（実験つき）
await page.goto(U + '#settings'); await page.waitForTimeout(800);
await page.locator('#amode button[data-m="self"]').click(); await page.waitForTimeout(200);   // 自己採点：答え合わせを1回で
await page.goto(U + '#ids=MEC-SHM-001'); await page.waitForTimeout(2000);
ok(await page.locator('#predslot .pred-card').count() === 1, '問題の中に予測のカード');
ok(await page.locator('#predslot .pred-cond').count() === 1, '問題の予測にも実験の条件');
await page.locator('#predslot .choice[data-c="e"]').click();      // 2倍（MC-SHM-PERIOD-LINEAR-M）
await page.click('#predslot .pred-go'); await page.waitForTimeout(200);
ok(await page.locator('#predslot .pred-run').isDisabled() && (await page.locator('#predslot').innerText()).includes('答え合わせのあと'), '問題の中では、答え合わせまで実験と考え方を出さない（小問の答えを先に見せない）');
ok(await page.locator('#predslot .pred-verdict').count() === 0, '答え合わせの前は、予測の正解も出さない');
await page.locator('#conf button').nth(1).click(); await page.click('#reveal'); await page.waitForTimeout(800);
ok(!(await page.locator('#predslot .pred-run').isDisabled()), '答え合わせのあとで実験できる');
await page.click('#predslot .pred-run'); await page.waitForTimeout(1500);
ok((await page.locator('#predslot .pred-rel').innerText()).includes('1.414'), '問題の予測の実験：周期は √2 倍');
await shot('5-problem-predict');
st = await rec();
ok(st.misc['MC-SHM-PERIOD-LINEAR-M'] && st.misc['MC-SHM-PERIOD-LINEAR-M'].n === 1, '問題の予測からも誤概念を記録');

// ---- 3''. 2つの条件で測れない予測（問題 ATM-HLF-101：1つの条件で見るだけ）
await page.goto(U + '#exp=ATM-HLF-101'); await page.waitForTimeout(1800);
await page.locator('.pred-choices .choice[data-c="b"]').click();
await page.click('.pred-go'); await page.waitForTimeout(200);
ok((await page.locator('.pred-run').innerText()).includes('答えと考え方'), '測れない予測は「答えと考え方を見る」');
await page.click('.pred-run'); await page.waitForTimeout(1500);
ok(await page.locator('.pred-table').count() === 0 && !(await page.locator('.pred-card').innerText()).includes('測れなかった'), '測れない予測で「測れなかった」と出さない');
ok(await page.locator('.pred-sim canvas').count() >= 1 && await page.locator('.pred-card.is-ok').count() === 1, '条件のシミュレーションを見せて、正解を示す');

// ---- 3'. 自由実験
await page.goto(U + '#exp=free:thermo.pv'); await page.waitForTimeout(1500);
ok(!(await page.locator('.f-key option').allInnerTexts()).some(t => t.includes('等温')), '自由実験：選択肢のパラメータ（変化の種類）は「変える条件」に出さない');
await page.goto(U + '#exp=free:mech.spring'); await page.waitForTimeout(1500);
await page.selectOption('.f-key', 'm');
await page.fill('.f-a', '1'); await page.fill('.f-b', '99');
await page.click('.f-rel button[data-r="up"]');
await page.click('.pred-go'); await page.waitForTimeout(200);
ok(await page.locator('.f-err').isVisible(), '自由実験：範囲外の値は断る');
await page.fill('.f-b', '4.04'); await page.fill('.f-ratio', '2');
await page.click('.pred-go'); await page.waitForTimeout(200);
ok((await page.locator('.f-err').innerText()).includes('刻み') && (await page.inputValue('.f-b')) === '4', '自由実験：刻みに合わない値は、そろえた値を見せてから確定させる');
await page.click('.pred-go'); await page.click('.pred-run'); await page.waitForTimeout(1500);
ok(await page.locator('.pred-card.free.is-ok').count() === 1, '自由実験：質量4倍で周期2倍の予測は正しい');
await shot('6-free');
st = await rec();
const fp = st.predictions.find(x => x.p === 'free:mech.spring');
ok(fp && fp.ok === true && fp.ran === 1 && fp.ratio === 2 && fp.res.ratio > 1.99 && fp.res.ratio < 2.01, '自由実験の記録');

// ---- 4. 定着度のまとめと、再読み込み後も残る
await page.goto(U + '#map'); await page.reload(); await page.waitForTimeout(1800);
const stats = await page.locator('.stat-row').first().innerText();
ok(stats.includes('7') && stats.includes('予測した'), `定着度に予測と実験のまとめ（${stats.replace(/\s+/g, ' ')}）`);
ok(await page.locator('a.misc-link').count() === 1, '定着度から「考え方のくせ」へ');
await shot('7-map');
const after = await rec();
ok(after.predictions.length === 7 && Object.keys(after.misc).length === 2, `再読み込みしても記録が残る（予測 ${after.predictions.length}件）`);
ok(errs.length === 0, 'コンソールにエラーなし ' + errs.slice(0, 3).join(' | '));

await b.close(); srv.close();
console.log(`e2e_predict: ${passed} 件 OK${failed ? `、${failed} 件失敗` : ''}`);
process.exitCode = failed ? 1 : 0;
