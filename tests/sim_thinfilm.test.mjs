// 薄膜・くさびの干渉 optics.thinfilm：反射での位相のずれ（小 → 大で π）・強め合い／弱め合いの条件・強め合う厚さの間隔 λ/2n・くさびの縞の間隔 λW/2nh・接点は暗線・反射防止膜・登録簿と描画器
//   node tests/sim_thinfilm.test.mjs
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
const { model: m } = await checkRegistry('optics.thinfilm');
const { WEDGE_W, GLASS } = await import('../js/sim/models/optics/thinfilm.js');
// 位相のずれの有無
ok(JSON.stringify(m.shifts({ setup: 0, n: 1.33, ns: 1 })) === '[1,0]', 'シャボン膜（空気 | 1.33 | 空気）：上の面だけ π');
ok(JSON.stringify(m.shifts({ setup: 0, n: 1.38, ns: 1.5 })) === '[1,1]', 'ガラス上の膜（空気 | 1.38 | 1.5）：両方の面で π');
ok(JSON.stringify(m.shifts({ setup: 0, n: 1.8, ns: 1.5 })) === '[1,0]', '膜の方が屈折率が大きい（1.8 | 1.5）：下の面はずれない');
ok(JSON.stringify(m.shifts({ setup: 1, n: 1, h: 10 })) === '[0,1]', 'くさびの空気層（ガラス | 空気 | ガラス）：下の面だけ π');
// 強め合い・弱め合いの条件
for (const [p, one] of [[{ setup: 0, lambda: 550, n: 1.33, ns: 1 }, true], [{ setup: 0, lambda: 500, n: 1.38, ns: 1.5 }, false], [{ setup: 1, lambda: 600, n: 1, h: 10 }, true]]) {
  for (const k of [0, 1, 2, 3]) {
    const Db = (k + (one ? 0.5 : 0)) * p.lambda / (2 * p.n), Dd = (k + (one ? 0 : 0.5)) * p.lambda / (2 * p.n);
    ok(near(m.I(p, Db), 1, 1e-12) && m.I(p, Dd) < 1e-12, `${one ? '位相のずれが片方だけ：2nD = (m+½)λ で強め合い、mλ で弱め合い' : '両方ずれる：2nD = mλ で強め合い、(m+½)λ で弱め合い'}（m = ${k}）`);
  }
  ok(near(m.measures(p).dD, p.lambda / (2 * p.n), 1e-12) && near(m.measures(p).Dbright, one ? p.lambda / (4 * p.n) : p.lambda / (2 * p.n), 1e-12), '強め合う厚さの間隔 λ/2n と、最初に強め合う厚さ');
}
// 極限：厚さ 0 のシャボン膜・くさびの接点は暗い（位相のずれが片方だけ）
ok(m.I({ setup: 0, lambda: 550, n: 1.33, ns: 1 }, 0) < 1e-12 && m.I({ setup: 1, lambda: 550, n: 1, h: 10 }, 0) < 1e-12, '厚さ 0 では暗い（シャボン膜が割れる直前の黒い部分・くさびの接点）');
// 反射防止膜：n = 1.38 の膜、厚さ λ/(4n) で反射が弱め合う
ok(m.I({ setup: 0, lambda: 550, n: 1.38, ns: 1.5 }, 550 / (4 * 1.38)) < 1e-12, '反射防止膜：厚さ λ/4n で反射光が弱め合う');
// くさびの縞の間隔 Δx = λW/(2nh)。分布の暗線の間隔から測っても同じ
{
  const p = { setup: 1, lambda: 550, n: 1, h: 10, d: 300, ns: 1 }, dx = m.measures(p).dx;
  ok(near(dx, 550e-9 * WEDGE_W / (2 * 10e-6), 1e-12) && near(dx, 1.375, 1e-12), `くさびの縞の間隔 λW/(2nh) = ${dx} mm`);
  const sn = m.snapshot(p), mins = [];
  for (let i = 1; i < sn.D.length - 1; i++) if (sn.I[i] <= sn.I[i - 1] && sn.I[i] < sn.I[i + 1]) mins.push(m.xOf(p, sn.D[i]));
  const meas = (mins[mins.length - 1] - mins[0]) / (mins.length - 1);
  ok(near(meas, dx, 2e-3), `分布の暗線の間隔から測った縞の間隔 ${meas.toFixed(4)} mm`);
  ok(near(m.measures({ ...p, n: 1.33 }).dx * 1.33, dx, 1e-12) && near(m.measures({ ...p, h: 20 }).dx * 2, dx, 1e-12), '水を入れる（n 倍）・すき間を2倍にすると、縞の間隔は 1/n・1/2');
  ok(m.measures({ setup: 0, lambda: 550, n: 1.33, d: 300, ns: 1 }).dx === null, '薄膜では縞の間隔を出さない');
}
// スペクトル：注目する厚さで強め合う波長
{
  const p = { setup: 0, lambda: 550, n: 1.33, d: 300, ns: 1 }, sn = m.snapshot(p);
  const best = sn.lam[sn.Is.indexOf(Math.max(...sn.Is))];
  ok(Math.abs(best - 2 * 1.33 * 300 / 1.5) < 1.5, `厚さ 300 nm のシャボン膜は λ = 2nD/(m+½) = ${(2 * 1.33 * 300 / 1.5).toFixed(0)} nm 付近で強め合う（${best} nm）`);
}
ok(m.validity({ setup: 0, lambda: 550, n: 1, d: 100, ns: 1.5, h: 10 }).length === 1, '膜とまわりの屈折率が等しいと注意（反射しない）');
ok(m.validity({ setup: 1, lambda: 550, n: 1, d: 1500, ns: 1, h: 1 }).length === 1, 'くさびより厚い点を指定すると注意');
ok(GLASS === 1.5, 'くさびのガラスの屈折率 1.5');

console.log(`sim_thinfilm.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
