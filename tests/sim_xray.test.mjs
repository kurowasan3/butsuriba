// X線管の連続X線と特性X線（atom.xray）の検査：最短波長 hc/(eV)・クラマースの式の形・モーズリーの法則・出る条件
//   node tests/sim_xray.test.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildTrace } from '../js/sim/core/trace.js';
import { merge, toModel } from '../js/sim/core/params.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('✗', m); } };
const near = (a, b, rel = 1e-9, abs = 0) => Math.abs(a - b) <= rel * Math.max(Math.abs(a), Math.abs(b)) + abs;
// 登録簿との整合（status・params・observables・labels・measures・plots・描画器）
async function registry(id, model, { minPlots = 2, optional = [] } = {}) {
  const s = sims[id];
  ok(!!s && s.status === 'ready', `${id}：登録簿にあり status: ready`);
  if (!s) return null;
  ok(model.id === id, `${id}：モデルの id が登録簿と一致`);
  for (const [k, d] of Object.entries(s.params)) {
    ok(d.label && d.unit != null && d.min <= d.default && d.default <= d.max && d.step > 0, `${id}：パラメータ ${k} にラベル・単位・範囲・刻み・既定値`);
    const n = (d.default - d.min) / d.step; ok(Math.abs(n - Math.round(n)) < 1e-6, `${id}：${k} の既定値が刻みに乗る`);
  }
  ok(s.plots.length >= minPlots, `${id}：グラフが ${minPlots} 個以上`);
  for (const k of Object.keys(s.observables)) ok(!!(s.labels || {})[k], `${id}：observables の ${k} にラベル`);
  const p = toModel(s, merge(s)), tr = buildTrace(model, p);
  for (const sp of s.plots) {
    const o = Array.isArray(sp) ? { x: sp[0], ys: [sp[1]] } : { ...sp, ys: sp.ys || [sp.y] };
    for (const k of [o.x, ...o.ys]) ok(k === 't' || k in s.observables, `${id}：グラフの量 ${k} が observables にある`);
    if (o.mark) ok(Number.isFinite(tr.states[0][o.mark]), `${id}：グラフの目印 ${o.mark} が状態にある`);
  }
  const ms = model.measures(p);
  for (const [k, d] of Object.entries(s.measures || {})) ok((k in ms || optional.includes(k)) && d.label && d.unit != null, `${id}：測定値 ${k} をモデルが出し、ラベルと単位がある`);
  const file = { elm: 'electromagnetism', thermo: 'thermo', atom: 'atomic' }[id.split('.')[0]];
  const mod = await import(`../js/sim/render/${file}.js`), R = Object.values(mod).find(v => v && typeof v === 'object' && v[id])?.[id];
  ok(!!R && typeof R.bounds === 'function' && typeof R.draw === 'function', `${id}：描画器がある`);
  if (!tr.static) { const secs = tr.tEnd / (model.playRate ? model.playRate(p) : 1); ok(secs >= 2 && secs <= 20, `${id}：既定の条件で、1倍の再生が ${secs.toFixed(1)} 秒（2〜20 秒）`); }
  return { s, p, tr };
}
const P = (id, v = {}) => toModel(sims[id], merge(sims[id], v));
import model, { lamMin, lines, continuum, spectrum, HC, RY } from '../js/sim/models/atomic/xray.js';
import { PHYS } from '../js/sim/core/constants.js';
const ID = 'atom.xray';
const reg = await registry(ID, model);
ok(near(HC, 1239.84198, 1e-8), `hc = ${HC.toFixed(4)} eV·nm（定数の表から）`);
// 最短波長 λ_min = hc/(eV)：35 kV で 0.03542 nm。電圧に反比例し、陽極の物質によらない
{
  ok(near(lamMin(35), PHYS.h * PHYS.c / (PHYS.e * 35e3) * 1e9, 1e-12) && near(lamMin(35), 0.035424, 1e-4), `35 kV の最短波長 ${lamMin(35).toPrecision(5)} nm`);
  ok([5, 20, 47.5, 60].every(V => near(lamMin(V) * V, lamMin(35) * 35, 1e-12)), 'λ_min × V が一定（電圧に反比例）');
  const a = model.measures(P(ID, { Z: 20 })), b = model.measures(P(ID, { Z: 50 }));
  ok(near(a.lmin, b.lmin, 1e-15), '最短波長は陽極の物質（原子番号）によらない');
  const { tr } = reg;
  ok(tr.obs.lam.every((x, i) => x > tr.states[0].lmin || tr.obs.I[i] === 0) && tr.obs.I.every(y => y >= 0 && Number.isFinite(y)), 'λ_min より短い波長の X線は出ない（強さ 0）');
}
// 連続X線の形（クラマースの式）：λ_min で 0、山は 1.5 λ_min、陽極の原子番号に比例
{
  const p = P(ID), lm = lamMin(p.V);
  let best = 0, at = 0; for (let k = 1; k < 4000; k++) { const x = lm * (1 + 3 * k / 4000), y = continuum(p, x); if (y > best) { best = y; at = x; } }
  ok(near(at / lm, 1.5, 1e-3) && continuum(p, lm) === 0, `連続X線の山は λ = 1.5 λ_min（${(at / lm).toFixed(4)}）`);
  ok(near(continuum({ ...p, Z: 21 }, 1.7 * lm) / continuum(p, 1.7 * lm), 21 / 42, 1e-12), '連続X線の強さは陽極の原子番号に比例');
  // エネルギーあたりの強さ I(E) ∝ Z(eV − E) と同じ：I(λ) λ² ∝ (1/λ_min − 1/λ)
  const r = [1.2, 2, 3].map(u => continuum(p, u * lm) * (u * lm) ** 2 / (1 / lm - 1 / (u * lm)));
  ok(near(r[0], r[1], 1e-12) && near(r[1], r[2], 1e-12), 'I(λ)λ² ∝ (1/λ_min − 1/λ)（エネルギーあたり Z(eV − E) を波長あたりに直した形）');
}
// 特性X線：位置は陽極で決まり（電圧によらない）、モーズリーの法則 √(1/λ) ∝ (Z − 1)
{
  const a = lines(42), b = lines(29);
  ok(near(a.lKa, 0.0711, 0.03) && near(b.lKa, 0.1542, 0.03), `モデルの Kα：Mo ${a.lKa.toFixed(4)} nm（実測 0.0711）・Cu ${b.lKa.toFixed(4)} nm（実測 0.1542）で 3% 以内`);
  const k = [20, 30, 42, 50].map(Z => Math.sqrt(1 / lines(Z).lKa) / (Z - 1));
  ok(k.every(x => near(x, k[0], 1e-12)), 'モーズリーの法則：√(1/λ_Kα) は (Z − 1) に比例');
  ok(near(lines(42).EKa, RY * 41 * 41 * 0.75, 1e-12) && lines(42).lKb < lines(42).lKa, 'Kα = (3/4)·13.6 (Z−1)² eV、Kβ は Kα より短い波長');
  const s1 = model.profile(P(ID, { V: 40 })).state, s2 = model.profile(P(ID, { V: 60 })).state;
  ok(s1.lKa === s2.lKa && s1.on && s2.on, '特性X線の波長は加速電圧を変えても変わらない');
  // 出る条件：eV > E_K
  const VK = lines(42).EK / 1e3, lo = P(ID, { V: Math.floor(VK * 2 - 1) / 2 }), hi = P(ID, { V: Math.ceil(VK * 2 + 1) / 2 });
  const peak = (p) => { const sp = spectrum(p), L = lines(p.Z); let m = 0; sp.lam.forEach((x, i) => { if (Math.abs(x - L.lKa) < 0.0005) m = Math.max(m, sp.I[i] - continuum(p, x)); }); return m; };
  ok(model.profile(lo).state.on === 0 && peak(lo) === 0 && model.validity(lo).length === 2, `${lo.V} kV（< ${VK.toFixed(2)} kV）では特性X線が出ず、注意を出す`);
  ok(model.profile(hi).state.on === 1 && peak(hi) > 0 && model.validity(hi).length === 1, `${hi.V} kV では特性X線が出る`);
  ok(model.validity(P(ID)).some(x => x.includes('モデルの値')), '特性X線の位置はモデルの値（近似）であることを注意に書く');
}
// 2つめのグラフ：λ_min と V（反比例）
{
  const o = reg.tr.obs;
  ok(o.Vs.length === o.lmV.length && o.Vs.every((V, i) => near(o.lmV[i], HC / (V * 1e3), 1e-12)), 'λ_min–V のグラフは hc/(eV)');
}
console.log(`sim_xray.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);
