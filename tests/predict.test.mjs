// 予測 → 実験 → 誤概念の記録の規則（js/predict.js）と、その記録の合わせ方・点検（js/store.js）のテスト
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const P = await import('../js/predict.js');
const ST = await import('../js/store.js');
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const clone = (x) => JSON.parse(JSON.stringify(x));
const DAY = 86400000, T0 = Date.UTC(2026, 11, 1);

// ---- 予測の記録
{
  const s = ST.freshState();
  const r = P.recordPrediction(s, { p: 'EXP-SHM-001', k: 'exp', c: 'a', r: '  往復が長いから  ' }, T0);
  ok(s.predictions.length === 1 && r.ok === null && r.r === '往復が長いから' && r.u === T0 && r.t === T0, '予測の確定：結果は null、理由は前後の空白を落とす');
  const r2 = P.recordPrediction(s, { p: 'EXP-SHM-001', k: 'exp', c: 'c', t: T0 }, T0);
  ok(r2.t === T0 + 1 && s.predictions.length === 2, '同じ対象・同じ時刻の予測は1ms ずらして別の記録にする');
  ok(!('r' in r2), '理由が空なら項目を作らない');
  const long = P.recordPrediction(s, { p: 'x', k: 'exp', r: 'あ'.repeat(500) }, T0 + 5);
  ok(long.r.length === P.REASON_MAX, '理由は200字まで');
  P.updatePrediction(s, r, { ok: false, ran: 1, mc: 'MC-SHM-PERIOD-AMPLITUDE' }, T0 + 10);
  ok(r.ok === false && r.ran === 1 && r.u === T0 + 10, '結果を書き足す');
  ok(P.updatePrediction(s, { p: 'none', t: 1 }, { ok: true }) === null, '無い予測には書き足さない');
  let threw = false; try { P.recordPrediction(s, { k: 'exp' }); } catch { threw = true; }
  ok(threw, '対象の無い予測は確定できない');
}
// ---- 選択式の答え合わせ
{
  const item = { answer: 'c', choices: [{ id: 'a', misconception: 'MC-A' }, { id: 'b' }, { id: 'c' }] };
  ok(JSON.stringify(P.gradeChoice(item, 'a')) === JSON.stringify({ ok: false, mc: 'MC-A' }), '誤概念の選択肢');
  ok(JSON.stringify(P.gradeChoice(item, 'b')) === JSON.stringify({ ok: false, mc: null }), '誤概念の無い外れ');
  ok(JSON.stringify(P.gradeChoice(item, 'c')) === JSON.stringify({ ok: true, mc: null }), '正解');
  ok(P.gradeChoice(item, 'z').ok === null, '無い選択肢');
}
// ---- 誤概念の検出と確かめ直し
{
  const s = ST.freshState();
  const src = { p: 'EXP-SHM-001', t: T0 };
  const m1 = P.detectMisconception(s, 'MC-A', src, T0);
  ok(m1.n === 1 && m1.last === T0 && m1.s === 'open' && m1.due === T0 + DAY && m1.src.length === 1, '検出：n=1・翌日に確かめ直す');
  ok(P.dueMisconceptions(s, T0 + DAY - 1).length === 0 && P.dueMisconceptions(s, T0 + DAY).length === 1, '確かめ直す時期');
  ok(!P.needsBasics(s.misc['MC-A']), '1回なら前提の確認はまだ');
  P.recheckMisconception(s, 'MC-A', true, { p: 'MEC-SHM-001', t: T0 + DAY }, T0 + DAY);
  ok(s.misc['MC-A'].s === 'checking' && s.misc['MC-A'].due === T0 + 4 * DAY && s.misc['MC-A'].n === 1, '1回確かめられた → 3日後にもう一度（n は変えない）');
  P.recheckMisconception(s, 'MC-A', true, { p: 'EXP-SHM-001', t: T0 + 4 * DAY }, T0 + 4 * DAY);
  ok(s.misc['MC-A'].s === 'cleared' && s.misc['MC-A'].due === T0 + 34 * DAY, '続けて2回 → 確かめられた（30日後に軽く確認）');
  P.recheckMisconception(s, 'MC-A', false, { p: 'x', t: T0 + 40 * DAY }, T0 + 40 * DAY);
  ok(s.misc['MC-A'].n === 2 && s.misc['MC-A'].s === 'open' && s.misc['MC-A'].last === T0 + 40 * DAY, '同じ誤概念でまた外れた → 検出として数え直す');
  ok(P.needsBasics(s.misc['MC-A']), '2回外れたら前提から確かめる');
  ok(s.misc['MC-A'].chk.length === 3, '確かめ直しの履歴が残る');
  P.recheckMisconception(s, 'MC-A', false, { p: 'y', t: T0 + 41 * DAY }, T0 + 41 * DAY, { same: false });
  ok(s.misc['MC-A'].n === 2 && s.misc['MC-A'].s === 'open' && s.misc['MC-A'].chk.length === 4, '別の理由で外れた → この誤概念の回数は増やさない');
  for (let i = 0; i < 12; i++) P.recheckMisconception(s, 'MC-A', false, { p: 'z' + i, t: T0 }, T0 + (50 + i) * DAY, { same: false });
  ok(s.misc['MC-A'].chk.length === 10, '確かめ直しの履歴は新しい10件');
  ok(P.recheckMisconception(s, 'MC-NONE', true, src, T0) === null, '記録の無い誤概念は確かめ直さない');
  // 外れたら数え直し：外れる前の成功は、解消の数に入れない
  const s2 = ST.freshState();
  P.detectMisconception(s2, 'M', { p: 'a', t: T0 }, T0);
  P.recheckMisconception(s2, 'M', true, { p: 'b', t: T0 + DAY }, T0 + DAY);                 // checking
  P.detectMisconception(s2, 'M', { p: 'c', t: T0 + 2 * DAY }, T0 + 2 * DAY);                 // また外れた
  P.recheckMisconception(s2, 'M', true, { p: 'b', t: T0 + 3 * DAY }, T0 + 3 * DAY);
  ok(s2.misc.M.s === 'checking', '外れたあとの1回の成功では解消しない（外れる前の成功は数えない）');
  P.recheckMisconception(s2, 'M', true, { p: 'b', t: T0 + 6 * DAY }, T0 + 6 * DAY);
  ok(s2.misc.M.s === 'cleared' && s2.misc.M.due === T0 + 36 * DAY, '外れたあと続けて2回で解消');
  ok(P.dueMisconceptions(s2, T0 + 36 * DAY).length === 1, '解消済みも30日後に確かめ直しの時期になる');
  P.recheckMisconception(s2, 'M', true, { p: 'b', t: T0 + 36 * DAY }, T0 + 36 * DAY);
  ok(s2.misc.M.s === 'cleared' && s2.misc.M.due === T0 + 126 * DAY, '解消済みを確かめ直せた → 90日後');
  ok(!P.canRecheck(s2, 'M', T0 + 40 * DAY) && P.canRecheck(s2, 'M', T0 + 126 * DAY) && !P.canRecheck(s2, 'NONE', T0), '確かめ直してよいのは時期が来てから');
  const audit = ST.audit(s, { now: T0 + 100 * DAY });
  ok(!audit.errors.length, '誤概念の記録の形が点検を通る ' + JSON.stringify(audit.errors));
}
// ---- 前提・確かめ直しの問い・まとめ
{
  const K = { concept: { a: { id: 'a', requires: ['b'] }, b: { id: 'b', requires: ['c'] }, c: { id: 'c', requires: [] } } };
  ok(P.prerequisites(K, ['a']).map(x => x.id).join() === 'b,c', '前提を近い順にたどる');
  ok(P.prerequisites(K, ['a'], 1).map(x => x.id).join() === 'b', 'たどる深さ');
  const items = [{ p: 'E1', choices: [{ misconception: 'M' }] }, { p: 'E2', choices: [{ misconception: 'M' }] }, { p: 'E3', choices: [{}] }];
  ok(P.recheckItems(items, 'M', ['E1']).map(x => x.p).join() === 'E2', '直前に外れた問いは避ける');
  ok(P.recheckItems(items, 'M', ['E1', 'E2']).length === 2, 'ほかに無ければ同じ問いでも良い');
  const s = ST.freshState();
  s.predictions = [{ p: 'a', t: 1, ok: true, ran: 1 }, { p: 'b', t: 2, ok: false }, { p: 'c', t: 3, ok: null }];
  s.misc = { M: { n: 1, last: 1, s: 'cleared' }, N: { n: 2, last: 2, s: 'open' } };
  const S = P.predictionStats(s);
  ok(S.n === 3 && S.ran === 1 && S.hit === 1 && S.miss === 1 && S.found === 2 && S.cleared === 1, '予測と実験のまとめ');
  ok(P.lastPrediction(s, 'b').t === 2 && P.lastPrediction(s, 'zz') === null, '最後の予測');
  ok(P.openMisconceptions(s).map(m => m.id).join() === 'N', 'まだ解消していない誤概念');
}
// ---- 端末どうしで合わせる（js/store.js mergeState）
{
  const base = ST.freshState();
  base.predictions = [{ p: 'EXP-SHM-001', t: T0, k: 'exp', c: 'a', ok: null, u: T0 }];
  const A = clone(base), B = clone(base);
  Object.assign(B.predictions[0], { ok: false, ran: 1, res: { rel: 'same' }, u: T0 + 50 });   // 別の端末で実験した
  A.predictions[0].r = '理由';                                                          // 古い u のまま理由だけ（ありえないが混ざっても落とさない）
  const m = ST.mergeState(clone(A), clone(B));
  ok(m.predictions.length === 1 && m.predictions[0].ran === 1 && m.predictions[0].ok === false && m.predictions[0].r === '理由', '予測：新しい u の結果を採り、足りない項目を補う');
  const m2 = ST.mergeState(clone(B), clone(A));
  ok(m2.predictions[0].ran === 1 && m2.predictions[0].ok === false, '合わせる向きによらない');
  const x = ST.freshState(), y = ST.freshState();
  x.misc = { M: { n: 1, last: T0, u: T0 + 10, s: 'checking', due: T0 + 4 * DAY, chk: [{ t: T0 + 10, ok: true, p: 'E2' }], src: [{ p: 'E1', t: T0 }] } };
  y.misc = { M: { n: 1, last: T0, u: T0, s: 'open', due: T0 + DAY, chk: [], src: [{ p: 'E1', t: T0 }] } };
  const mm = ST.mergeState(clone(y), clone(x)).misc.M;
  ok(mm.s === 'checking' && mm.chk.length === 1 && mm.src.length === 1 && mm.n === 1, '誤概念：確かめ直した端末の状態を採り、履歴を足す');
  const y2 = clone(y); y2.misc.M = { ...y2.misc.M, n: 2, last: T0 + 20, u: T0 + 20, s: 'open', src: [{ p: 'E1', t: T0 }, { p: 'E3', t: T0 + 20 }] };
  const m3 = ST.mergeState(clone(x), clone(y2)).misc.M;
  ok(m3.n === 2 && m3.s === 'open' && m3.chk.length === 1 && m3.src.length === 2, '誤概念：新しい検出があればそちらの状態、確かめ直しの履歴は残す');
  // 予測の対象が問題IDでなくても、点検で「無い問題」と言わない
  const s = ST.freshState();
  s.predictions = [{ p: 'EXP-SHM-001', t: 1 }, { p: 'free:mech.spring', t: 2 }, { p: 'NOPE-XXX-001', t: 3 }];
  const a = ST.audit(s, { problemIds: new Set(['MEC-SHM-001']) });
  const w = a.warnings.find(x => x.code === 'prediction_unknown_problem');
  ok(w && w.ids.length === 1 && w.ids[0] === 'NOPE-XXX-001', '実験・自由実験の予測は問題IDとして扱わない');
}
// ---- サーバーの書き込み制限（guard.sql）が v0.7 の記録の書き足しを断らない
{
  const require = createRequire(path.join(root, 'package.json'));
  let PGlite = null;
  try { ({ PGlite } = require('@electric-sql/pglite')); } catch { console.log('（PGlite が無いので、サーバー側の確認は飛ばします）'); }
  if (PGlite) {
    const db = new PGlite();
    // tests/server_guard.test.mjs と同じ準備（schema.sql の auth.users 参照と RLS は PGlite に無いので、表だけ作る）
    await db.exec(`create table public.celestia_state (user_id uuid primary key, state jsonb not null, rev integer not null default 1,
      updated_at timestamptz not null default now(), constraint state_size check (pg_column_size(state) < 5000000));`);
    await db.exec(`create role anon nologin; create role authenticated nologin; create role service_role nologin;
      grant usage on schema public to anon, authenticated, service_role;
      grant select, insert, update, delete on public.celestia_state to authenticated, service_role;`);
    await db.exec(fs.readFileSync(path.join(root, 'supabase/guard.sql'), 'utf8'));
    const U = '00000000-0000-0000-0000-0000000000a1';
    const now = Date.now();
    const s0 = ST.freshState(); s0.schema = ST.SCHEMA;
    await db.query('insert into public.celestia_state (user_id, state, rev) values ($1, $2::jsonb, 1)', [U, JSON.stringify(s0)]);
    const code = async (st, rev) => { try { await db.query('update public.celestia_state set state = $1::jsonb, rev = $2 where user_id = $3', [JSON.stringify(st), rev, U]); return null; } catch (e) { return e.code || e.message; } };
    // 1) 予測を確定 → 2) 結果と誤概念を書き足す → 3) 確かめ直し → 4) 消そうとすると断る
    const s1 = clone(s0); const r = P.recordPrediction(s1, { p: 'EXP-ADI-001', k: 'exp', c: 'a' }, now);
    ok(await code(s1, 2) === null, 'サーバー：予測の確定を通す');
    const s2 = clone(s1); P.updatePrediction(s2, r, { ok: false, ran: 1, mc: 'MC-ADIABATIC-TEMP', res: { rel: 'down', ratio: 0.63, v: [300, 189] } }, now + 1);
    P.detectMisconception(s2, 'MC-ADIABATIC-TEMP', r, now + 1);
    ok(await code(s2, 3) === null, 'サーバー：結果と誤概念の書き足しを通す');
    const s3 = clone(s2); P.recheckMisconception(s3, 'MC-ADIABATIC-TEMP', true, { p: 'THM-FST-101', t: now + 2 }, now + 2);
    ok(await code(s3, 4) === null, 'サーバー：確かめ直し（状態の更新）を通す');
    const s4 = clone(s3); s4.predictions = [];
    ok(await code(s4, 5) === 'CE010', 'サーバー：予測の記録を消す書き込みは断る（CE010）');
    const s5 = clone(s3); s5.misc['MC-ADIABATIC-TEMP'].n = 0;
    ok(await code(s5, 5) === 'CE007', 'サーバー：誤概念の回数を減らす書き込みは断る（CE007）');
  }
}
console.log(`predict.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
