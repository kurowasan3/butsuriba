// 理想 LC 回路の電気振動（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-5）
//   抵抗の無い理想回路（減衰しない）。抵抗のある RLC 回路の減衰振動・交流電源の RLC 回路（elm.rlc）とは別のモデル
//   向きの約束：q はコンデンサー C₁ の（はじめ正に帯電した側の）極板の電気量、i は C₁ が放電する向きを正とする電流。
//     したがって i = −dq/dt（「I = dq/dt」は、電流の正の向きを C₁ を充電する向きにとったときの式。ここでは符号が逆）
//   回路の式：q/C = L di/dt（コンデンサーの電圧＝コイルの誘導起電力）→ d²q/dt² = −q/(LC)、ω = 1/√(LC)
//   はじめ（t = 0）：q₀ = C V₀、i₀ = I₀（初期条件。I₀ ≠ 0 も扱える）
//     q(t) = q₀ cos ωt − (i₀/ω) sin ωt、i(t) = −dq/dt = q₀ω sin ωt + i₀ cos ωt
//   切りかえ（sw = 1）：電流が初めて最大（q = 0）になった時刻 t_s に、帯電していない C₂ = k C を C₁ に並列につなぐ。
//     q = 0・C₂ も電圧 0 なので電荷は移動せず、エネルギーも失われない（ほかの時刻につなぐと失われる：このモデルでは扱わない）。
//     その後は合成容量 C' = C + C₂ で、Q = q₁ + q₂ = −(i_s/ω') sin ω'(t − t_s)、i = i_s cos ω'(t − t_s)、ω' = 1/√(LC')
//   Q = q₁ + q₂（並列につないだコンデンサー全体の電気量）について、いつも i = −dQ/dt（切りかえの後、q₁ だけでは成り立たない）
//   エネルギー：U_C = Q²/(2C')（コンデンサー全体）、U_L = L i²/2、U = U_C + U_L は一定
//   p = { L [mH], C [μF], V0 [V], I0 [mA], sw（0/1）, k（C₂/C） }
export const FILE_VERSION = '0.7.3';
const TAU = 2 * Math.PI;

export function parts(p) {
  const L = p.L * 1e-3, C = p.C * 1e-6, q0 = C * p.V0, i0 = p.I0 * 1e-3;
  const w = 1 / Math.sqrt(L * C), T0 = TAU / w;
  const A = Math.hypot(q0, i0 / w);                 // 電荷の振幅
  const phi = Math.atan2(i0 / w, q0);               // q = A cos(ωt + φ)
  let ts = null;
  if (p.sw && A > 0) { const x = ((Math.PI / 2 - phi) % Math.PI + Math.PI) % Math.PI; ts = x / w; }   // 初めて q = 0 になる時刻（はじめから 0 なら 0）
  const C2 = (p.k ?? 1) * C, Cp = C + C2, wp = 1 / Math.sqrt(L * Cp);
  return { L, C, q0, i0, w, T0, A, phi, ts, C2, Cp, wp, Tp: TAU / wp };
}

