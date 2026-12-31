// ホール効果（v0.7.3・Phase 2-4 第2段階）。設計：docs/phase2-4_stage2_design.md §3-2
//   座標：電流 I は x 方向（+x が正）、磁場 B は z 方向（+z が正。紙面の裏から表）、板の幅 w は y 方向、厚さ d
//   キャリアの電荷 q = s·e（s = −1 電子・+1 正孔）、数密度 n
//
//   ■ 定常モデル（高校物理の標準の説明）：steady(p)。τ_m・τ_H・金属かどうかを参照しない
//     v_x = I/(q n w d)、横向きの力 F_y = q(E_y − v_x B)、つり合い F_y = 0 → E_y,∞ = v_x B、
//     V(w) − V(0) = −E_y,∞ w = −IB/(q n d)
//
//   ■ 過渡モデル（発展：現象論的な一次遅れ近似）：at(p, t)。適用の条件は quantitative(p)
//     E_y(t) = E_y,∞ (1 − e^{−t/τ_H})                      … 現象論的な仮定（普遍的な法則ではない）
//     過減衰近似 v_y = (τ_m/m) F_y = (μ/e) F_y             … 慣性を無視（τ_m ≪ τ_H のとき）
//       → v_y(t) = A e^{−t/τ_H}、A = −(ω_c τ_m) v_x（ω_c τ_m = s μ B）
//     慣性を残した解（v_y(0) = 0）：v_y = A (e^{−t/τ_H} − e^{−t/τ_m})/(1 − ε)、ε = τ_m/τ_H
//     側面の電荷の面密度は計算しない（形状・誘電率・境界条件を含む別のモデルが要る）
//
//   p = { s, I [A], B [T], n [m⁻³], w [mm], d [mm], mu [m²/(V·s)], tauH [ps], taum [ps], metal（0/1） }
export const FILE_VERSION = '0.7.3';
import { PHYS } from '../../core/constants.js';
export const E = PHYS.e;
export const EPS_MAX = 0.01;   // 過減衰近似を定量的に使う条件 ε = τ_m/τ_H ≤ 0.01（誤差の上界 2ε/(1−ε) ≈ 2%）

const si = (p) => ({ ...p, w: p.w * 1e-3, d: p.d * 1e-3, tauH: p.tauH * 1e-12, taum: p.taum * 1e-12, q: Math.sign(p.s || -1) * E });

// 定常モデル：τ_m・τ_H・metal を使わない
export function steady(p) {
  const { q, I, B, n, w, d } = si(p);
  const vx = I / (q * n * w * d);
  const Ey = vx * B;
  const FB = -q * vx * B;          // ローレンツ力の y 成分（電場が無いとき＝はじめ）
  const FE = q * Ey;               // 定常の電場による力
  const V = -Ey * w;               // V(w) − V(0)
  return {
    q, vx, Ey, FB, FE, Fy: FB + FE, vy: 0, V, VH: Math.abs(V),
    high: Math.abs(V) < 1e-300 ? null : (V > 0 ? 'w' : '0'),                 // 電位の高い面（y = w か y = 0）
    collect: FB === 0 ? null : (FB < 0 ? '0' : 'w'),                         // キャリアが曲がって集まる面
  };
}

// 過渡モデルを定量的に使えるか（使えないときは、時間変化のグラフ・数値を出さない）
export function quantitative(p) {
  const eps = p.taum / p.tauH;
  if (p.metal) return { ok: false, eps, reason: '金属ではこの近似の条件（τ_m ≪ τ_H）が成り立たないため、時間変化の数値は予測しません。力の向き・電荷のたまる側面・定常でのつり合いは、定性的な説明として成り立ちます。' };
  if (!(eps <= EPS_MAX)) return { ok: false, eps, reason: `τ_m/τ_H = ${+eps.toPrecision(3)} で、τ_m が τ_H に比べて十分短くない（${EPS_MAX} 以下でない）ため、この近似は使えません。時間変化のグラフ・数値は出しません。` };
  return { ok: true, eps, reason: null };
}

// 過減衰近似が成り立ち始める時刻 t* = τ_m ln(τ_H/τ_m)（これより前は誤差の評価から外す）
export const tStar = (p) => { const { taum, tauH } = si(p); return taum * Math.log(tauH / taum); };

export default {
  id: 'elm.hall',
  integrator: 'analytic',
  steady, quantitative, tStar,
  duration(p) { return 6 * p.tauH * 1e-12; },
  sample(p) { return 6 * p.tauH * 1e-12 / 400; },
  playRate(p) { return p.tauH * 1e-12; },   // プレーヤー：τ_H を 1 秒で見せる（v0.7.5）
  at(p, t) {
    const S = steady(p), P = si(p);
    const eps = P.taum / P.tauH;
    const g = Math.exp(-t / P.tauH);
    const Ey = S.Ey * (1 - g);
    const Fy = P.q * (Ey - S.vx * P.B);
    const vy = (P.mu / E) * Fy;                                         // 過減衰近似（τ_m/m = μ/e）
    const A = -(Math.sign(P.q) * P.mu * P.B) * S.vx;                    // = −(ω_c τ_m) v_x
    const vyi = Math.abs(1 - eps) < 1e-9 ? A * (t / P.tauH) * g : A * (g - Math.exp(-t / P.taum)) / (1 - eps);   // 慣性を残した解
    const r = (x) => (A === 0 ? 0 : x / A);
    return {
      t, tau: t / P.tauH, Ey, Fy, vy, vyi, vx: S.vx, V: -Ey * P.w,
      Er: S.Ey === 0 ? 0 : Ey / S.Ey, vr: r(vy), vir: r(vyi),
    };
  },
  measures(p) {
    const S = steady(p), P = si(p);
    return { VH: S.VH, vx: S.vx, Einf: S.Ey, eps: P.taum / P.tauH, muB: P.mu * Math.abs(P.B), mstar: E * P.taum / P.mu / PHYS.me };
  },
  // 発展の注意（登録簿の advanced.notice）と、近似を使えない理由（quantitative の reason）は、プレーヤーが別に出す（v0.7.5）
  validity(p) {
    const q = quantitative(p);
    return ['電流・磁場・電位の高い面・定常のホール電圧は、高校物理の定常状態のモデル（電場による力とローレンツ力のつり合い）で求めます。', ...(q.ok ? [] : [q.reason])];
  },
};
