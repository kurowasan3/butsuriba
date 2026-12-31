// 場面（scene）：1つの物理条件。図・グラフ・シミュレーション・数式の値は、すべてここから作る（v0.7.2・Phase 2-2/2-3）
//   scene の指定 = { id: シミュレーションの ID, preset: { パラメータ（画面の単位） }, t: 時刻（任意） }
//   → 登録簿（content/simulations.json）の定義でパラメータを範囲に収め（params.js）、物理モデルで軌跡を作る（trace.js）。
//   図・グラフ・シミュレーションがそれぞれ別の数値を持たないよう、この関数を通さずにモデルを呼ばない。
//   DOM を使わないので、node のテスト・検査（tools/check_scenes.mjs）からも同じものを呼べる。
import { defaults, toModel } from './core/params.js';
import { buildTrace, stateAt } from './core/trace.js';
export const FILE_VERSION = '0.7.2';

const models = new Map();
export async function loadModel(sim) {
  if (!models.has(sim.model)) models.set(sim.model, import(`./models/${sim.model}.js`).then(m => m.default));
  return models.get(sim.model);
}

// 問題の条件の値は、スライダーの刻み（step）に丸めない（例：速さ 0.1π m/s）。範囲（min・max）の外は誤りとして止める。
// 刻みは画面のスライダーの都合で、物理の条件ではないため。シミュレーションのプレーヤーで開くと刻みに丸まるので、
// 刻みに乗らない値の図と、同じシミュレーションへのリンクを並べる問題は tools/check_scenes.mjs が知らせる
export function exactValues(sim, preset) {
  const out = defaults(sim);
  for (const [k, v] of Object.entries(preset)) {
    const d = sim.params[k], x = Number(v);
    if (!Number.isFinite(x)) throw new Error(`${sim.id} のパラメータ ${k} が数ではありません`);
    if ((d.min != null && x < d.min - 1e-12) || (d.max != null && x > d.max + 1e-12)) throw new Error(`${sim.id} のパラメータ ${k} = ${x} が範囲 [${d.min}, ${d.max}] の外です`);
    out[k] = x;
  }
  return out;
}

export function onGrid(sim, values) {
  return Object.entries(values).every(([k, v]) => { const d = sim.params[k]; if (!d || !d.step) return true; const n = (v - (d.min ?? 0)) / d.step; return Math.abs(n - Math.round(n)) < 1e-6; });
}

// sims：{ ID: 登録簿の定義 }
export async function resolveScene(sims, spec) {
  const sim = sims[spec.id];
  if (!sim) throw new Error(`シミュレーション ${spec.id} がありません`);
  for (const k of Object.keys(spec.preset || {})) if (!(k in sim.params)) throw new Error(`${spec.id} にパラメータ ${k} がありません`);
  const model = await loadModel(sim);
  const values = exactValues(sim, spec.preset || {});   // 画面の単位（範囲には収めるが、刻みには丸めない）
  const p = toModel(sim, values);                   // モデルの単位（SI・ラジアン）
  let trace = null;
  const scene = {
    id: spec.id, sim, model, values, p,
    t: spec.t ?? 0,
    get trace() { return trace || (trace = buildTrace(model, p)); },
    state(t = scene.t) { return model.static ? scene.trace.states[0] : (model.at ? model.at(p, t) : stateAt(scene.trace, t)); },
    snapshot(t = scene.t) { return model.snapshot ? model.snapshot(p, t) : null; },
    measures() { return model.measures ? model.measures(p) : {}; },
  };
  return scene;
}

// 同じシミュレーションで条件（パラメータ）か時刻だけを変えた場面（比較グラフ用。例：t = 0 と t = 0.5 s の波形）
export async function variantScene(sims, base, preset = {}, t = null) {
  return resolveScene(sims, { id: base.id, preset: { ...base.values, ...preset }, t: t ?? base.t });
}
