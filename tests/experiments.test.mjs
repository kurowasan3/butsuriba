// 予測 → 実験の検証：登録した実験（content/experiments.json）と問題の予測（predict.experiment.expect）を、
// 実際の物理モデルで走らせ、期待した結果（増える・減る・変わらない、比）と一致するかを確かめる。
// 予測の正解（answer）が、モデルの計算結果と食い違っていたら失敗にする（説明と実験が矛盾しないように）
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { runExperiment, relation, judge } = await import('../js/sim/experiment.js');
const read = (p) => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const sims = Object.fromEntries(read('content/simulations.json').simulations.map(s => [s.id, s]));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };

const items = read('content/experiments.json').experiments.map(x => ({ where: x.id, sim: x.sim, base: x.base, vary: x.vary, measure: x.measure, expect: x.expect }));
const dirs = fs.readdirSync(path.join(root, 'content/problems'));
for (const d of dirs) for (const id of fs.readdirSync(path.join(root, 'content/problems', d))) {
  const f = path.join(root, 'content/problems', d, id, 'problem.json');
  if (!fs.existsSync(f)) continue;
  const p = JSON.parse(fs.readFileSync(f, 'utf8'));
  const ex = p.predict && p.predict.experiment;
  if (ex && ex.expect) items.push({ where: p.id, sim: ex.sim, base: {}, vary: ex.vary, measure: ex.measure, expect: ex.expect });
}
ok(items.length >= 19, `検証する実験が少なすぎます（${items.length}件）`);
for (const it of items) {
  const r = await runExperiment(sims[it.sim], it);
  ok(r.runs.every(x => Number.isFinite(x.value)), `${it.where}：測った値が数ではありません ${JSON.stringify(r.runs.map(x => x.value))}`);
  ok(r.relation === it.expect.rel, `${it.where}：モデルの結果は ${r.relation}、期待は ${it.expect.rel}`);
  if (it.expect.ratio != null) {
    const tol = it.expect.tol ?? 0.01;
    ok(r.ratio != null && Math.abs(r.ratio - it.expect.ratio) <= tol * Math.abs(it.expect.ratio), `${it.where}：比 ${r.ratio} が期待 ${it.expect.ratio}（±${tol * 100}%）と違います`);
  }
  // 条件は範囲の内側にある（丸められて別の条件にならない）
  const [k, vals] = Object.entries(it.vary)[0];
  ok(r.runs.every((x, i) => Math.abs(x.values[k] - vals[i]) < 1e-9), `${it.where}：${k} の値が範囲・刻みで丸められています`);
}
// 判定の境界
ok(relation(1, 1 + 1e-9) === 'same' && relation(1, 1.01) === 'up' && relation(1, 0.99) === 'down' && relation(NaN, 1) === null, 'relation の境界');
ok(relation(0, -0.75) === 'down', 'relation：0 からの変化');
const R2 = (a, b) => ({ relation: relation(a, b), ratio: b / a, runs: [{ value: a }, { value: b }] });
ok(judge({ rel: 'up' }, R2(1, 2)) === true && judge({ rel: 'up', ratio: 3 }, R2(1, 2)) === false && judge({ rel: 'same' }, R2(1, 2)) === false, 'judge：向きと比');
ok(judge({ rel: 'up', ratio: 2.1 }, R2(1, 2)) === true, 'judge：比は 10% 以内なら合っている');
ok(judge({ rel: 'up', ratio: 0.85 }, R2(-1.69, -1.44)) === true && judge({ rel: 'up', ratio: 5 }, R2(-1.69, -1.44)) === true, 'judge：負の量は比を比べず、向きだけで判定する');
ok(relation(1.4219, 1.4219 * 1.0024, 1e-4) === 'up', 'relation：軌跡から測る量でも 0.24% の差は「増えた」');
// RC 回路：放電なら十分に時間がたったあとの電気量は 0
{
  const { runWithModel, loadModel } = await import('../js/sim/experiment.js');
  const rc = sims['elm.rc'], m = await loadModel(rc);
  const r = runWithModel(rc, m, { base: { E: 6, C: 100 }, vary: { mode: [1, 0] }, measure: 'Q' });
  ok(r.runs[0].value === 600 && r.runs[1].value === 0, `RC 回路：充電 600 μC・放電 0（${r.runs.map(x => x.value)}）`);
}
console.log(`experiments.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
