// 回折格子と単スリット optics.grating：主極大 d sinθ = mλ・主極大の幅 λ/(Nd)・暗線・単スリットの包絡線と欠ける次数・N = 1・N = 2（ヤング）との一致・登録簿と描画器
//   node tests/sim_grating.test.mjs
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
const { model: m } = await checkRegistry('optics.grating');
const { arrayFactor } = await import('../js/sim/models/optics/grating.js');
const D = Math.PI / 180;
const p = { N: 5, d: 2, a: 0.5, lambda: 550 }, l = 0.55;
// 主極大：d sinθ = mλ で（包絡線をのぞいて）明るさ 1
for (const mm of [0, 1, 2, 3]) { const th = Math.asin(mm * l / p.d); ok(near(m.intensity(p, th), m.envelope(p, th), 1e-9), `主極大 d sinθ = ${mm}λ`); }
ok(near(m.measures(p).th1, Math.asin(l / 2) / D, 1e-12), '1次の回折角 sinθ = λ/d');
// 主極大のとなりの暗線：sinθ = λ/(Nd)。幅は N に反比例（N が大きいほど鋭い）
for (const N of [2, 5, 13, 20]) {
  const q = { ...p, N }, s0 = l / (N * p.d);
  ok(m.intensity(q, Math.asin(s0)) < 1e-12, `N = ${N}：sinθ = λ/(Nd) で暗線`);
  // 主極大の間の副極大は N − 2 個（暗線は N − 1 本）
  const n = 20000, af = (i) => arrayFactor(N, Math.PI * i / n), zeros = [];   // sinθ = (λ/d)·i/n
  for (let i = 1; i < n; i++) if (af(i) <= af(i - 1) && af(i) < af(i + 1) && af(i) < 1e-3) zeros.push(i);
  ok(zeros.length === N - 1, `N = ${N}：となりの主極大の間に暗線 ${zeros.length} 本（N − 1）`);
}
ok(near(m.measures({ ...p, N: 10 }).width * 2, m.measures({ ...p, N: 5 }).width, 1e-3), 'N を2倍にすると中央の明線の幅は約半分');
// 単スリット：N = 1 では包絡線そのもの。a sinθ = λ で暗線
{
  const q = { ...p, N: 1 }, sn = m.snapshot(q);
  ok(sn.I.every((v, i) => near(v, sn.env[i], 1e-12)), 'N = 1 は単スリットの回折（包絡線と同じ）');
  const w = { ...q, a: 1.5 };
  ok(m.envelope(w, Math.asin(l / w.a)) < 1e-12 && near(m.measures(w).thEnv, Math.asin(l / 1.5) / D, 1e-12), '単スリットの暗線 a sinθ = λ');
  ok(near(m.envelope(w, Math.asin(1.4303 * l / w.a)), 0.04719, 1e-3), '単スリットの最初の副極大は中央の約 4.7%');
  ok(m.measures(p).thEnv === null, 'a < λ では単スリットの暗線は無い（中央の山がすべての向きに広がる）');
}
// 欠ける次数：d = 4a なら 4次の主極大が消える
{
  const q = { N: 6, d: 2, a: 0.5, lambda: 450 }, o = m.orders(q);
  ok(o.find(x => x.m === 4)?.missing === true && o.find(x => x.m === 3)?.missing === false, 'd/a = 4：4次の主極大は包絡線の暗線と重なって消える');
}
// N = 2 の曲線は、ヤングの実験の cos² に包絡線をかけたもの
{
  const sn = m.snapshot(p);
  ok(sn.th.every((th, i) => near(sn.I2[i], sn.env[i] * Math.cos(Math.PI * p.d * Math.sin(th * D) / l) ** 2, 1e-9)), 'N = 2 の明るさ = 包絡線 × cos²(πd sinθ/λ)');
  ok(sn.I.every((v, i) => v <= sn.env[i] + 1e-12), '明るさは包絡線を超えない');
  const peaks = sn.I.filter((v, i) => i > 0 && i < sn.I.length - 1 && v > sn.I[i - 1] && v >= sn.I[i + 1] && v > 0.2).length;
  ok(peaks === m.orders(p).filter(o => Math.abs(o.th) <= m.thMax(p) && o.env > 0.2).length, `グラフの主極大の数がモデルの主極大と一致（${peaks}）`);
}
ok(m.validity({ ...p, a: 3 }).length === 1 && m.validity({ ...p, d: 0.5 }).length === 1 && m.validity(p).length === 0, 'a > d・d < λ では注意');

console.log(`sim_grating.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
