// 気体分子の速さの分布（マクスウェル＝ボルツマン分布）（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-6）
//   扱うのは「速さ（速度の大きさ）v の分布」。速度ベクトル（各成分 v_x などの分布。平均 0 のガウス分布）とは別の量で、このモデルは扱わない。
//   理想気体・熱平衡（温度 T で、分子どうしの衝突で分布が保たれている状態）の分布。
//   確率密度 f(v) = 4π (M/2πRT)^{3/2} v² exp(−Mv²/2RT)  [s/m]（1 m/s あたりの割合）
//     f(v) の高さは確率ではない。速さが v₁〜v₂ の分子の割合は面積 ∫ f dv = F(v₂) − F(v₁)
//     累積 F(v) = erf(x) − (2x/√π) e^{−x²}、x = v/v_p。v より速い割合 1 − F = erfc(x) + (2x/√π) e^{−x²}
//   代表的な速さ（分布の同じ式から）：最も多い速さ v_p = √(2RT/M) < 平均の速さ v̄ = √(8RT/πM) < 二乗平均の平方根 v_rms = √(3RT/M)
//   脱出速度 v_e = √(2ga)（天体の g・a。分布と比べるための線）
//   p = { T [K], M [g/mol], R [J/(mol·K)]（定数）, g [m/s²], a [×10⁶ m] }
export const FILE_VERSION = '0.7.3';
const SQPI = Math.sqrt(Math.PI);
const N = 600;

