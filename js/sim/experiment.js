// 予測 → 実験：条件を変えてシミュレーションを走らせ、測った量を比べる（画面を使わない。ブラウザでもテストでも同じ計算）
//   vary = { パラメータ: [値1, 値2, …] }（画面の単位。1つのパラメータだけを変える）
//   測る量は、モデルの measures(p)（式から求める量）と measureTrace(trace)（軌跡から測る量）の両方から探す。
//   結果の「増える・減る・変わらない」は相対的なずれで判定する（軌跡から測る量は数値誤差があるので、同じとみなす幅を広くとる）
import { buildTrace } from './core/trace.js';
import { merge, toModel } from './core/params.js';
export const FILE_VERSION = '0.10.1';

const models = new Map();
export function loadModel(sim) {
  if (!models.has(sim.model)) models.set(sim.model, import(`./models/${sim.model}.js`).then(m => m.default));
  return models.get(sim.model);
}

// 実験の条件（画面の値）の並び：基準の値に、変えるパラメータの値を1つずつ入れる
export function conditions(sim, base, vary) {
  const [key, list] = Object.entries(vary || {})[0] || [];
  if (!key || !(key in sim.params) || !Array.isArray(list) || !list.length) throw new Error('実験の条件（vary）が正しくありません');
  return list.map(v => merge(sim, base || {}, { [key]: v }));
}

// 1つの条件で測る。trace は軌跡から測る量が要るときだけ作る（重い計算を避ける）
export function measureOnce(sim, model, values, measure) {
  const p = toModel(sim, values);
  const ms = model.measures ? model.measures(p) : {};
  let v = ms[measure];
  const fromTrace = !(measure in ms) && !!model.measureTrace;
  if (fromTrace) v = model.measureTrace(buildTrace(model, p))[measure];
  const validity = model.validity ? model.validity(p) : [];
  return { values, value: Number.isFinite(v) ? v : null, fromTrace, validity };
}

export async function runExperiment(sim, { base = {}, vary, measure }) {
  const model = await loadModel(sim);
  return runWithModel(sim, model, { base, vary, measure });
}
export function runWithModel(sim, model, { base = {}, vary, measure }) {
  const key = Object.keys(vary || {})[0];
  const runs = conditions(sim, base, vary).map(values => measureOnce(sim, model, values, measure));
  const vals = runs.map(r => r.value);
  const first = vals[0], last = vals[vals.length - 1];
  const tol = runs.some(r => r.fromTrace) ? 1e-4 : 1e-6;   // 軌跡から測る量の誤差は 1e-7 ほど（振れ角 10°→15° の周期の差 0.24% を「同じ」にしない）
  return {
    key, measure, runs,
    relation: relation(first, last, tol),
    ratio: Number.isFinite(first) && Number.isFinite(last) && Math.abs(first) > 1e-300 ? last / first : null,
    validity: [...new Set(runs.flatMap(r => r.validity))],
  };
}

// 2つの値の関係：'up' | 'down' | 'same' | null（測れなかった）
export function relation(a, b, tol = 1e-6) {
  if (!Number.isFinite(a) || !Number.isFinite(b)) return null;
  const scale = Math.max(Math.abs(a), Math.abs(b), 1e-300);
  if (Math.abs(b - a) <= tol * scale) return 'same';
  return b > a ? 'up' : 'down';
}

// 実験として測って比べられるか：変える値が2つ以上、測る量が登録簿の measures にある
//   （そうでないもの＝問題の予測にある「この条件で見てみる」実験は、シミュレーションを開いて見るだけにする）
export function comparable(sim, ex) {
  if (!sim || !ex || !ex.vary) return false;
  const vals = Object.values(ex.vary)[0];
  return Array.isArray(vals) && vals.length >= 2 && !!(sim.measures || {})[ex.measure];
}

// 測れる量の一覧（登録簿の measures にあるもの）
export function measurable(sim) {
  return Object.entries(sim.measures || {}).map(([k, d]) => ({ key: k, label: d.label, unit: d.unit }));
}

// 予想した関係と実験の関係が合っているか（比も予想していれば、その比が 10% 以内か）
export function judge(pred, result) {
  if (!result || result.relation == null) return null;
  if (pred.rel && pred.rel !== result.relation) return false;
  // 比は、どちらの値も正のときだけ比べる（負の量・0 をまたぐ量の「何倍」はあいまいなので向きだけで判定する）
  const vs = (result.runs || []).map(r => r.value);
  const positive = vs.length >= 2 && vs.every(v => Number.isFinite(v) && v > 0);
  if (pred.ratio != null && Number.isFinite(pred.ratio) && result.ratio != null && positive) {
    if (Math.abs(pred.ratio - result.ratio) > 0.1 * Math.abs(result.ratio)) return false;
  }
  return true;
}
