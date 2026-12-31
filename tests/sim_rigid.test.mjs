// 棒のつり合い mech.rigid：力のつり合い・モーメントのつり合い・すべり出す条件（はしご）・倒れる条件（板）・臨界の位置で軌跡が止まる・登録簿と描画器
//   node tests/sim_rigid.test.mjs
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
const { model: m } = await checkRegistry('mech.rigid');
const { L, M, G } = await import('../js/sim/models/mechanics/rigid.js');
const DEG = Math.PI / 180;
// はしご：力のつり合い（水平・鉛直）と、任意の点のまわりのモーメントのつり合い
for (const p of [{ setup: 0, theta: 60 * DEG, mu: 0.4, mr: 1, s: 1, d: 0.7 }, { setup: 0, theta: 35 * DEG, mu: 0.9, mr: 2.5, s: 0.3, d: 0.7 }, { setup: 0, theta: 80 * DEG, mu: 0.1, mr: 0, s: 0.5, d: 0.7 }]) {
  const mm = p.mr * M;
  for (const s of [0, 0.4, 1]) {
    const f = m.forces(p, s), B = [L * Math.cos(p.theta), 0], T = [0, L * Math.sin(p.theta)], Gc = [B[0] / 2, T[1] / 2], P = [B[0] * (1 - s), T[1] * s];
    ok(near(f.N1, (M + mm) * G, 1e-12) && near(f.f, f.N2, 1e-12), 'はしご：鉛直 N₁ = (M+m)g、水平 f = N₂');
    // 原点（壁と床の交点）のまわりのモーメント（反時計回り正）：N₁·B_x − N₂·T_y − Mg·G_x − mg·P_x = 0
    ok(Math.abs(f.N1 * B[0] - f.N2 * T[1] - M * G * Gc[0] - mm * G * P[0]) < 1e-9, `はしご：壁と床の交点のまわりのモーメントもつり合う（s = ${s}）`);
    ok(f.ok === (f.f <= f.fmax * (1 + 1e-12) ? 1 : 0) && f.ok === (f.tauTip <= f.tauHold * (1 + 1e-12) ? 1 : 0), 'はしご：「f ≦ μN₁」と「倒そうとするモーメント ≦ 支えの限界」は同じ条件');
  }
  // すべらない最小の角度：tanθ = (M/2 + m s)/(μ(M+m))。その角度でちょうど f = μN₁
  const th = m.minAngle(p) * DEG, f = m.forces({ ...p, theta: th }, p.s);
  ok(near(f.f, f.fmax, 1e-9), `はしご：すべらない最小の角度 ${m.minAngle(p).toFixed(2)}° で f = μN₁`);
}
{
  const p = { setup: 0, theta: 60 * DEG, mu: 0.4, mr: 1, s: 1, d: 0.7 }, sc = m.critical(p);
  ok(near(sc, (0.4 * 10 * Math.tan(60 * DEG) - 2.5) / 5, 1e-12), `はしご：すべり出すおもりの位置 s* = (μ(M+m)tanθ − M/2)/m = ${sc.toFixed(4)}`);
  ok(m.forces(p, sc - 1e-6).ok === 1 && m.forces(p, sc + 1e-6).ok === 0, 'はしご：s* より下ではつり合い、上ではすべる');
  const tr = buildTrace(m, p);
  ok(tr.events.length === 1 && near(tr.states[tr.states.length - 1].xw, sc * L, 1e-9), '軌跡は、すべり出す位置で止まる（イベント）');
  ok(m.measures(p).xCrit != null && near(m.measures(p).xCrit, sc * L, 1e-12), 'measures：つり合えなくなる位置');
  ok(m.critical({ ...p, mu: 0.9 }) === null && buildTrace(m, { ...p, mu: 0.9 }).events.length === 0, '摩擦が十分なら、てっぺんまでのぼってもすべらない');
  ok(m.forces({ ...p, mu: 0 }, 0).ok === 0 && m.validity({ ...p, mu: 0 }).length >= 1, 'μ = 0 ではどんな角度でも立てかけられない（注意を出す）');
  ok(m.forces({ ...p, theta: 89.9 * DEG }, 1).f < 1, '極限：ほぼ鉛直なら、必要な摩擦力はほぼ 0');
}
// 板（2つの支え）：鉛直のつり合い・B のまわりのモーメント・倒れる条件 N₁ < 0
for (const p of [{ setup: 1, theta: 1, mu: 0.4, mr: 1, s: 1, d: 0.7 }, { setup: 1, theta: 1, mu: 0.4, mr: 0.3, s: 1, d: 0.9 }, { setup: 1, theta: 1, mu: 0.4, mr: 3, s: 1, d: 0.6 }]) {
  const mm = p.mr * M;
  for (const s of [0, 0.5, 0.8, 1]) {
    const f = m.forces(p, s);
    ok(near(f.N1 + f.N2, (M + mm) * G, 1e-12), '板：N₁ + N₂ = (M+m)g');
    ok(Math.abs(f.N2 * p.d * L - M * G * L / 2 - mm * G * s * L) < 1e-9, `板：A のまわりのモーメントもつり合う（s = ${s}）`);
    ok(f.f === 0 && f.ok === (f.N1 >= -1e-9 ? 1 : 0) && f.ok === (f.tauTip <= f.tauHold + 1e-9 ? 1 : 0), '板：摩擦力 0、「N₁ ≧ 0」と「モーメントの比べ合い」は同じ条件');
  }
  const sc = p.d + M * (p.d - 0.5) / mm;
  ok(sc > 1 ? m.critical(p) === null : near(m.critical(p), sc, 1e-12), `板：倒れるおもりの位置 s* = d + M(d − 1/2)/m（${sc.toFixed(3)}）`);
  ok(sc > 1 || (m.forces(p, sc - 1e-6).ok === 1 && m.forces(p, sc + 1e-6).ok === 0), '板：s* を越えると倒れる');
  ok(m.validity(p).length === 1, '板では角度・摩擦係数を使わないことを示す');
}
ok(m.forces({ setup: 1, mr: 0, d: 0.5 }, 0.3).N1 === 0, '極限：おもりなし・支えが中央なら N₁ = 0（ちょうど倒れかけ）');

console.log(`sim_rigid.test: ${pass} 件 OK${fail ? `、${fail} 件失敗` : ''}`);
process.exitCode = fail ? 1 : 0;
