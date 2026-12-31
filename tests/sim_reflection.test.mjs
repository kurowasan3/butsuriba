// 固定端・自由端での反射 wave.reflection：端の条件（固定端は変位 0・自由端は傾き 0）・反射波の位相・定常波の節と腹・重ね合わせ・パルスの反転・登録簿と描画器
//   node tests/sim_reflection.test.mjs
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
const { model: m } = await checkRegistry('wave.reflection');
const { LEN, V } = await import('../js/sim/models/waves/reflection.js');
for (const lambda of [0.4, 1, 1.7]) for (const pulse of [0, 1]) {
  const fix = { end: 0, pulse, lambda, A: 0.2 }, free = { ...fix, end: 1 }, ts = [3.1, 4.4, 5.9, 7.3, 8.6];
  ok(ts.every(t => Math.abs(m.y(fix, LEN, t)) < 1e-12), `固定端：端の変位はいつも 0（λ = ${lambda}、${pulse ? 'パルス' : '連続波'}）`);
  const h = 1e-6;
  ok(ts.every(t => Math.abs((m.y(free, LEN, t) - m.y(free, LEN - h, t)) / h) < 1e-3 * 2 * Math.PI * 0.2 / lambda), '自由端：端での傾き（∂y/∂x）が 0（入射波だけの最大の傾き 2πA/λ に比べて）');
  ok(ts.every(t => [0.3, 2.1, 3.7].every(x => near(m.y(fix, x, t), m.yi(fix, x, t) + m.yr(fix, x, t), 1e-12))), '合成波 = 入射波 + 反射波');
  ok([0.5, 2, 3.9].every(x => m.yr(fix, x, LEN / V - 0.01) === 0), '端に届く前は反射波がない');
}
// パルス：固定端では山が谷になって返り、自由端では山のまま返る
{
  const p = { end: 0, pulse: 1, lambda: 1, A: 0.2 }, t = (2 * LEN - 2) / V + 0.25;   // 反射したパルスの中心が x = 2 付近
  const snap = (q) => m.snapshot(q, t), mn = (a) => Math.min(...a), mx = (a) => Math.max(...a);
  ok(near(mn(snap(p).y), -0.2, 1e-3) && mx(snap(p).y) < 1e-9, '固定端：反射したパルスは逆向き（山 → 谷）');
  ok(near(mx(snap({ ...p, end: 1 }).y), 0.2, 1e-3) && mn(snap({ ...p, end: 1 }).y) > -1e-9, '自由端：反射したパルスは同じ向き（山 → 山）');
  ok(m.measures(p).phase === Math.PI && m.measures({ ...p, end: 1 }).phase === 0, '反射での位相のずれ：固定端 π・自由端 0');
}
// 連続波：反射波が届いた範囲は定常波。節は動かず、腹は振幅 2A
for (const end of [0, 1]) {
  const p = { end, pulse: 0, lambda: 0.8, A: 0.1 }, tFull = 2 * LEN / V + 0.5;
  const nodes = m.nodes(p).filter(x => x > 0.05);
  ok(nodes.every(x => Array.from({ length: 40 }, (_, i) => tFull + i * 0.037).every(t => Math.abs(m.y(p, x, t)) < 1e-9)), `${end ? '自由端' : '固定端'}：節はどの時刻でも変位 0`);
  ok(near(nodes[0], end ? LEN - 0.2 : LEN, 1e-12) && near(nodes[0] - nodes[1], 0.4, 1e-12), `${end ? '自由端：端から λ/4 が最初の節' : '固定端：端が節'}、節の間隔 λ/2`);
  const anti = end ? LEN : LEN - 0.2, amp = Math.max(...Array.from({ length: 400 }, (_, i) => Math.abs(m.y(p, anti, tFull + i * 0.8 / 400))));
  ok(near(amp, 0.2, 1e-3), `${end ? '自由端：端' : '固定端：端から λ/4'} は腹（振幅 2A）`);
  const tr = buildTrace(m, p), late = tr.states.filter(s => s.t > LEN / V + 0.8);
  ok(end ? Math.max(...late.map(s => Math.abs(s.yEnd))) > 0.19 && Math.max(...late.map(s => Math.abs(s.yQ))) < 1e-9 : Math.max(...tr.obs.yEnd.map(Math.abs)) < 1e-12 && Math.max(...late.map(s => Math.abs(s.yQ))) > 0.19, '軌跡：端と端から λ/4 の点の振幅（固定端 0 と 2A、自由端 2A と 0）');
  ok(tr.tEnd >= 2 * LEN / V, '反射波が左端まで戻るまで再生する（全体が定常波になる）');
}

console.log(`sim_reflection.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
