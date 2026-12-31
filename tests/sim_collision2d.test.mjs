// 平面上の2球の衝突 mech.collision2d：運動量（ベクトル）の保存・反発係数・等質量の弾性衝突で直角・正面衝突は1次元の衝突と同じ・登録簿と描画器
//   node tests/sim_collision2d.test.mjs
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
const { sim, model: m } = await checkRegistry('mech.collision2d');
const { R } = await import('../js/sim/models/mechanics/collision2d.js');
const D = 180 / Math.PI;
for (const p of [{ mr: 1, e: 1, b: 0.5, v0: 2 }, { mr: 3, e: 0.4, b: 0.2, v0: 1.3 }, { mr: 0.2, e: 0, b: 0.9, v0: 3.7 }, { mr: 2.5, e: 0.8, b: 0, v0: 0.5 }]) {
  const [u1, u2] = m.after(p), n = m.normal(p), m2 = p.mr;
  ok(near(u1[0] + m2 * u2[0], p.v0, 1e-12) && near(u1[1] + m2 * u2[1], 0, 1e-12), `運動量はベクトルとして保存 ${JSON.stringify(p)}`);
  const rel0 = p.v0 * n[0], rel1 = (u2[0] - u1[0]) * n[0] + (u2[1] - u1[1]) * n[1];
  ok(near(rel1, p.e * rel0, 1e-12), `中心を結ぶ向きの反発係数の式 ${JSON.stringify(p)}`);
  const t0 = [-n[1], n[0]];
  ok(near(u1[0] * t0[0] + u1[1] * t0[1], p.v0 * t0[0], 1e-12) && near(u2[0] * t0[0] + u2[1] * t0[1], 0, 1e-12), 'なめらかな球：接線方向の速度は変わらない');
  const tr = buildTrace(m, p);
  ok(tr.states.every(s => near(s.px, p.v0, 1e-12) && near(s.py, 0, 1e-12)), '軌跡の全時刻で運動量の和が一定');
  ok(tr.states.every(s => Math.hypot(s.x1 - s.x2, s.y1 - s.y2) >= 2 * R - 1e-9), '球どうしがめり込まない');
  const K0 = 0.5 * p.v0 ** 2, K1 = tr.states[tr.states.length - 1].K;
  ok(near(K1 / K0, m.measures(p).Kratio, 1e-12) && K1 <= K0 * (1 + 1e-12), '運動エネルギーは増えない（K\'/K ≦ 1）');
  ok(near(K0 - K1, 0.5 * (1 - p.e ** 2) * (p.mr / (1 + p.mr)) * rel0 ** 2, 1e-9), '失う運動エネルギー = ½(1 − e²)·μ·(近づく速さ)²（μ は換算質量）');
}
// 等質量の弾性衝突（b ≠ 0）：直角に分かれる
for (const b of [0.1, 0.5, 0.8, 0.95]) ok(near(m.measures({ mr: 1, e: 1, b, v0: 2 }).sep, 90, 1e-9), `等質量・e = 1 で直角に分かれる（b = ${b}）`);
ok(m.measures({ mr: 1, e: 0.5, b: 0.5, v0: 2 }).sep < 90, '等質量でも e < 1 なら直角より小さい');
ok(near(m.measures({ mr: 1, e: 1, b: 0.5, v0: 2 }).th1, 60, 1e-9) && near(m.measures({ mr: 1, e: 1, b: 0.5, v0: 2 }).th2, -30, 1e-9), 'b = 0.5：中心を結ぶ線は 30° 下向き → 球2は −30°、球1は 60°');
// 正面衝突（b = 0）は1次元の衝突の式と同じ
{
  const p = { mr: 3, e: 0.6, b: 0, v0: 2 }, [u1, u2] = m.after(p);
  ok(near(u1[0], (1 - 0.6 * 3) * 2 / 4, 1e-12) && near(u2[0], 1.6 * 2 / 4, 1e-12) && u1[1] === 0 && u2[1] === 0, 'b = 0 は1次元の衝突（v₁\' = (m₁ − em₂)v/(m₁ + m₂)）');
  const c1 = (await import('../js/sim/models/mechanics/collision.js')).default.after({ m1: 1, m2: 3, v1: 2, v2: 0, e: 0.6 });
  ok(near(c1[0], u1[0], 1e-12) && near(c1[1], u2[0], 1e-12), 'b = 0 は mech.collision の結果と一致');
}
ok(near(m.collisionTime({ mr: 1, e: 1, b: 0, v0: 2 }), (-2 * R + 1.2) / 2, 1e-12), '衝突の時刻：中心間の距離が 2r になるとき');
ok(m.validity({ mr: 1, e: 0, b: 0.5, v0: 2 }).length === 1 && m.validity({ mr: 1, e: 1, b: 0.5, v0: 2 }).length === 0, 'e = 0 の斜め衝突は「一体にならない」と注意');
ok(sim.plots.some(p => (p.ys || []).includes('px')) && sim.plots.some(p => (Array.isArray(p) ? p[1] : p.y) === 'K'), '運動量とエネルギーのグラフ');

console.log(`sim_collision2d.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
