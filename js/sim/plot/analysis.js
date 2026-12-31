// グラフの数値の読み取り（v0.7.2・Phase 2-2）：傾き・面積・特徴点と、その物理的な意味
//   数値はすべて場面（scene.js）の軌跡から計算する。問題データに数値を書かない（図・グラフ・シミュレーションが食い違わないように）。
//   意味は登録簿の calculus（例 { x: 't', y: 'v', slope: 'a', area: 'x' }：v-t の傾き＝加速度 a、面積＝変位 Δx）から付ける。
//   DOM を使わない（node のテストからも呼ぶ）。
import { parse, compile, freeVars } from '../../parser.js';
export const FILE_VERSION = '0.7.2';

// 単位の表示（登録簿の書き方 m/s^2 → m/s²）
export const unitText = (u) => (!u || u === '1') ? '' : u === 'deg' ? '°' : String(u).replace('^2', '²').replace('^3', '³').replace('*', '·');

// 軸の量：登録簿の観測量（observables）にある量だけ。単位は必須（無次元は '1' と明示する）
export function axisOf(sim, key) {
  if (key === 't') return { key, label: '時刻 t', unit: 's' };
  const unit = (sim.observables || {})[key];
  if (unit == null) throw new Error(`${sim.id} に量 ${key} がありません（軸には単位つきの観測量だけを使う）`);
  return { key, label: (sim.labels || {})[key] || key, unit };
}

// (xs, ys) の折れ線の、x での値（1次補間。x は単調でなくてよい：最初に見つかった区間）
export function valueAt(xs, ys, x) {
  for (let i = 1; i < xs.length; i++) {
    const a = xs[i - 1], b = xs[i];
    if ((x - a) * (x - b) <= 0 && a !== b) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - a) / (b - a);
  }
  return null;
}

// 傾き dy/dx（x の前後 h の中心差分。h は既定で x の幅の 1/400）
export function slopeAt(xs, ys, x, h = null) {
  const span = Math.max(...xs) - Math.min(...xs);
  const d = h ?? span / 400;
  const y1 = valueAt(xs, ys, x - d), y2 = valueAt(xs, ys, x + d);
  if (y1 != null && y2 != null) return (y2 - y1) / (2 * d);
  const y0 = valueAt(xs, ys, x), yb = valueAt(xs, ys, x - d), ya = valueAt(xs, ys, x + d);   // 端は片側の差分
  if (y0 != null && ya != null) return (ya - y0) / d;
  if (y0 != null && yb != null) return (y0 - yb) / d;
  return null;
}

// 面積 ∫ y dx。range = [a, b]（x が単調なとき）。range を省くと、曲線に沿った線積分（P-V 図の閉じた経路も扱える。符号つき）
export function areaUnder(xs, ys, range = null) {
  let s = 0;
  if (!range) { for (let i = 1; i < xs.length; i++) s += 0.5 * (ys[i] + ys[i - 1]) * (xs[i] - xs[i - 1]); return s; }
  const [a, b] = range, lo = Math.min(a, b), hi = Math.max(a, b);
  for (let i = 1; i < xs.length; i++) {
    let x0 = xs[i - 1], x1 = xs[i];
    const l = Math.max(lo, Math.min(x0, x1)), r = Math.min(hi, Math.max(x0, x1));
    if (r <= l) continue;
    const ya = valueAt([x0, x1], [ys[i - 1], ys[i]], l), yb = valueAt([x0, x1], [ys[i - 1], ys[i]], r);
    s += 0.5 * (ya + yb) * (r - l) * Math.sign(x1 - x0);
  }
  return b >= a ? s : -s;
}

// 特徴点：最大・最小・0 を横切る点
export function features(xs, ys) {
  let iMax = 0, iMin = 0;
  ys.forEach((y, i) => { if (y > ys[iMax]) iMax = i; if (y < ys[iMin]) iMin = i; });
  const zeros = [];
  for (let i = 1; i < ys.length; i++) if (ys[i - 1] === 0 || ys[i - 1] * ys[i] < 0) zeros.push(ys[i - 1] === 0 ? xs[i - 1] : xs[i - 1] + (xs[i] - xs[i - 1]) * (-ys[i - 1]) / (ys[i] - ys[i - 1]));
  return { max: { x: xs[iMax], y: ys[iMax] }, min: { x: xs[iMin], y: ys[iMin] }, zeros };
}

// 登録簿の calculus から、(x, y) のグラフの傾き・面積の意味
export function relationOf(sim, x, y) {
  return (sim.calculus || []).find(r => r.x === x && r.y === y) || null;
}