// 時系列の整合（CI・テスト用）：states = [{ t, Q, q, i, UC, UL, U, ... }]（モデルの単位：μC・mA・μJ）
//   1. i = −dQ/dt（中心差分。切りかえの瞬間の前後は除く）　2. U = U_C + U_L が一定
//   3. 電気量の大きさが極大の点で電流 0、電流の大きさが極大の点で電気量 0
export function consistency(states, { tol = 2e-3 } = {}) {
  const errs = [], n = states.length;
  if (n < 5) return ['時系列が短すぎます'];
  const Imax = Math.max(...states.map(s => Math.abs(s.i)), 1e-300), Qmax = Math.max(...states.map(s => Math.abs(s.Q)), 1e-300);
  const Umax = Math.max(...states.map(s => Math.abs(s.U)), 1e-300);
  let worst = 0;
  for (let k = 1; k < n - 1; k++) {
    const a = states[k - 1], b = states[k + 1];
    if (a.sw !== b.sw) continue;
    const dQdt = (b.Q - a.Q) / (b.t - a.t);             // μC/s
    worst = Math.max(worst, Math.abs(-dQdt * 1e-3 - states[k].i) / Imax);
  }
  if (worst > tol) errs.push(`電流が i = −dQ/dt（C₁ が放電する向きが正）と合いません（ずれ ${(worst * 100).toFixed(2)}%）`);
  const U0 = states[0].U;
  if (states.some(s => Math.abs(s.U - U0) > 1e-9 * Umax || Math.abs(s.UC + s.UL - s.U) > 1e-9 * Umax)) errs.push('静電エネルギーと磁気エネルギーの和が一定ではありません');
  for (let k = 1; k < n - 1; k++) {
    const [a, b, c] = [states[k - 1], states[k], states[k + 1]];
    if (a.sw !== c.sw) continue;
    if (Math.abs(b.Q) >= Math.abs(a.Q) && Math.abs(b.Q) > Math.abs(c.Q) && Math.abs(b.Q) > 0.5 * Qmax && Math.abs(b.i) > 0.02 * Imax) { errs.push(`電気量が最大の時刻 ${b.t} に電流が 0 ではありません`); break; }
    if (Math.abs(b.i) >= Math.abs(a.i) && Math.abs(b.i) > Math.abs(c.i) && Math.abs(b.i) > 0.5 * Imax && Math.abs(b.Q) > 0.02 * Qmax) { errs.push(`電流が最大の時刻 ${b.t} に電気量が 0 ではありません`); break; }
  }
  return errs;
}

export default {
  id: 'elm.lc',
  integrator: 'analytic',
  parts, consistency,
  duration(p) { const P = parts(p); return P.ts != null ? P.ts + 2 * P.Tp : 3 * P.T0; },
  sample(p) { return this.duration(p) / 900; },
  playRate(p) { return parts(p).T0 / 2; },   // プレーヤー：1 周期を 2 秒で見せる（v0.7.5）
  at(p, t) {
    const P = parts(p);
    let q1, q2 = 0, Q, i, Ctot;
    if (P.ts != null && t >= P.ts) {
      const is = P.q0 * P.w * Math.sin(P.w * P.ts) + P.i0 * Math.cos(P.w * P.ts), tau = t - P.ts;
      Q = -(is / P.wp) * Math.sin(P.wp * tau); i = is * Math.cos(P.wp * tau); Ctot = P.Cp;
      q1 = Q * P.C / P.Cp; q2 = Q * P.C2 / P.Cp;
    } else {
      Q = P.q0 * Math.cos(P.w * t) - (P.i0 / P.w) * Math.sin(P.w * t);
      i = P.q0 * P.w * Math.sin(P.w * t) + P.i0 * Math.cos(P.w * t); Ctot = P.C; q1 = Q;
    }
    const V = Q / Ctot, UC = Q * Q / (2 * Ctot), UL = P.L * i * i / 2;
    const Imax0 = P.A * P.w;
    return {
      t, ph: t / P.T0, q: q1 * 1e6, q2: q2 * 1e6, Q: Q * 1e6, i: i * 1e3, V, UC: UC * 1e6, UL: UL * 1e6, U: (UC + UL) * 1e6,
      qr: P.A ? q1 / P.A : 0, ir: Imax0 ? i / Imax0 : 0, sw: P.ts != null && t >= P.ts ? 1 : 0,
    };
  },
  measures(p) {
    const P = parts(p), U = (P.A * P.A / (2 * P.C)) * 1e6;
    const out = { T: P.T0, Imax: P.A * P.w * 1e3, U };
    if (P.ts != null) Object.assign(out, { ts: P.ts, Tp: P.Tp, Vp: Math.sqrt(2 * U * 1e-6 / P.Cp) });
    return out;
  },
  validity(p) { return ['抵抗の無い理想 LC 回路のモデルです（振動は減衰しません）。抵抗のある回路の減衰振動は、このモデルでは扱いません。', ...(p.sw ? ['C₂ をつなぐのは、電流が最大（C₁ の電圧が 0）の瞬間だけです。ほかの瞬間につなぐと電荷が急に移動してエネルギーが失われますが、このモデルでは扱いません。'] : [])]; },
};
