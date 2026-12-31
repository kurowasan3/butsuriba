// 解説の図だけだったモデル（elm.hall・atom.hydrogen・elm.lc・thermo.maxwell・thermo.cycle）を、遊べるシミュレーション（status: ready）にした（v0.7.5）検査
//   ・一覧・プレーヤーで開ける（描画器・グラフ 2 つ以上・再生の速さ）
//   ・解説の図・AI の下書き（content/proposals）が使う params の名前・意味・既定値・範囲は変えていない
//   ・適用範囲の注意：発展の量（advanced）は quantitative が ok でなければグラフ・数値を止める（プレーヤーも解説の図と同じ規則）
//   node tests/sim_s2_ready.test.mjs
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
const IDS = ['elm.hall', 'atom.hydrogen', 'elm.lc', 'thermo.maxwell', 'thermo.cycle'];
// v0.7.4 までの params（名前：[既定値, 最小, 最大, 刻み]）。変えると問題の図・下書きが壊れる
const FROZEN = {"elm.hall": {"s": [-1, -1, 1, 2], "I": [1, -10, 10, 0.1], "B": [0.5, -2, 2, 0.01], "n": [1e+22, 1e+18, 1e+30, 1e+18], "w": [10, 0.1, 100, 0.1], "d": [1, 0.01, 10, 0.01], "mu": [0.1, 0.001, 10, 0.001], "tauH": [100, 1, 1000, 1], "taum": [0.1, 0.001, 100, 0.001], "metal": [0, 0, 1, 1]}, "atom.hydrogen": {"E1": [13.6, 1, 60, 0.01], "ni": [3, 1, 7, 1], "nf": [2, 0, 7, 1], "h": [6.626, 6, 7, 0.001], "c": [2.998, 2.9, 3.1, 0.001], "e": [1.602, 1.5, 1.7, 0.001]}, "elm.lc": {"L": [10, 0.1, 1000, 0.1], "C": [10, 0.1, 1000, 0.1], "V0": [10, -100, 100, 0.1], "I0": [0, -1000, 1000, 0.1], "sw": [0, 0, 1, 1], "k": [1, 0.1, 10, 0.1]}, "thermo.maxwell": {"T": [300, 10, 5000, 1], "M": [28, 1, 300, 0.1], "R": [8.314, 8, 8.6, 0.001], "g": [9.8, 0, 30, 0.1], "a": [6.4, 0, 100, 0.1]}, "thermo.cycle": {"shape": [0, 0, 2, 1], "PA": [1, 0.1, 10, 0.01], "VA": [1, 0.1, 100, 0.01], "n": [0.04, 0.001, 10, 0.001], "R": [8.314, 8, 8.6, 0.001], "cv": [1.5, 1.5, 2.5, 1], "rP": [2, 0.2, 10, 0.01], "rV": [2, 1.01, 10, 0.01], "rT": [0.5, 0.05, 0.99, 0.01], "rc": [8, 1.1, 20, 0.1], "dir": [1, -1, 1, 2]}};
const models = {};
for (const id of IDS) {
  const m = (await import(`../js/sim/models/${sims[id].model}.js`)).default; models[id] = m;
  await registry(id, m, { optional: id === 'elm.lc' ? ['ts', 'Tp', 'Vp'] : [] });   // LC：C₂ をつなぐときだけの測定値
  const got = Object.fromEntries(Object.entries(sims[id].params).map(([k, d]) => [k, [d.default, d.min, d.max, d.step]]));
  ok(JSON.stringify(got) === JSON.stringify(FROZEN[id]), `${id}：params の名前・既定値・範囲・刻みは解説の図のまま`);
  ok(Array.isArray(m.validity(P(id))) && m.validity(P(id)).length >= 1, `${id}：モデルの適用範囲の注意（validity）を出す`);
}
// ホール効果：発展の量のグラフは、近似を使えない条件（金属・τ_m/τ_H > 0.01）で止める
{
  const s = sims['elm.hall'], m = models['elm.hall'], adv = new Set(s.advanced.observables);
  const keysOf = (sp) => (Array.isArray(sp) ? sp : [sp.x, ...(sp.ys || [sp.y])]);
  const shown = (v) => { const q = m.quantitative(P('elm.hall', v)); return s.plots.filter(sp => q.ok || !keysOf(sp).some(k => adv.has(k))).length; };
  ok(shown({}) === s.plots.length, '近似を使える既定の条件では、時間変化のグラフをすべて出す');
  ok(shown({ metal: 1 }) === 0 && shown({ taum: 5 }) === 0, '金属・τ_m/τ_H = 0.05 では、発展の量のグラフをすべて止める');
  ok(m.validity(P('elm.hall', { metal: 1 })).some(x => x.includes('金属')) && m.validity(P('elm.hall', { taum: 5 })).some(x => x.includes('τ_m/τ_H')), '止めた理由をモデルの注意に出す');
  ok(s.plots.every(sp => keysOf(sp).some(k => adv.has(k))), '時間変化のグラフはどれも発展の量（注意つき）');
  // 定常の量（電位の高い面・ホール電圧）は、近似を使えない条件でも出せる
  const st = m.steady(P('elm.hall', { metal: 1 }));
  ok(near(st.VH, m.measures(P('elm.hall')).VH, 1e-15) && st.high === 'w', '定常のホール電圧・電位の高い面は τ_m・τ_H・金属かどうかによらない');
  // プレーヤーが同じ規則を使う（applicable・quantitative・advanced の notice）
  const src = fs.readFileSync(path.join(root, 'js/sim/ui/player.js'), 'utf8');
  ok(src.includes('model.applicable') && src.includes('model.quantitative') && src.includes('advanced.notice'), 'プレーヤーが applicable・quantitative・advanced の notice を扱う');
  const pr = P('elm.hall'); ok(near(m.playRate(pr), pr.tauH * 1e-12, 1e-15), 'プレーヤー：τ_H を 1 秒で見せる');
}
// LC 回路：1 周期を 2 秒で見せる
{ const m = models['elm.lc'], p = P('elm.lc'); ok(near(m.measures(p).T / m.playRate(p), 2, 1e-12), 'LC：1 周期を 2 秒で再生'); }
// 水素原子：2 つめのグラフ（準位 n と、あとの状態の差）
{
  const m = models['atom.hydrogen'];
  for (const v of [{}, { ni: 5, nf: 1 }, { ni: 2, nf: 0 }, { ni: 1, nf: 3 }]) {
    const p = P('atom.hydrogen', v), o = m.profile(p).obs, t = m.transition(p);
    ok(o.n.every((n, i) => near(o.dEn[i], Math.abs(-p.E1 / (n * n) - t.Ef), 1e-12, 1e-15)) && near(o.dEn[o.n.indexOf(t.ni)], t.Eph, 1e-12), `水素原子：|E_n − E_nf| のグラフの、はじめの準位の値が光子のエネルギー ${JSON.stringify(v)}`);
  }
}
// 熱力学サイクル：2 つめのグラフ（経路の各点の温度 T = PV/(nR)）
{
  const m = models['thermo.cycle'];
  for (const shape of [0, 1, 2]) {
    const p = P('thermo.cycle', { shape }), o = m.profile(p).obs, c = m.cycle(p);
    ok(o.T.every((T, i) => near(T, o.P[i] * 1e5 * o.V[i] * 1e-3 / (p.n * p.R), 1e-12)), `サイクル（形 ${shape}）：経路の温度 T = PV/(nR)`);
    ok(c.states.every(st => o.T.some(T => near(T, st.T, 1e-9))), `サイクル（形 ${shape}）：頂点の温度がグラフにある`);
  }
}
// マクスウェル分布：2 つめのグラフ（v 以下の割合）は 0 から 1 へ増える
{
  const o = models['thermo.maxwell'].profile(P('thermo.maxwell')).obs;
  ok(Math.abs(o.P[0]) < 1e-6 && o.P.every((x, i) => i === 0 || x >= o.P[i - 1]) && o.P[o.P.length - 1] > 0.9999, 'v 以下の割合は 0 から 1 へ増える');
}
console.log(`sim_s2_ready.test：${pass} 件 OK、${fail} 件 NG`);
process.exit(fail ? 1 : 0);