// 注記 1つの値と意味を計算する。data = { xs, ys }、ann = { kind, at?, label? }
//   kind: slope（at = [x]）・area（at = [a, b] か省略で全体）・point（at = [x] か、max・min・zero を which で）・asymptote（at = [値]、y がそこへ近づく）・
//         mark（measure：場面の測定値の位置の縦線。plotData が値を入れる）
export function annotate(sim, xKey, yKey, data, ann) {
  const xa = axisOf(sim, xKey), ya = axisOf(sim, yKey), rel = relationOf(sim, xKey, yKey);
  const { xs, ys } = data;
  const out = { kind: ann.kind, at: ann.at || null, x: xa, y: ya };
  if (ann.kind === 'slope') {
    const x = ann.at[0], v = slopeAt(xs, ys, x);
    out.point = { x, y: valueAt(xs, ys, x) };
    out.value = v; out.unit = `${ya.unit}/${xa.unit}`;
    if (rel && rel.slope) { const q = axisOf(sim, rel.slope); out.meaning = { key: rel.slope, label: q.label, unit: q.unit, value: v * (rel.slopeFactor ?? 1) }; }
  } else if (ann.kind === 'area') {
    const v = areaUnder(xs, ys, ann.at && ann.at.length === 2 ? ann.at : null);
    out.value = v; out.unit = `${ya.unit}·${xa.unit}`;
    if (rel && rel.area) { const q = axisOf(sim, rel.area); out.meaning = { key: rel.area, label: q.label, unit: q.unit, value: v * (rel.areaFactor ?? 1), delta: rel.areaDelta !== false }; }
  } else if (ann.kind === 'point') {
    const f = features(xs, ys);
    if (ann.which === 'max') out.point = f.max;
    else if (ann.which === 'min') out.point = f.min;
    else if (ann.which === 'zero') out.point = f.zeros.length ? { x: f.zeros[0], y: 0 } : null;
    else out.point = { x: ann.at[0], y: valueAt(xs, ys, ann.at[0]) };
    out.value = out.point ? out.point.y : null;
  } else if (ann.kind === 'asymptote') {
    out.value = ann.at[0]; out.approach = Math.abs(ys[ys.length - 1] - ann.at[0]);
  } else if (ann.kind === 'mark') {
    out.value = ann.at[0]; out.axis = ann.axis === 'y' ? 'y' : 'x'; out.measure = { key: ann.measure, label: ann.measureLabel, unit: ann.measureUnit };
    const y = valueAt(xs, ys, ann.at[0]);
    out.point = null; out.markY = y;
  } else throw new Error(`知らない注記 ${ann.kind}`);
  return out;
}

// 注記の文（画面・代替テキスト用）。数値は計算した値
export function annotationText(a, fmt = (v) => (Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-2 && v !== 0)) ? v.toExponential(2) : (+v.toPrecision(3)).toString()) {
  const u = (s) => unitText(s) ? ` ${unitText(s)}` : '';
  // 意味（登録簿の calculus）があれば、その量の単位で表す（m/s/s → m/s²、m/s·s → m）
  if (a.kind === 'slope') return a.meaning ? `傾き ＝ ${a.meaning.label}：${fmt(a.meaning.value)}${u(a.meaning.unit)}` : `傾き ${fmt(a.value)}${u(a.unit)}`;
  if (a.kind === 'area') return a.meaning ? `面積 ＝ ${a.meaning.label}${a.meaning.delta ? ' の変化' : ''}：${fmt(a.meaning.value)}${u(a.meaning.unit)}` : `面積 ${fmt(a.value)}${u(a.unit)}`;
  if (a.kind === 'point') return a.point ? `(${fmt(a.point.x)}${u(a.x.unit)}, ${fmt(a.point.y)}${u(a.y.unit)})` : '';
  if (a.kind === 'asymptote') return `${a.y.label} → ${fmt(a.value)}${u(a.y.unit)}`;
  if (a.kind === 'mark') return `${a.measure.label}：${fmt(a.value)}${u(a.measure.unit)}`;
  return '';
}

// ---------- 解析式のグラフ（fn-plot）
// 式の中の文字は、場面のパラメータ（モデルの単位）と defs（パラメータから作る量）と横軸の文字だけ。数値を別に持たない。
// パラメータ名 → 式の文字：lambda → λ、xP → x_P のように読み替える（parser.js は1文字の変数と添字を読む）
const GREEK = { alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', theta: 'θ', lambda: 'λ', mu: 'μ', nu: 'ν', rho: 'ρ', sigma: 'σ', tau: 'τ', phi: 'φ', omega: 'ω' };
export function symbolOf(key) {
  if (GREEK[key]) return GREEK[key];
  if (key.length === 1) return key;
  const g = Object.keys(GREEK).find(n => key.startsWith(n) && key.length > n.length);
  if (g) return `${GREEK[g]}_${key.slice(g.length)}`;
  return `${key[0]}_${key.slice(1)}`;
}

export function compileFn(fn, p) {
  const scope = {};
  for (const [k, v] of Object.entries(p)) scope[symbolOf(k)] = v;
  for (const [name, src] of Object.entries(fn.defs || {})) {
    const ast = parse(src);
    const free = [...freeVars(ast)].filter(v => !(v in scope));
    if (free.length) throw new Error(`defs の ${name} に知らない文字 ${free.join('・')} があります`);
    scope[name] = compile(ast)(scope);
  }
  const ast = parse(fn.expr);
  const xs = fn.x.symbol || symbolOf(fn.x.key);
  const free = [...freeVars(ast)].filter(v => v !== xs && !(v in scope));
  if (free.length) throw new Error(`式 ${fn.expr} に知らない文字 ${free.join('・')} があります（場面のパラメータと defs だけを使う）`);
  const f = compile(ast);
  return (x) => f({ ...scope, [xs]: x });
}

// 解析式から点列を作る。range は表示範囲ではなく計算範囲（表示範囲は view で別に指定する）
export function sampleFn(fn, p, n = 400) {
  const f = compileFn(fn, p);
  const [a, b] = fn.x.range;
  const xs = [], ys = [];
  for (let i = 0; i <= n; i++) { const x = a + (b - a) * i / n; xs.push(x); ys.push(f(x)); }
  return { xs, ys };
}
