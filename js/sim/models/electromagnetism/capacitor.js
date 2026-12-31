// 平行板コンデンサー：極板の間隔を変える・誘電体を入れる（v0.7.5）
//   正方形の極板（面積 S、1辺 L = √S）、間隔 d。端の効果（極板の外へはみ出す電場）は無視する。
//   電気容量 C = ε₀ S/d。比誘電率 ε_r の誘電体（厚さ d、間をすき間なく埋める板）を長さ xL まで差しこむと、
//     差しこんだ部分と空気の部分の並列：C = (ε₀ S/d){1 + (ε_r − 1)x}（x：差しこんだ割合 0〜1）
//   電池（電圧 V）につないだまま（mode = 1）：電圧が V のまま、Q = CV が変わる。電池がする仕事 W_電池 = V ΔQ
//   電池から切りはなす（mode = 0）：電気量 Q₀ = C₀V のまま、電圧 Q₀/C が変わる。W_電池 = 0
//   極板の間の電場 E = V_C/d（誘電体の部分も空気の部分も同じ電圧・同じ間隔なので同じ大きさ）
//   静電エネルギー U = ½ C V_C²。エネルギーの収支：ΔU = W_外 + W_電池（W_外：ゆっくり動かすのに外力がした仕事）
//   外力（動かす向きを正。ゆっくり動かすので、静電気力とつり合う）：
//     間隔を変える … 極板どうしの引力 Q²/(2ε₀S) につり合う、間隔を広げる向きの力 F = Q²/(2ε₀S)
//     誘電体を入れる … 誘電体は引きこまれる（力 ½V_C² dC/d(xL)）ので、外力は入れる向きと逆：F = −½V_C² dC/d(xL)
//   proc：0 間隔を d₀ → d₁ に変える、1 誘電体を x = 0 → 1 まで入れる（間隔は d₀）。時刻 0〜4 秒でゆっくり変える
// p = { S [cm²], d0 [mm], d1 [mm], er, V [V], mode（1 つないだまま・0 切りはなす）, proc（0 間隔・1 誘電体） }
export const FILE_VERSION = '0.7.5';
export const EPS0 = 8.8541878128e-12;   // 真空の誘電率 [F/m]
export const DUR = 4;

export function cap(p, d, x) { return EPS0 * p.S * 1e-4 / (d * 1e-3) * (1 + (p.er - 1) * x); }   // [F]
// 変化の割合 s（0〜1）での間隔 [mm] と誘電体の割合
export function geom(p, s) { return Math.round(p.proc) === 0 ? { d: p.d0 + (p.d1 - p.d0) * s, x: 0 } : { d: p.d0, x: s }; }

export function state(p, s) {
  const { d, x } = geom(p, s), C0 = cap(p, p.d0, 0), C = cap(p, d, x), on = p.mode >= 0.5;
  const Q0 = C0 * p.V, Q = on ? C * p.V : Q0, Vc = Q / C;
  const U = 0.5 * Q * Vc, U0 = 0.5 * Q0 * p.V;
  const Wb = on ? p.V * (Q - Q0) : 0;
  const S = p.S * 1e-4, L = Math.sqrt(S);
  const F = Math.round(p.proc) === 0 ? Q * Q / (2 * EPS0 * S) : -0.5 * Vc * Vc * EPS0 * S * (p.er - 1) / (d * 1e-3 * L);
  return { s, d, x, C: C * 1e12, Q: Q * 1e9, Vc, E: Vc / (d * 1e-3), U: U * 1e9, Wb: Wb * 1e9, Wext: (U - U0 - Wb) * 1e9, F: F * 1e6 };
}

export default {
  id: 'elm.capacitor',
  integrator: 'analytic',
  cap, geom, state,
  duration() { return DUR; },
  sample() { return DUR / 480; },
  at(p, t) { return { t, ...state(p, Math.min(1, t / DUR)) }; },
  measures(p) {
    const a = state(p, 0), b = state(p, 1);
    return { C0: a.C, C1: b.C, rC: b.C / a.C, Q1: b.Q, V1: b.Vc, dU: b.U - a.U, Wext: b.Wext, Wb: b.Wb };
  },
  validity(p) {
    const out = ['極板の端の効果（外へはみ出す電場）は無視し、極板の間の電場は一様とみなします。極板・誘電体はゆっくり動かします。'];
    if (Math.round(p.proc) === 0 && Math.abs(p.d1 - p.d0) < 1e-9) out.push('間隔が変わりません（d₁ = d₀）。');
    if (Math.round(p.proc) === 1 && Math.abs(p.er - 1) < 1e-9) out.push('比誘電率 1 の板は、空気と同じで何も変わりません。');
    return out;
  },
};
