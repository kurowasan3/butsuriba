// 空気の抵抗を受ける落下（抵抗力が速さに比例：R = kv）。鉛直下向きを正
//   運動方程式 m dv/dt = mg − kv → v = v_t + (v0 − v_t) e^(−t/τ)
//   終端速度 v_t = mg/k、時定数 τ = m/k（t = τ で、はじめとの差の 1/e ≈ 37% まで縮む）
//   落下距離 y = v_t t + (v0 − v_t) τ (1 − e^(−t/τ))
//   エネルギー：重力のした仕事 mgy = 運動エネルギーの増加 + 抵抗が奪ったエネルギー Q（Q = ∫kv² dt）
// p = { m [kg], k [kg/s], v0 [m/s]（下向き正。負なら投げ上げ） }
export const FILE_VERSION = '0.7.4';
export const G = 9.8;

export default {
  id: 'mech.drag',
  integrator: 'analytic',
  tau(p) { return p.m / p.k; },
  vt(p) { return p.m * G / p.k; },
  duration(p) { return Math.min(60, 5 * this.tau(p)); },
  sample(p) { return Math.min(1 / 120, this.duration(p) / 1200); },
  playRate(p) { return Math.max(1, this.duration(p) / 12); },   // 長くても 12 秒ほどで見終わる
  at(p, t) {
    // 桁落ちを避ける形（k が小さく τ が長いときも自由落下に正しく近づく）：
    //   v = v0 e^(−x) + v_t (1 − e^(−x))、y = v0 τ (1 − e^(−x)) + v_t τ (x − 1 + e^(−x))、x = t/τ
    const tau = this.tau(p), vt = this.vt(p), x = t / tau, e = Math.exp(-x), one = -Math.expm1(-x);
    const f = x < 1e-3 ? x * x / 2 - x ** 3 / 6 + x ** 4 / 24 : x - one;
    const v = p.v0 * e + vt * one, y = p.v0 * tau * one + vt * tau * f;
    const K = 0.5 * p.m * v * v, K0 = 0.5 * p.m * p.v0 * p.v0, Wg = p.m * G * y;
    return { t, v, a: G - v / tau, y, vt, vfree: p.v0 + G * t, R: p.k * v, K, Wg, Q: Wg - (K - K0) };
  },
  measures(p) { return { vt: this.vt(p), tau: this.tau(p), t95: this.tau(p) * Math.log(20) }; },
  validity(p) {
    const out = [];
    if (this.vt(p) > 40) out.push(`終端速度 ${(this.vt(p)).toFixed(0)} m/s は大きく、実際の空気中では抵抗が速さの2乗に比例する領域です（このモデルは速さに比例する抵抗）。`);
    if (this.duration(p) >= 60 && 5 * this.tau(p) > 60) out.push('時定数が長いので、60 秒までを表示しています。');
    return out;
  },
};
