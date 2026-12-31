// 薄膜とくさび形空気層の干渉（光はほぼ垂直に入る。反射光の2本（上の面・下の面）の干渉）
//   上の物質 n1 | 膜（すき間）n | 下の物質 n3。膜の厚さ D
//   反射での位相のずれ：屈折率の小さい側から大きい側への反射で π（固定端反射に相当）。大 → 小では 0
//     上の面の反射：n > n1 なら π、下の面の反射：n3 > n なら π
//   2本の位相差 δ = 2π·2nD/λ + π(下の面) − π(上の面)。反射光の強さ I = cos²(δ/2)（2本の振幅を等しいとした近似）
//     ずれが「片方だけ」：強め合い 2nD = (m + 1/2)λ、弱め合い 2nD = mλ
//     ずれが「両方」か「どちらも無し」：強め合い 2nD = mλ、弱め合い 2nD = (m + 1/2)λ
//   setup = 0：薄膜（上は空気 n1 = 1、下は屈折率 ns の物質。ns = 1 ならシャボン膜、ns = 1.5 ならガラス上の膜）
//   setup = 1：くさび形のすき間（ガラス 1.5 の板2枚。長さ W = 50 mm の端に高さ h のすき間）
//     位置 x での厚さ D = h x / W。縞の間隔 Δx = λW/(2nh)。接している端（D = 0）は暗線（空気なら）
// p = { setup, lambda [nm], n, d [nm]（注目する点の厚さ）, ns, h [μm] }
export const FILE_VERSION = '0.7.4';
export const GLASS = 1.5, WEDGE_W = 50;   // ガラスの屈折率、くさびの長さ [mm]
const TAU = 2 * Math.PI;

export default {
  id: 'optics.thinfilm',
  integrator: 'analytic',
  indices(p) { return p.setup ? [GLASS, p.n, GLASS] : [1, p.n, p.ns]; },
  // 反射での位相のずれ [上の面, 下の面]（π なら 1、0 なら 0）
  shifts(p) { const [n1, n, n3] = this.indices(p); return [n > n1 ? 1 : 0, n3 > n ? 1 : 0]; },
  delta(p, D, lambda = p.lambda) { const [s1, s2] = this.shifts(p); return TAU * 2 * p.n * D / lambda + Math.PI * (s2 - s1); },
  I(p, D, lambda = p.lambda) { return Math.cos(this.delta(p, D, lambda) / 2) ** 2; },
  // 表示する厚さの範囲 [nm]
  Dmax(p) { return p.setup ? p.h * 1000 : 1500; },
  // くさび：厚さ D [nm] の位置 [mm]
  xOf(p, D) { return D / (p.h * 1000) * WEDGE_W; },
  duration() { return 4; },
  sample() { return 1 / 60; },
  at(p, t) { return { t, Inow: this.I(p, p.d) }; },
  snapshot(p) {
    const key = JSON.stringify(p);
    if (this._snap && this._snap.key === key) return this._snap.v;
    const Dm = this.Dmax(p), n = Math.max(801, Math.min(8001, Math.ceil(Dm / (p.lambda / (2 * p.n)) * 40)));
    const D = [], I = [], lam = [], Is = [];
    for (let i = 0; i < n; i++) { const x = Dm * i / (n - 1); D.push(x); I.push(this.I(p, x)); }
    for (let i = 0; i <= 400; i++) { const l = 380 + 400 * i / 400; lam.push(l); Is.push(this.I(p, p.d, l)); }
    const v = { D, I, lam, Is };
    this._snap = { key, v };
    return v;
  },
  measures(p) {
    const [s1, s2] = this.shifts(p), one = s1 !== s2, dD = p.lambda / (2 * p.n);
    return {
      dphase: one ? Math.PI : 0,
      Dbright: one ? dD / 2 : dD,   // 最初に（いちばん薄いところで）強め合う厚さ（D > 0）
      dD,
      dx: p.setup ? p.lambda * 1e-9 * WEDGE_W / (2 * p.n * p.h * 1e-6) : null,
      Inow: this.I(p, p.d),
    };
  },
  validity(p) {
    const out = [];
    if (p.setup && p.d > this.Dmax(p)) out.push(`注目する厚さ ${p.d} nm は、くさびのいちばん厚いところ（${p.h} μm）を超えています。`);
    const [n1, , n3] = this.indices(p);
    if (p.n === n1 || p.n === n3) out.push('膜と、上または下の物質の屈折率が等しいので、その境界では光は反射しません。実際には干渉縞は見えません（グラフは反射があるとした場合）。');
    return out;
  },
};
