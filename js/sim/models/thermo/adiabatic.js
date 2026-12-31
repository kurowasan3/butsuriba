// 断熱変化と等温変化の比較（理想気体・準静的）（v0.7.5）
//   同じはじめの状態（n・T₀・V₀、P₀ = nRT₀/V₀）から、体積を V₀ → rV₀ までゆっくり変える。
//   断熱変化：Q = 0。PV^γ = 一定、TV^{γ−1} = 一定（γ = C_P/C_V = 1 + 1/c_v、c_v = C_V/R）
//     気体がした仕事 W = (P₀V₀ − PV)/(γ − 1) = n c_v R (T₀ − T)、ΔU = −W
//   等温変化：T = T₀。PV = 一定、ΔU = 0、W = nRT₀ ln(V/V₀) = Q（吸収した熱）
//   W は気体が外部にした仕事（膨張で正）。ΔU = Q − W
//   時刻 0〜6 秒で体積を一定の割合で変える（ピストンをゆっくり動かす）
// p = { n [mol], T0 [K], V0 [×10⁻³ m³], r（V/V₀ の最後の値）, cv（C_V/R）, R（気体定数） }
export const FILE_VERSION = '0.7.5';
export const DUR = 6;
const NREF = [1.5, 2.5, 3];   // 比べる c_v（単原子・2原子・多原子）

export const gamma = (cv) => 1 + 1 / cv;

export function state(p, s) {
  const nR = p.n * p.R, V0 = p.V0 * 1e-3, P0 = nR * p.T0 / V0, g = gamma(p.cv);
  const V = V0 * (1 + (p.r - 1) * s);
  const Pa = P0 * (V0 / V) ** g, Ta = p.T0 * (V0 / V) ** (g - 1), Pi = nR * p.T0 / V;
  const Wa = p.n * p.cv * p.R * (p.T0 - Ta), Wi = nR * p.T0 * Math.log(V / V0);
  return { s, V: V * 1e3, Pa: Pa / 1e5, Pi: Pi / 1e5, Ta, Ti: p.T0, Wa, Wi, dUa: -Wa, dUi: 0, Qa: 0, Qi: Wi };
}

// 比べるための断熱線（いろいろな c_v）。体積 [×10⁻³ m³] → 圧力 [×10⁵ Pa]
export function adiabat(p, cv, Vl) { const V0 = p.V0, P0 = p.n * p.R * p.T0 / (V0 * 1e-3) / 1e5; return P0 * (V0 / Vl) ** gamma(cv); }

export default {
  id: 'thermo.adiabatic',
  integrator: 'analytic',
  state, adiabat, gamma, NREF,
  duration() { return DUR; },
  sample() { return DUR / 480; },
  at(p, t) { return { t, ...state(p, Math.min(1, t / DUR)) }; },
  measures(p) {
    const e = state(p, 1);
    return { gamma: gamma(p.cv), P0: p.n * p.R * p.T0 / (p.V0 * 1e-3) / 1e5, Ta: e.Ta, Pa: e.Pa, Pi: e.Pi, Wa: e.Wa, Wi: e.Wi, dUa: e.dUa };
  },
  validity(p) {
    const out = ['理想気体の準静的な（ゆっくりした）変化です。断熱変化は熱の出入りがなく、等温変化は熱をやりとりして温度を保ちます。W は気体が外部にした仕事です。'];
    if (Math.abs(p.r - 1) < 1e-9) out.push('体積が変わりません（V/V₀ = 1）。');
    return out;
  },
};
