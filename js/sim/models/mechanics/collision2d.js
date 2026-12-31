// 平面上の2球の衝突（斜め衝突）。なめらかな（摩擦のない）同じ半径の2球。球2ははじめ原点で静止
//   球1は y = b·2R の直線上を +x 向きに速さ v0 で進む（b：衝突パラメータ。中心どうしの距離 2R に対する比）
//   接触したとき、中心を結ぶ向き（球1 → 球2）n = (√(1 − b²), −b)
//   撃力は n の向きだけにはたらく（なめらか）：n に垂直な成分は変わらず、n 方向は1次元の衝突と同じ
//     u1n = (m1 − e m2) v1n / (m1 + m2)、u2n = m1 (1 + e) v1n / (m1 + m2)、v1n = v0 √(1 − b²)
//   運動量はベクトルとして保存。e = 1・等しい質量なら衝突後の2球は直角に分かれる（b ≠ 0）
// p = { mr（質量比 m2/m1）, e, b, v0 [m/s] }。m1 = 1 kg
export const FILE_VERSION = '0.7.4';
export const R = 0.15, X0 = -1.2, M1 = 1;   // 球の半径 [m]、球1のはじめの x [m]、球1の質量 [kg]
const DEG = 180 / Math.PI;

export default {
  id: 'mech.collision2d',
  integrator: 'analytic',
  normal({ b }) { return [Math.sqrt(1 - b * b), -b]; },
  contactX({ b }) { return -2 * R * Math.sqrt(1 - b * b); },
  collisionTime(p) { return (this.contactX(p) - X0) / p.v0; },
  // 衝突後の速度 [u1, u2]（それぞれ [x, y]）
  after(p) {
    const m1 = M1, m2 = p.mr * M1, n = this.normal(p), v1n = p.v0 * n[0];
    const t1 = [p.v0 - v1n * n[0], -v1n * n[1]];   // 接線成分（変わらない）
    const u1n = (m1 - p.e * m2) * v1n / (m1 + m2), u2n = m1 * (1 + p.e) * v1n / (m1 + m2);
    return [[t1[0] + u1n * n[0], t1[1] + u1n * n[1]], [u2n * n[0], u2n * n[1]]];
  },
  duration(p) { return this.collisionTime(p) + Math.max(0.8, 1.4 / p.v0); },
  sample(p) { return Math.min(1 / 120, this.duration(p) / 600); },
  at(p, t) {
    const tc = this.collisionTime(p), m2 = p.mr * M1, y1 = 2 * R * p.b;
    let x1, yy1, x2, y2, u1, u2;
    if (t <= tc) { u1 = [p.v0, 0]; u2 = [0, 0]; x1 = X0 + p.v0 * t; yy1 = y1; x2 = 0; y2 = 0; }
    else {
      [u1, u2] = this.after(p);
      const c1 = [this.contactX(p), y1], dt = t - tc;
      x1 = c1[0] + u1[0] * dt; yy1 = c1[1] + u1[1] * dt; x2 = u2[0] * dt; y2 = u2[1] * dt;
    }
    const px = M1 * u1[0] + m2 * u2[0], py = M1 * u1[1] + m2 * u2[1];
    const K = 0.5 * M1 * (u1[0] ** 2 + u1[1] ** 2) + 0.5 * m2 * (u2[0] ** 2 + u2[1] ** 2);
    return { t, x1, y1: yy1, x2, y2, v1x: u1[0], v1y: u1[1], v2x: u2[0], v2y: u2[1], v1: Math.hypot(...u1), v2: Math.hypot(...u2), px, py, K, hit: t > tc ? 1 : 0 };
  },
  measures(p) {
    const [u1, u2] = this.after(p), m2 = p.mr * M1, s1 = Math.hypot(...u1), s2 = Math.hypot(...u2), tiny = 1e-9 * p.v0;
    const K0 = 0.5 * M1 * p.v0 ** 2, K1 = 0.5 * M1 * s1 * s1 + 0.5 * m2 * s2 * s2;
    const th1 = s1 > tiny ? Math.atan2(u1[1], u1[0]) * DEG : null, th2 = s2 > tiny ? Math.atan2(u2[1], u2[0]) * DEG : null;
    const sep = th1 != null && th2 != null ? Math.acos(Math.max(-1, Math.min(1, (u1[0] * u2[0] + u1[1] * u2[1]) / (s1 * s2)))) * DEG : null;
    const dK = Math.abs(K1 - K0) < 1e-12 * K0 ? 0 : K1 - K0;   // 弾性衝突の丸め誤差（10⁻¹⁶ ほど）は 0 と表示
    return { th1, th2, sep, Kratio: K1 / K0, dK, p0: M1 * p.v0 };
  },
  validity(p) {
    // なめらかな球のモデル：撃力は中心を結ぶ向きだけ（球の回転・表面の摩擦は考えない）
    if (p.e === 0 && p.b > 0) return ['e = 0 でも、なめらかな球では中心を結ぶ向きに垂直な速度が残るので、2球は一体になりません（このモデルは球の回転・表面の摩擦を考えません）。'];
    return [];
  },
};
