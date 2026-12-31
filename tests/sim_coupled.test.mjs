// ばねでつないだ2物体の振動 mech.coupled：運動方程式・基準振動（同位相・逆位相）・うなりとエネルギーの移り合い・エネルギー保存・壁なしの重心運動・登録簿と描画器
//   node tests/sim_coupled.test.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace, stateAt } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
import { RENDERERS } from '../js/sim/render/index.js';
import { viewport } from '../js/sim/render/draw.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL', m); } };
const near = (a, b, rel = 1e-9) => Math.abs(a - b) <= rel * Math.max(1, Math.abs(b));
const sims = JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations;
// 登録簿との整合：ready・モデルの id・既定値が範囲内・グラフ2つ以上（データが有限）・measures の名前と単位・描画器が全パラメータの端の値で例外なく描ける
async function checkRegistry(id) {
  const sim = sims.find(s => s.id === id);
  ok(sim && sim.status === 'ready', `${id}：登録簿にあり status = ready`);
  const model = (await import(`../js/sim/models/${sim.model}.js`)).default;
  ok(model.id === id, `${id}：モデルの id が一致`);
  ok(sim.plots.length >= 2, `${id}：グラフが2つ以上`);
  for (const [k, d] of Object.entries(sim.params)) ok(d.label && d.unit != null && d.min <= d.default && d.default <= d.max && d.step > 0, `${id}：パラメータ ${k} にラベル・単位・範囲・刻み・既定値`);
  ok(Object.values(sim.measures || {}).every(m => m.label && m.unit), `${id}：measures にラベルと単位`);
  const pm = toModel(sim, merge(sim)), ms = model.measures(pm);
  ok(Object.keys(sim.measures).every(k => k in ms), `${id}：measures の量をモデルが返す`);
  const R = RENDERERS[id];
  ok(R && typeof R.bounds === 'function' && typeof R.draw === 'function', `${id}：描画器がある`);
  // 偽のキャンバス（呼び出しを受けるだけ）で、既定値と各パラメータの最小・最大で描く
  const calls = { n: 0, bad: 0 };
  const ctx = new Proxy({}, { get(t, k) {
    if (k === 'measureText') return (s) => ({ width: String(s).length * 7 });
    if (k === 'createImageData') return (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) });
    if (k in t) return t[k];
    return (...a) => { calls.n++; if (a.some(x => typeof x === 'number' && !Number.isFinite(x))) calls.bad++; };
  }, set(t, k, v) { t[k] = v; return true; } });
  globalThis.document = { documentElement: {}, createElement: () => ({ getContext: () => ctx }) };
  const C = { ink: '#000', ink2: '#333', ink3: '#666', line: '#ccc', card: '#fff', paper: '#eee', accent: '#00f', force: '#f00', vel: '#00f', comp: '#808', cur: '#a60', good: '#080' };
  const presets = [{}];
  for (const [k, d] of Object.entries(sim.params)) presets.push({ [k]: d.min }, { [k]: d.max });
  let thrown = null;
  for (const pr of presets) {
    const p = toModel(sim, merge(sim, pr));
    if (model.validity) ok(Array.isArray(model.validity(p)), `${id}：validity は配列`);
    let tr; try { tr = buildTrace(model, p); } catch (e) { thrown = `${JSON.stringify(pr)}：軌跡 ${e.message}`; continue; }
    for (const sp of sim.plots) {
      const o = Array.isArray(sp) ? { x: sp[0], ys: [sp[1]] } : { ...sp, ys: sp.ys || [sp.y] };
      for (const tt of [0, tr.tEnd / 2, tr.tEnd]) {
        const src = o.snap ? model.snapshot(p, tt) : tr.obs, xs = o.x === 't' && !o.snap ? tr.t : src[o.x];
        if (!(xs && o.ys.every(y => src[y] && src[y].length === xs.length && src[y].every(Number.isFinite)))) { if (!(id === 'wave.doppler2d' && !model.applicable(p).ok)) thrown = `${JSON.stringify(pr)}：グラフ ${o.ys}-${o.x} のデータ`; }
        if (!o.snap) break;
      }
    }
    try {
      const b = R.bounds(p, tr);
      ok([b.xmin, b.xmax, b.ymin, b.ymax].every(Number.isFinite) && b.xmax > b.xmin && b.ymax > b.ymin, `${id}：表示範囲が有限 ${JSON.stringify(pr)}`);
      for (const [W, H] of [[358, 280], [700, 360]]) { const V = { ...viewport(W, H, b), b, W, H }; for (const tt of [0, tr.tEnd * 0.37, tr.tEnd]) R.draw(ctx, V, stateAt(tr, tt), p, tr, C, model, tt); }
    } catch (e) { thrown = `${JSON.stringify(pr)}：描画 ${e.stack}`; }
  }
  ok(!thrown, `${id}：パラメータの端の値でも軌跡・グラフ・描画ができる ${thrown || ''}`);
  ok(calls.n > 50 && calls.bad === 0, `${id}：描画で NaN・無限大の座標を使わない（${calls.bad}/${calls.n}）`);
  return { sim, model };
}
const { model: m } = await checkRegistry('mech.coupled');
const base = { walls: 1, mode: 0, A: 0.1, m: 1, k: 10, kc: 1, u: 0 };
// 運動方程式を数値微分で確かめる：m x1'' = −k x1 − kc (x1 − x2)
for (const p of [base, { ...base, mode: 2, kc: 5, u: 0.3 }, { ...base, walls: 0, kc: 2, u: 0.4 }]) {
  const h = 1e-4, kw = p.walls ? p.k : 0;
  let worst = 0;
  for (const t of [0.3, 1.7, 5.2]) {
    const a1 = (m.at(p, t + h).x1 - 2 * m.at(p, t).x1 + m.at(p, t - h).x1) / (h * h), a2 = (m.at(p, t + h).x2 - 2 * m.at(p, t).x2 + m.at(p, t - h).x2) / (h * h), s = m.at(p, t);
    worst = Math.max(worst, Math.abs(p.m * a1 - (-kw * s.x1 - p.kc * (s.x1 - s.x2))), Math.abs(p.m * a2 - (-kw * s.x2 - p.kc * (s.x2 - s.x1))));
  }
  ok(worst < 1e-4, `運動方程式 m x'' = −kx − k'(x₁ − x₂) を満たす（ずれ ${worst.toExponential(1)}）${JSON.stringify(p)}`);
  const s0 = m.at(p, 0), i = m.init(p);
  ok(near(s0.x1, i.x1, 1e-12) && near(s0.x2, i.x2, 1e-12) && near(s0.v1, p.u, 1e-12) && near(s0.v2, 0, 1e-12), 'はじめの条件');
  const tr = buildTrace(m, p), E0 = m.measures(p).E;
  ok(tr.states.every(s => near(s.E, E0, 1e-9) && near(s.E1 + s.E2, s.E, 1e-12)), '力学的エネルギーの和が一定');
}
// 基準振動：同位相は ω₁ = √(k/m)、逆位相は ω₂ = √((k+2k')/m) の単振動（もう一方の座標は 0 のまま）
{
  const same = { ...base, mode: 1 }, opp = { ...base, mode: 2 }, [w1, w2] = m.omegas(base);
  ok(near(w1, Math.sqrt(10), 1e-12) && near(w2, Math.sqrt(12), 1e-12), '固有角振動数 √(k/m)・√((k+2k\')/m)');
  ok([0.4, 2.2, 7].every(t => near(m.at(same, t).x1, 0.1 * Math.cos(w1 * t), 1e-12) && near(m.at(same, t).x1, m.at(same, t).x2, 1e-12)), '同位相：2物体は同じ動き、角振動数 ω₁');
  ok([0.4, 2.2, 7].every(t => near(m.at(opp, t).x1, 0.1 * Math.cos(w2 * t), 1e-12) && near(m.at(opp, t).xc, 0, 1e-12)), '逆位相：重心は動かず、角振動数 ω₂');
  // 片方だけ：重ね合わせ → うなり。T_b/2 でエネルギーがほぼすべて物体2へ
  const Tb = m.beatPeriod(base);
  ok(near(Tb, 2 * Math.PI / (w2 - w1), 1e-12), 'エネルギーが行き来する周期 2π/(ω₂ − ω₁)');
  const E = m.measures(base).E;
  ok(m.at(base, 0).E1 / E > 0.95 && m.at(base, Tb / 2).E2 / E > 0.95 && m.at(base, Tb).E1 / E > 0.95, `片方だけずらすと、T_b/2 でエネルギーが物体2に移り、T_b で戻る（${(m.at(base, Tb / 2).E2 / E).toFixed(3)}）`);
  const tr = buildTrace(m, base);
  ok(tr.tEnd >= Tb, 'うなりの1周期以上を再生する');
  ok(tr.states.every(s => near(s.xc, (s.x1 + s.x2) / 2, 1e-12) && near(s.xr, s.x1 - s.x2, 1e-12)), '重心・相対変位の定義');
}
// 壁なし：重心は等速度運動（はじめの運動量 m·u → 重心の速度 u/2）、相対運動は ω = √(2k'/m)
{
  const p = { ...base, walls: 0, mode: 0, u: 0.4, kc: 2 };
  ok(m.omegas(p)[0] === 0 && near(m.omegas(p)[1], 2, 1e-12), '壁なし：同位相の振動は無く、相対運動は √(2k\'/m)');
  ok([0.5, 3, 9].every(t => near(m.at(p, t).xc, 0.05 + 0.2 * t, 1e-12)), '壁なし：重心は速さ u/2 の等速度運動（外力なし）');
  ok(m.measures(p).Tb === null, '壁なしではうなりの周期を出さない');
  ok(m.validity({ ...p, mode: 1, u: 0 }).length === 2, '壁なし・同位相・初速なしは「動かない」と注意');
}
// 極限：k' → 0 ではうなりの周期が長くなる、k' が大きいと速くやりとり
ok(m.beatPeriod({ ...base, kc: 0.1 }) > m.beatPeriod({ ...base, kc: 1 }) && m.beatPeriod({ ...base, kc: 1 }) > m.beatPeriod({ ...base, kc: 5 }), '中央のばねが弱いほど、エネルギーはゆっくり移る');

console.log(`sim_coupled.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
