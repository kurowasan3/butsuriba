// 2次元のドップラー効果（静止した媒質中の音。v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-7）
//   共通の座標系（地面に固定。媒質＝空気も静止、風なし）：音源 S と観測者 O はそれぞれ等速直線運動
//     S(t) = S₀ + u_s t、O(t) = O₀ + u_o t
//   時刻 t_e に S が出した音が時刻 t_r に O に届く条件：|O(t_r) − S(t_e)| = V (t_r − t_e)、t_e < t_r
//   視線の向き n = (O(t_r) − S(t_e)) / |O(t_r) − S(t_e)|（音を出した位置から、受け取った位置へ）
//   受け取る振動数 f = f₀ (V − u_o·n) / (V − u_s·n)   … 上の条件を t_e で微分した dt_r/dt_e の逆数
//     速度の視線方向の成分（u·n）だけが効く。視線に垂直な成分は（この古典的な音のモデルでは）効かない
//     u_s·n = v cos θ（θ：音源の速度と、音源から観測者への向きのなす角）
//   適用の範囲：音源の速さ < V（等号以上では、同時に複数の音が届き衝撃波ができる。t_e が1つに決まらない）、
//     観測者が視線の向きに V 以上で遠ざからない（V − u_o·n > 0）。風がある場合・相対論的な場合は扱わない
//   レジストリの場面（#4 の配置）：音源は y = 0 の道路を +x 向きに速さ vs（t = 0 に原点＝最接近点）、
//     観測者は t = 0 に (0, D)、速度 (vox, voy)。時刻はトレースの t から tr = t − duration/2（最接近の頃が中央）
//   p = { f0 [Hz], V [m/s], vs [m/s], D [m], vox [m/s], voy [m/s] }
export const FILE_VERSION = '0.7.3';

const sub = (a, b) => [a[0] - b[0], a[1] - b[1]], dot = (a, b) => a[0] * b[0] + a[1] * b[1], norm = (a) => Math.hypot(a[0], a[1]);
const pos = (m, t) => [m.r0[0] + m.u[0] * t, m.r0[1] + m.u[1] * t];

// 一般の等速直線運動：src = { r0, u }、obs = { r0, u }。受け取る時刻 tr の音を出した時刻 te と、振動数の比
export function emission(src, obs, V, tr) {
  if (norm(src.u) >= V) throw new Error('音源の速さが音速以上のときは、届く音が1つに決まりません（衝撃波。このモデルの範囲外）');
  const O = pos(obs, tr);
  const g = (te) => V * (tr - te) - norm(sub(O, pos(src, te)));   // te について単調に減る（音源の速さ < V）
  let lo = tr - 1, hi = tr;
  while (g(lo) < 0) lo = tr - 2 * (tr - lo);
  if (norm(sub(O, pos(src, tr))) === 0) return null;   // 同じ位置（届くまでの時間 0。視線の向きが決まらない）
  for (let k = 0; k < 200; k++) { const m = (lo + hi) / 2; if (g(m) > 0) lo = m; else hi = m; if (hi - lo < 1e-13 * Math.max(1, Math.abs(tr))) break; }
  const te = (lo + hi) / 2, Se = pos(src, te), R = sub(O, Se), r = norm(R), n = [R[0] / r, R[1] / r];
  const us = dot(src.u, n), uo = dot(obs.u, n);
  return { te, Se, O, r, n, us, uo, ratio: (V - uo) / (V - us), ok: V - uo > 0 };
}

export function applicable(p) {
  if (Math.abs(p.vs) >= p.V) return { ok: false, reason: `音源の速さ ${p.vs} m/s が音速 ${p.V} m/s 以上です。同時に複数の音が届き、衝撃波ができるので、このモデル（届く音が1つ）は使えません。` };
  if (Math.hypot(p.vox, p.voy) >= p.V) return { ok: false, reason: '観測者の速さが音速以上です。音が届かない・追い越す場合があるので、このモデルは使えません。' };
  return { ok: true, reason: null };
}
const scene = (p) => ({ src: { r0: [0, 0], u: [p.vs, 0] }, obs: { r0: [0, p.D], u: [p.vox, p.voy] } });
const half = (p) => Math.max(2, 25 * Math.max(p.D, 5) / Math.max(Math.abs(p.vs), 1));

export default {
  id: 'wave.doppler2d',
  integrator: 'analytic',
  emission, applicable,
  duration(p) { return 2 * half(p); },
  sample(p) { return 2 * half(p) / 1600; },
  // t：トレースの時刻。tr = t − half（最接近の頃を中央に）
  at(p, t) {
    const tr = t - half(p), { src, obs } = scene(p);
    if (!applicable(p).ok) return { t, tr, f: NaN, cosT: NaN, xe: NaN, xs: NaN, te: NaN, vr: NaN };
    const e = emission(src, obs, p.V, tr);
    const sp = norm(src.u);
    if (!e) {   // 観測者と音源が同じ位置（D = 0 で通過する瞬間）：視線の向きが決まらない。前後の極限の平均を値にする（1点だけ）
      const m = this.measures(p);
      return { t, tr, te: tr, f: (m.fApproach + m.fRecede) / 2, cosT: 0, vr: 0, vor: 0, xe: pos(src, tr)[0], xs: pos(src, tr)[0], r: 0 };
    }
    return { t, tr, te: e.te, f: p.f0 * e.ratio, cosT: sp ? e.us / sp : 0, vr: e.us, vor: e.uo, xe: e.Se[0], xs: pos(src, tr)[0], r: e.r };
  },
  measures(p) {
    // 十分遠い（|x| ≫ D）ときの極限：視線が道路に平行（観測者の速度は視線方向の成分）
    const fa = p.f0 * (p.V - (-p.vox)) / (p.V - p.vs), fr = p.f0 * (p.V - p.vox) / (p.V + p.vs);
    return { fApproach: fa, fRecede: fr, delay: p.D / p.V, shift: p.vs * p.D / p.V };
  },
  validity(p) { const a = applicable(p); return ['静止した空気（風なし）の中の音の、古典的なドップラー効果のモデルです。振動数は速度の視線方向の成分だけで決まります。', ...(a.ok ? [] : [a.reason])]; },
  // 波面（表示用に間引く）：受け取る時刻 tr に見えている、t_e = tr − k·step の波面（中心 S(t_e)、半径 V(tr − t_e)）
  fronts(p, tr, step, count) { const { src } = scene(p); const out = []; for (let k = 1; k <= count; k++) { const te = tr - k * step; out.push({ te, c: pos(src, te), r: p.V * (tr - te) }); } return out; },
  scene,
};
