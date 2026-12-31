// 回折格子と単スリットの回折（フラウンホーファー回折。スクリーンは十分遠い）
//   スリット N 本（間隔 d、幅 a）に、波長 λ の平行光が垂直に入る。回折角 θ の向きの明るさ
//     I(θ) = I_env(θ) · [sin(Nγ) / (N sin γ)]²、γ = π d sinθ / λ（となりのスリットとの位相差の半分）
//     I_env(θ) = [sin β / β]²、β = π a sinθ / λ（単スリットの回折による包絡線）
//   主極大：d sinθ = mλ（N によらない）。主極大の幅（となりの暗線まで）は sinθ で λ/(Nd)：N が大きいほど鋭い
//   単スリットの暗線：a sinθ = mλ（m ≠ 0）。包絡線が 0 になる次数の主極大は消える（欠ける）
//   I は中央の明るさで割った値（N 本のときの中央 = 1）
// p = { N, d [μm], a [μm], lambda [nm] }
export const FILE_VERSION = '0.7.4';

const sinc2 = (b) => (Math.abs(b) < 1e-9 ? 1 : (Math.sin(b) / b) ** 2);
// [sin(Nγ)/(N sin γ)]²（sin γ = 0 では 1：主極大）
export function arrayFactor(N, g) {
  const s = Math.sin(g);
  if (Math.abs(s) < 1e-9) return 1;
  return (Math.sin(N * g) / (N * s)) ** 2;
}

export default {
  id: 'optics.grating',
  integrator: 'analytic',
  // 表示する角度の範囲（度）：主極大が 3〜4 次まで・包絡線の最初の暗線の外まで
  thMax(p) { const l = p.lambda * 1e-3; return Math.asin(Math.min(0.97, Math.max(3.6 * l / p.d, 1.6 * l / p.a, 0.12))) * 180 / Math.PI; },
  intensity(p, th) {   // th [rad]
    const l = p.lambda * 1e-3, s = Math.sin(th);
    return sinc2(Math.PI * p.a * s / l) * arrayFactor(p.N, Math.PI * p.d * s / l);
  },
  envelope(p, th) { return sinc2(Math.PI * p.a * Math.sin(th) / (p.lambda * 1e-3)); },
  // 主極大の回折角（度）。|sinθ| < 1 のもの。包絡線がちょうど 0 になる次数（欠ける次数）は missing
  orders(p) {
    const l = p.lambda * 1e-3, out = [];
    for (let m = -Math.floor(p.d / l); m <= Math.floor(p.d / l); m++) {
      const s = m * l / p.d; if (Math.abs(s) >= 1) continue;
      const th = Math.asin(s), env = this.envelope(p, th);
      out.push({ m, th: th * 180 / Math.PI, env, missing: m !== 0 && env < 1e-6 });
    }
    return out;
  },
  duration() { return 4; },
  sample() { return 1 / 60; },
  at(p, t) { return { t }; },
  // 分布は時刻によらないので、同じ条件なら計算し直さない
  snapshot(p) {
    const key = JSON.stringify(p);
    if (this._snap && this._snap.key === key) return this._snap.v;
    const v = this.profileAt(p);
    this._snap = { key, v };
    return v;
  },
  profileAt(p) {
    const T = this.thMax(p) * Math.PI / 180, l = p.lambda * 1e-3;
    // 主極大の幅（sinθ で λ/(Nd)）に 10 点以上
    const n = Math.max(801, Math.min(12001, Math.ceil(2 * Math.sin(T) / (l / (p.N * p.d)) * 10)));
    const th = [], I = [], env = [], I2 = [];
    for (let i = 0; i < n; i++) {
      const x = -T + 2 * T * i / (n - 1), e = this.envelope(p, x);
      th.push(x * 180 / Math.PI); env.push(e); I.push(this.intensity(p, x));
      I2.push(e * arrayFactor(2, Math.PI * p.d * Math.sin(x) / (p.lambda * 1e-3)));
    }
    return { th, I, env, I2 };
  },
  measures(p) {
    const l = p.lambda * 1e-3, D = 180 / Math.PI;
    return {
      th1: l / p.d < 1 ? Math.asin(l / p.d) * D : null,
      width: 2 * Math.asin(Math.min(1, l / (p.N * p.d))) * D,
      orders: this.orders(p).filter(o => !o.missing).length,
      thEnv: l / p.a < 1 ? Math.asin(l / p.a) * D : null,
    };
  },
  validity(p) {
    const out = [];
    if (p.a > p.d) out.push('スリットの幅 a が間隔 d より大きく、となりのスリットと重なってしまいます（あり得ない配置）。a ≤ d にしてください。');
    if (p.d < p.lambda * 1e-3) out.push('格子の間隔が波長より小さいので、1次の回折光は出ません（d sinθ = λ を満たす θ がない）。');
    return out;
  },
};
