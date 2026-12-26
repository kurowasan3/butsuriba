// 正弦波の伝わり方。y(x, t) = A sin 2π(f t − s x / λ)（s = +1 で +x 向き、−1 で −x 向き）
// 媒質の各点は上下に単振動するだけで、波形（山）は速さ v = fλ で進む。点 P（x = xP）の変位と速度も追う
// p = { A [m], lambda [m], f [Hz], dir（+1 / −1）, xP [m] }
export const FILE_VERSION = '0.7.2';
export const XMAX = 8;   // 表示する媒質の長さ [m]
const TAU = 2 * Math.PI;
export default {
  id: 'wave.traveling',
  integrator: 'analytic',
  duration({ f }) { return Math.min(20, 3 / f); },
  y({ A, lambda, f, dir }, x, t) { return A * Math.sin(TAU * (f * t - Math.sign(dir || 1) * x / lambda)); },
  at(p, t) {
    const ph = TAU * (p.f * t - Math.sign(p.dir || 1) * p.xP / p.lambda);
    return { t, yP: p.A * Math.sin(ph), vP: p.A * TAU * p.f * Math.cos(ph), crest: this.crest(p, t) };
  },
  // 1つの山の位置。t = 0 の山は、+x 向きの波 −A sin(2πx/λ) では x = 3λ/4、−x 向きの波 A sin(2πx/λ) では x = λ/4。
  // 速さ fλ で進み、表示範囲の端で折り返す（折り返しの幅を波長の整数倍にして、いつも山の上にあるようにする）
  crest(p, t) {
    const s = Math.sign(p.dir || 1), span = p.lambda * Math.max(1, Math.floor(XMAX / p.lambda + 1e-9));
    const x = (s > 0 ? 0.75 : 0.25) * p.lambda + s * p.f * p.lambda * t;
    return ((x % span) + span) % span;
  },
  snapshot(p, t) {
    const n = 241, x = [], y = [];
    for (let i = 0; i < n; i++) { const xi = XMAX * i / (n - 1); x.push(xi); y.push(this.y(p, xi, t)); }
    return { x, y };
  },
  measures({ lambda, f }) { return { v: f * lambda, T: 1 / f }; },
  validity() { return []; },
};
