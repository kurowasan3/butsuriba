// 問題の内容の版と学習記録（v0.9.1。js/revisions.js・store.js の版つきの合わせ方・tools/check_revisions.py）
//   node tests/revisions.test.mjs
// 同じ ID のまま本質的に作り直した問題（content/revisions.json の major）では、作り直す前の記録を
// 復習・定着度・統計に使わない（記録は消さない）ことを確かめる。Lemma v0.70.14 と同じ決まり。
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
import { currentView, archivedOf, isCurrentLog, currentStat, logTag, statTag, epochOf } from '../js/revisions.js';
import { mergeState } from '../js/store.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let fail = 0, pass = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };

const A = { id: 'A' }, B = { id: 'B', ep: 2, rs: 5000 };
const byId = new Map([['A', A], ['B', B]]);

ok(epochOf(A) === 1 && epochOf(B) === 2, '版：ep が無ければ 1');
ok(JSON.stringify(logTag(A)) === '{"v":1}' && JSON.stringify(statTag(A)) === '{}' && JSON.stringify(statTag(B)) === '{"v":2}', '書くときの版の印：解答の記録は常に、復習状態は改題した問題だけ');
ok(isCurrentLog({ p: 'B', t: 1 }, B) === false && isCurrentLog({ p: 'B', t: 9999, v: 2 }, B) && isCurrentLog({ p: 'A', t: 1 }, A), 'v の無い記録は版 1（改題した問題では旧版）');

const st = {
  log: [{ p: 'A', t: 1, g: 3 }, { p: 'B', t: 2, g: 4 }, { p: 'B', t: 6000, g: 4 }, { p: 'B', t: 7000, g: 2, v: 2 }],
  pstat: { A: { last: 1, reps: 1 }, B: { last: 6000, reps: 2 } },
  problems: { A: { last: 1, n: 1 }, B: { last: 7000, n: 3 } },
  explains: { B: [{ t: 2, text: '旧' }, { t: 7000, text: '新', v: 2 }] },
};
const before = JSON.stringify(st);
const v = currentView(st, byId);
ok(JSON.stringify(st) === before, '見かけの記録を作っても、保存されている記録は変えない');
ok(v.log.length === 2 && v.log.every(l => l.p === 'A' || l.v === 2), '旧版の解答の記録（v の無いもの）は除く。改題後でも古いアプリの記録は旧版に数える');
ok(!v.pstat.B && v.pstat.A, '旧版の復習状態は使わない（新しい問題として復習を始める）');
ok(v.problems.B.n === 1 && v.problems.B.last === 7000, '解いた回数は今の版の記録の数に数え直す');
ok(v.explains.B.length === 1 && v.explains.B[0].text === '新', 'メモも今の版だけ');
{ const s2 = { log: [{ p: 'A', t: 1, g: 3 }], pstat: {}, problems: {} }; ok(currentView(s2, new Map([['A', A]])) === s2, '改題した問題が無ければ同じオブジェクトを返す（速い）'); }
const ar = archivedOf(st, B);
ok(ar && ar.count === 2 && ar.since === 5000 && ar.epoch === 2, '注記：旧版の記録の回数と作り直した時刻');
ok(archivedOf(st, A) === null, '改題していない問題には注記を出さない');
ok(currentStat({ last: 1 }, B) === undefined && currentStat({ last: 1, v: 2 }, B).last === 1, '書く前の復習状態：旧版なら無かったものとして扱う');

// 同期で2台の記録を合わせる：版の違う復習状態は新しい版を採る。版の印は消さない
{
  const base = { schema: 5, log: [], pstat: {}, problems: {}, explains: {}, bookmarks: {}, predictions: [], misc: {}, cards: {}, settings: {}, practice: {} };
  const L = { ...base, log: [{ p: 'B', t: 6000, g: 4 }], pstat: { B: { last: 6000, reps: 3, S: 10, D: 5 } }, problems: { B: { last: 6000, n: 1 } } };
  const R = { ...base, log: [{ p: 'B', t: 5500, g: 2, v: 2 }], pstat: { B: { last: 5500, reps: 1, S: 1, D: 5, v: 2 } }, problems: { B: { last: 5500, n: 1, v: 2 } } };
  const m = mergeState(L, R);
  ok(m.pstat.B.v === 2 && m.pstat.B.reps === 1, '版の違う復習状態は、時刻が古くても新しい版の方を採る');
  ok(m.problems.B.v === 2 && m.log.length === 2, '解いた問題の版の印は大きい方を残し、解答の記録は両方残す');
}

// 台帳の点検ツールが今のデータで通る
try {
  const out = execFileSync('python3', [path.join(root, 'tools/check_revisions.py')], { cwd: root, encoding: 'utf8' });
  ok(/すべて一致/.test(out), '台帳と今の問題が一致する');
} catch (e) { ok(false, `台帳の点検：${(e.stdout || '') + (e.stderr || '')}`); }
// 索引に版が出ている（改題した問題に ep・rs）
{
  const led = JSON.parse(fs.readFileSync(path.join(root, 'content/revisions.json'), 'utf8'));
  const idx = JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'), 'utf8'));
  const majors = Object.entries(led.problems).filter(([, r]) => r.epoch > 1).map(([k]) => k);
  const withEp = idx.problems.filter(e => e.ep > 1);
  ok(majors.length > 0 && withEp.length === majors.length && withEp.every(e => Number.isFinite(e.rs)), `改題した問題 ${majors.length}問に、索引の版 ep と時刻 rs がある`);
}

console.log(`問題の内容の版と学習記録: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exit(fail ? 1 : 0);