// 相補誤差関数 erfc（Numerical Recipes の erfcc。どこでも相対誤差 1.2×10⁻⁷ 以下。分布の裾の小さい割合も相対精度で出せる）
export function erfc(x) {
  const z = Math.abs(x), t = 1 / (1 + 0.5 * z);
  const r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
  return x >= 0 ? r : 2 - r;
}
// erfc(x)·e^{x²}（x ≥ 0。上の式の e^{−z²} を掛けない形。x が大きくても桁があふれない）
export function erfcx(x) {
  const z = Math.abs(x), t = 1 / (1 + 0.5 * z);
  const r = t * Math.exp(-1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
  if (x < 0) throw new Error('erfcx は x ≥ 0 だけ');
  return r;
}
export const speeds = (p) => { const k = p.R * p.T / (p.M * 1e-3); return { vp: Math.sqrt(2 * k), vmean: Math.sqrt(8 * k / Math.PI), vrms: Math.sqrt(3 * k) }; };
export function density(p, v) { const vp = speeds(p).vp, x = v / vp; return v < 0 ? 0 : 4 / SQPI * x * x * Math.exp(-x * x) / vp; }   // = 4π(M/2πRT)^{3/2} v² e^{−Mv²/2RT}
export function above(p, v) { const x = v / speeds(p).vp; return erfc(x) + 2 * x / SQPI * Math.exp(-x * x); }   // v より速い割合（1 − F を引き算で作らない：極めて小さい割合の桁落ちを避ける）
// v より速い割合の自然対数：ln[(erfc(x)e^{x²} + 2x/√π)] − x²。割合が 10⁻³⁰⁸ より小さく、above() が 0 にアンダーフローする場合も有限
export function logAbove(p, v) { const x = v / speeds(p).vp; if (x < 1) return Math.log(above(p, v)); return Math.log(erfcx(x) + 2 * x / SQPI) - x * x; }
export function cumulative(p, v) { return 1 - above(p, v); }
export const escape = (p) => Math.sqrt(2 * p.g * p.a * 1e6);

// 分布のデータ（図・グラフ・代表値はここから）
export function distribution(p) {
  const S = speeds(p), ve = escape(p);
  const vmax = Math.max(4.2 * S.vp, ve > 0 && ve < 8 * S.vp ? 1.1 * ve : 0);
  const v = [], f = [], P = [];
  for (let k = 0; k <= N; k++) { const x = vmax * k / N; v.push(x); f.push(density(p, x)); P.push(cumulative(p, x)); }
  return { v, f, P, vmax, ...S, ve, frac: ve > 0 ? above(p, ve) : null };
}

// 分布のデータの整合（CI・テスト用）。data = { v, f, P, vp, vmean, vrms }
//   f ≥ 0、∫f dv（格子の外の裾は解析式で足す）= 1、数値の平均・二乗平均・最大の位置が代表値と一致、v_p < v̄ < v_rms、
//   P が f の積分と一致、代表値が式（R・T・M から）と一致
export function consistency(data, p) {
  const errs = [], { v, f, P } = data, n = v.length;
  if (f.some(x => !(x >= 0))) errs.push('確率密度に負の値（または数でない値）があります');
  let I0 = 0, I1 = 0, I2 = 0, worstP = 0, cum = 0;
  for (let k = 1; k < n; k++) {
    const h = v[k] - v[k - 1];
    I0 += h * (f[k] + f[k - 1]) / 2; I1 += h * (v[k] * f[k] + v[k - 1] * f[k - 1]) / 2; I2 += h * (v[k] ** 2 * f[k] + v[k - 1] ** 2 * f[k - 1]) / 2;
    cum += h * (f[k] + f[k - 1]) / 2; worstP = Math.max(worstP, Math.abs(cum - (P[k] - P[0])));
  }
  const tail = above(p, v[n - 1]);
  if (Math.abs(I0 + tail - 1) > 2e-4) errs.push(`確率密度の全体の面積が 1 ではありません（${(I0 + tail).toFixed(5)}）`);
  if (worstP > 2e-4) errs.push('累積の割合 P が確率密度の面積と合いません');
  const S = speeds(p);
  for (const [k, ref] of [['vp', S.vp], ['vmean', S.vmean], ['vrms', S.vrms]]) if (Math.abs(data[k] - ref) > 1e-9 * ref) errs.push(`代表的な速さ ${k} = ${data[k]} が式の値 ${ref} と違います`);
  if (Math.abs(I1 - data.vmean) > 2e-3 * data.vmean) errs.push(`平均の速さ ${data.vmean} が分布の平均 ${I1.toFixed(2)} と違います`);
  if (Math.abs(Math.sqrt(I2) - data.vrms) > 2e-3 * data.vrms) errs.push(`二乗平均の平方根 ${data.vrms} が分布からの値 ${Math.sqrt(I2).toFixed(2)} と違います`);
  const km = f.indexOf(Math.max(...f)), h = v[1] - v[0];
  if (Math.abs(v[km] - data.vp) > 1.01 * h) errs.push(`最も多い速さ ${data.vp} が分布の最大の位置 ${v[km]} と違います`);
  if (!(data.vp < data.vmean && data.vmean < data.vrms)) errs.push('代表的な速さの大小（v_p < v̄ < v_rms）が成り立っていません');
  return errs;
}

export default {
  id: 'thermo.maxwell',
  static: true,
  speeds, density, above, logAbove, cumulative, distribution, escape, erfc,
  profile(p) {
    const d = distribution(p);
    return { state: { vp: d.vp, vmean: d.vmean, vrms: d.vrms, ve: d.ve, frac: d.frac }, obs: { v: d.v, f: d.f, P: d.P } };
  },
  consistency(states, { trace, p } = {}) {
    if (!trace || !p) return [];
    return consistency({ v: trace.obs.v, f: trace.obs.f, P: trace.obs.P, ...trace.states[0] }, p);
  },
  measures(p) { const S = speeds(p), ve = escape(p); return { vp: S.vp, vmean: S.vmean, vrms: S.vrms, ve, frac: ve > 0 ? above(p, ve) : 0, log10frac: ve > 0 ? logAbove(p, ve) / Math.LN10 : 0, ratio: ve > 0 ? S.vrms / ve : 0 }; },
  validity() { return ['気体分子の速さ（速度の大きさ）の分布です。速度の各成分の分布とは別の量です。理想気体・熱平衡の分布で、縦軸は確率密度（高さそのものは確率ではなく、面積が割合）です。']; },
};
