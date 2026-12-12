// 問題の確認の台帳と、手元専用の確認サーバー（tools/review_server.py）のテスト（v0.7.1）
// 本物の content/reviews.json は使わない（BUTSURIBA_REVIEWS で一時ファイルに）
import { spawn, execFileSync } from 'child_process';
import fs from 'fs';
import http from 'http';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'rv-')), 'reviews.json');
fs.copyFileSync(path.join(ROOT, 'content', 'reviews.json'), tmp);
const port = 18000 + Math.floor(Math.random() * 1000);
const srv = spawn('python3', [path.join(ROOT, 'tools', 'review_server.py'), '--port', String(port)], { env: { ...process.env, BUTSURIBA_REVIEWS: tmp } });
const U = `http://127.0.0.1:${port}`;
for (let i = 0; i < 50; i++) { try { await (await fetch(U + '/api/review')).text(); break; } catch { await new Promise(r => setTimeout(r, 200)); } }
try {
  const r0 = await (await fetch(U + '/api/review')).json();
  ok(r0.ledger.checks.length === 12 && r0.ledger.queue.length === 50, `確認項目12・最初の50問（${r0.ledger.queue.length}）`);
  ok(r0.problems.length === 947 && r0.problems.every(p => p.hv === false), '公開947問・人間確認済み0問');
  const id = r0.ledger.queue[0].id;
  // 応答の本文はかならず読み切る（読み残すと Node の fetch が次の接続で失敗することがある）
  const post = async (body, headers = {}) => { const res = await fetch(`${U}/api/review/${id}`, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) }); const t = await res.text(); return { status: res.status, json: async () => JSON.parse(t), text: async () => t }; };
  // fetch は ../ を自分で縮めるので、そのまま送るときは http.get で
  const raw = (u) => new Promise(res => http.get({ host: '127.0.0.1', port, path: u }, r2 => { r2.resume(); res(r2.statusCode); }));
  const st = async (u) => { const res = await fetch(U + u); await res.text(); return res.status; };
  const checks = Object.fromEntries(r0.ledger.checks.map(c => [c.id, true]));
  // 人間確認済みは、12項目がそろわないと保存しない
  let r = await post({ state: 'human_ok', checks: { ...checks, answer: null }, reviewer: 'テスト' });
  ok(r.status === 400 && (await r.json()).error.includes('answer'), '項目が欠けた「人間確認済み」は保存しない');
  r = await post({ state: 'human_ok', checks });
  ok(r.status === 400, '確認者がいない「人間確認済み」は保存しない');
  r = await post({ state: 'needs_fix', checks: { ...checks, units: false }, reviewer: 'テスト', notes: '単位が違う', note: '1回目' });
  ok(r.status === 200, '要修正を保存');
  r = await post({ state: 'human_ok', checks: { ...checks, figure: null, na: ['figure'] }, reviewer: 'テスト', note: '2回目' });
  const j = await r.json();
  ok(r.status === 200 && j.hv === true && j.item.history.length >= 2 && /^\d{4}-\d{2}-\d{2}$/.test(j.item.date) && /^[0-9a-f]{16}$/.test(j.item.hash), '12項目（該当なしを含む）＋確認者で人間確認済み・履歴2件・日付とハッシュ');
  // 「該当なし」だけでは人間確認済みにできない（問題文・答え・解説・採点の指定・単位は必ず確認）
  r = await post({ state: 'human_ok', checks: { na: r0.ledger.checks.map(c => c.id) }, reviewer: 'テスト' });
  ok(r.status === 400 && (await r.json()).error.includes('該当なしにできない'), '全部「該当なし」の人間確認済みは保存しない');
  r = await post({ state: 'human_ok', checks: { ...checks, answer: null, na: ['answer'] }, reviewer: 'テスト' });
  ok(r.status === 400, '答えを「該当なし」にした人間確認済みは保存しない');
  // 問題が変わったあと：付け直さないと人間確認済みに戻せない（台帳のハッシュを古くして試す）
  {
    const led0 = JSON.parse(fs.readFileSync(tmp, 'utf8')); led0.items[id].hash = '0000000000000000'; fs.writeFileSync(tmp, JSON.stringify(led0));
    r = await post({ state: 'human_ok', checks: { ...checks, figure: null, na: ['figure'] }, reviewer: 'テスト', notes: 'メモだけ直した' });
    ok(r.status === 400 && (await r.json()).error.includes('問題が変わって'), '問題が変わったあと、付け直さずに人間確認済みで保存しない');
    r = await post({ state: 'human_ok', checks: { ...checks, figure: null, na: ['figure'] }, notes: 'x', reconfirm: true });
    ok(r.status === 400 && (await r.json()).error.includes('確認者'), '確認者は前のものを引き継がない');
    r = await post({ state: 'human_ok', checks: { ...checks, figure: null, na: ['figure'] }, reviewer: 'テスト', reconfirm: true, note: '再確認' });
    ok(r.status === 200, '付け直せば人間確認済みに戻せる');
  }
  // ほかのサイトからの書き込みは断る
  r = await post({ state: 'unchecked' }, { Origin: 'https://evil.example' });
  ok(r.status === 403, 'ほかのオリジンからの書き込みは断る');
  r = await post({ state: 'unchecked' }, { Origin: 'http://localhost:3000' });
  ok(r.status === 403, '同じ端末でも別のポート（ほかの開発サーバー）からの書き込みは断る');
  // 読めるのは決めたフォルダだけ
  ok(await st('/content/reviews.json') === 404 && await st('/tools/review_server.py') === 404 && await st('/data/../tools/review_lib.py') === 404 && await raw('/js/../content/reviews.json') === 404 && await raw('/js/../.git/config') === 404, '台帳・サーバーのファイル・上のフォルダは配らない');
  ok(await st('/tools/review/') === 200 && await st('/js/grading.js') === 200, '確認の画面と採点のモジュールは配る');
  // CSV：書き出し → 読み込み（不正な行は読み飛ばす）
  const csv = await (await fetch(U + '/api/csv')).text();
  ok(csv.includes(id) && csv.includes('human_ok') && csv.split('\n')[0].includes('statement'), 'CSV に書き出す');
  const bad = csv.trimEnd() + '\nXXX-YYY-999,human_ok,a,2026-01-01,,1,1,1,1,1,1,1,1,1,1,1,1,\n' + `${r0.ledger.queue[1].id},human_ok,テスト,2026-01-01,,1,1,,1,1,1,1,1,1,1,1,1,\n`;
  const ci = await (await fetch(U + '/api/csv', { method: 'POST', headers: { 'Content-Type': 'text/csv' }, body: bad })).json();
  ok(ci.ok === 0 && ci.unchanged === 50 && ci.skipped.length === 2, `CSV の読み込み：変わらない50行は履歴を増やさず、不正な2行（ない問題・項目の欠けた確認済み）は読み飛ばす（${JSON.stringify(ci)}）`);
  const ci2 = await (await fetch(U + '/api/csv', { method: 'POST', headers: { 'Content-Type': 'text/csv' }, body: csv.replace(`${r0.ledger.queue[1].id},unchecked`, `${r0.ledger.queue[1].id},in_review`) })).json();
  ok(ci2.ok === 1 && ci2.unchanged === 49, `CSV で変えた1行だけ反映（${JSON.stringify(ci2)}）`);
  // アプリ用データ：人間確認済みは hv、確認のあと問題が変わったら数えない
  const led = JSON.parse(fs.readFileSync(tmp, 'utf8'));
  ok(led.items[id].state === 'human_ok', '台帳に保存された');
  const out = execFileSync('python3', ['-c', `
import sys; sys.path.insert(0, '${ROOT}/tools')
import review_lib as RV, content_lib as C, json, copy
led = RV.load('${tmp}')
p = {q['id']: q for _, q in C.load_problems()}['${id}']
print(RV.is_human_ok(led['items']['${id}'], p))
p2 = copy.deepcopy(p); p2['answer']['parts'][0]['tex'] += ' '
print(RV.is_human_ok(led['items']['${id}'], p2))
`]).toString().trim().split('\n');
  ok(out[0] === 'True' && out[1] === 'False', '問題が変われば人間確認済みに数えない');
} finally {
  srv.kill();
}
console.log(`review.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
