// ばねでつないだ2物体の振動（なめらかな水平面、等しい質量 m）
//   walls = 1：壁 −(k)− 物体1 −(kc)− 物体2 −(k)− 壁
//   walls = 0：物体1 −(kc)− 物体2（ばね1本だけ。壁なし）
//   重心の座標 X = (x1 + x2)/2 と相対変位 q = x1 − x2 に分けると、それぞれ独立に単振動する（基準振動）
//     X：ω1 = √(k/m)（同位相の振動。壁がないと ω1 = 0 で、重心は等速度運動）
//     q：ω2 = √((k + 2kc)/m)（逆位相の振動）
//   片方だけ引いて放すと、2つの基準振動の重ね合わせ → うなり。エネルギーは周期 2π/(ω2 − ω1) で2物体の間を行き来する
// x1・x2 はつり合いの位置からの変位（右向き正）
// p = { walls（0・1）, mode（0 片方だけ・1 同位相・2 逆位相）, A [m], m [kg], k [N/m], kc [N/m], u [m/s]（はじめに物体1に与える速さ） }
export const FILE_VERSION = '0.7.4';
export const GAP = 1;   // つり合いの位置での、壁・物体どうしの間隔（表示用）[m]

function init(p) {
  const x1 = p.A, x2 = p.mode === 0 ? 0 : p.mode === 1 ? p.A : -p.A;
  return { x1, x2, v1: p.u, v2: 0 };
}

export default {
  id: 'mech.coupled',
  integrator: 'analytic',
  init,
  omegas(p) { return [p.walls ? Math.sqrt(p.k / p.m) : 0, Math.sqrt(((p.walls ? p.k : 0) + 2 * p.kc) / p.m)]; },
  beatPeriod(p) { const [w1, w2] = this.omegas(p); return p.walls && w2 > w1 ? 2 * Math.PI / (w2 - w1) : null; },
  duration(p) {
    const [w1, w2] = this.omegas(p), T2 = 2 * Math.PI / w2;
    const Tb = this.beatPeriod(p);
    return Math.min(60, Math.max(6 * T2, Tb ? 1.05 * Tb : 0));
  },
  sample(p) { const [, w2] = this.omegas(p); return Math.min(1 / 120, 2 * Math.PI / w2 / 40); },
  // アニメーションは 1 秒に 0.4〜1 回ほど振動して見えるように
  playRate(p) { const f = this.omegas(p)[1] / (2 * Math.PI); return Math.max(0.25, Math.min(4, this.duration(p) / 20, 1 / f)); },
  at(p, t) {
    const [w1, w2] = this.omegas(p), s = init(p);
    const X0 = (s.x1 + s.x2) / 2, V0 = (s.v1 + s.v2) / 2, q0 = s.x1 - s.x2, u0 = s.v1 - s.v2;
    const X = w1 > 0 ? X0 * Math.cos(w1 * t) + V0 / w1 * Math.sin(w1 * t) : X0 + V0 * t;
    const VX = w1 > 0 ? -X0 * w1 * Math.sin(w1 * t) + V0 * Math.cos(w1 * t) : V0;
    const q = q0 * Math.cos(w2 * t) + u0 / w2 * Math.sin(w2 * t), vq = -q0 * w2 * Math.sin(w2 * t) + u0 * Math.cos(w2 * t);
    const x1 = X + q / 2, x2 = X - q / 2, v1 = VX + vq / 2, v2 = VX - vq / 2;
    const kw = p.walls ? p.k : 0, Uc = 0.5 * p.kc * q * q;
    // それぞれの物体のエネルギー：運動エネルギー＋端のばねの弾性エネルギー＋中央のばねの半分
    const E1 = 0.5 * p.m * v1 * v1 + 0.5 * kw * x1 * x1 + Uc / 2, E2 = 0.5 * p.m * v2 * v2 + 0.5 * kw * x2 * x2 + Uc / 2;
    return { t, x1, x2, v1, v2, xc: X, xr: q, vc: VX, E1, E2, E: E1 + E2 };
  },
  measures(p) {
    const [w1, w2] = this.omegas(p), Tb = this.beatPeriod(p), s = init(p), kw = p.walls ? p.k : 0;
    const E = 0.5 * p.m * (s.v1 ** 2 + s.v2 ** 2) + 0.5 * kw * (s.x1 ** 2 + s.x2 ** 2) + 0.5 * p.kc * (s.x1 - s.x2) ** 2;
    return { f1: w1 / (2 * Math.PI), f2: w2 / (2 * Math.PI), Tb, E };
  },
  validity(p) {
    const out = [];
    if (!p.walls) out.push('壁なし（ばね1本）：両端のばね定数 k は使いません。同位相の振動は無く（ω = 0）、重心は等速度で動きます。');
    if (!p.walls && p.mode === 1 && p.u === 0) out.push('同じ向きに同じだけずらしただけなので、ばねは伸び縮みせず、2物体は動きません。');
    return out;
  },
};
