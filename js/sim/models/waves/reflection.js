// 固定端・自由端での反射と定常波。長さ L のひもの左端 x = 0 から、右向きに波を送り込む（t = 0 に出し始める）
//   入射波 y_i(x, t) = g(vt − x)、g(ξ) = A sin(2πξ/λ)（ξ ≥ 0。ξ < 0 はまだ届いていない）
//     パルス：g は 0 ≤ ξ ≤ λ/2 だけ（山1つ）
//   反射波：端 x = L の向こうから来る波と考える（鏡像）。y_r(x, t) = σ g(vt − (2L − x))
//     固定端 σ = −1（位相が π ずれる・山は谷になって返る。端はいつも節）
//     自由端 σ = +1（位相はずれない。端は腹）
//   合成波 y = y_i + y_r。連続波では、反射波が届いた範囲が定常波になる（節の間隔 λ/2）
//     固定端：節は端から 0, λ/2, λ, …   自由端：節は端から λ/4, 3λ/4, …
//   左端（波源）に戻った反射波は、そのまま出ていく（左端では反射しない）
// p = { end（0 固定端・1 自由端）, pulse（0 連続波・1 パルス）, lambda [m], A [m] }
export const FILE_VERSION = '0.7.4';
export const LEN = 4, V = 1;   // ひもの長さ [m]、波の速さ [m/s]
const TAU = 2 * Math.PI;

export default {
  id: 'wave.reflection',
  integrator: 'analytic',
  sigma(p) { return p.end ? 1 : -1; },
  g(p, xi) {
    if (xi < 0) return 0;
    if (p.pulse && xi > p.lambda / 2) return 0;
    return p.A * Math.sin(TAU * xi / p.lambda);
  },
  yi(p, x, t) { return this.g(p, V * t - x); },
  yr(p, x, t) { return this.sigma(p) * this.g(p, V * t - (2 * LEN - x)); },
  y(p, x, t) { return this.yi(p, x, t) + this.yr(p, x, t); },
  duration(p) { return p.pulse ? (2 * LEN + p.lambda / 2) / V + 0.4 : 2 * LEN / V + 3 * p.lambda / V; },
  sample(p) { return Math.min(1 / 120, p.lambda / V / 60); },
  at(p, t) {
    return { t, yEnd: this.y(p, LEN, t), yQ: this.y(p, LEN - p.lambda / 4, t) };
  },
  snapshot(p, t) {
    const n = 401, x = [], yi = [], yr = [], y = [];
    for (let i = 0; i < n; i++) {
      const xi = LEN * i / (n - 1), a = this.yi(p, xi, t), b = this.yr(p, xi, t);
      x.push(xi); yi.push(a); yr.push(b); y.push(a + b);
    }
    return { x, yi, yr, y };
  },
  // 定常波の節の位置（連続波のとき。端から測った距離が λ/2 の整数倍（固定端）、λ/4 + λ/2 の整数倍（自由端））
  nodes(p) {
    const out = [];
    for (let d = p.end ? p.lambda / 4 : 0; d <= LEN + 1e-9; d += p.lambda / 2) out.push(LEN - d);
    return out;
  },
  // 時刻 t に、反射波が届いている範囲 x ≥ xFrom（連続波）
  reflectedFrom(p, t) { return 2 * LEN - V * t; },
  measures(p) { return { phase: p.end ? 0 : Math.PI, node1: p.end ? p.lambda / 4 : 0, dnode: p.lambda / 2, tFill: 2 * LEN / V }; },
  validity(p) { return p.pulse ? [] : (p.lambda > LEN / 2 ? ['波長がひもの長さに比べて長いので、定常波の節が少ししか見えません。'] : []); },
};
