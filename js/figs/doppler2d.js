// 図の型 doppler2d：道路から離れた観測者のドップラー効果（ある瞬間の配置）（v0.7.3・Phase 2-4 第2段階。設計 §3-7）
//   場面 wave.doppler2d のモデルの emission()（受け取る時刻 → 音を出した時刻・位置・視線の向き）だけから描く
//   描くもの：道路、音源のいまの位置と、いま聞こえる音を出したときの位置、視線（出した位置 → 観測者）、
//             そのときの音源の速度と、その視線方向の成分・垂直な成分、観測者、波面（表示用に間引く。観測者を通る波面は強調）
//   検査：
//     - 観測者を通る波面：中心＝音を出した位置、半径 V(t_r − t_e) が観測者までの距離に等しい
//     - 各波面の中心が道路上の、その時刻の音源の位置、半径 V(t_r − t_e) > 0。間引きの間隔は周期の整数倍で、図にそう書く
//     - 速度の分解：視線方向の成分＋垂直な成分＝速度、成分の向き
//     - 振動数 f = f₀(V − u_o·n)/(V − u_s·n)（視線方向の成分だけ）。近づく（u_s·n > 0）なら f > f₀、遠ざかるなら f < f₀（観測者が静止のとき）
//     - いまの音源の位置＝出した位置＋速度×(t_r − t_e)
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close } from './check.js';
export const FILE_VERSION = '0.7.3';
let clipSeq = 0;

export default {
  type: 'doppler2d',
  sims: ['wave.doppler2d'],
  render(scene, { fronts: nFronts = 4 } = {}) {
    const p = scene.p, model = scene.model;
    const ap = model.applicable(p);
    if (!ap.ok) throw new Error(ap.reason);
    const st = scene.state(scene.t), tr = st.tr;
    const { src, obs } = model.scene(p);
    const e = model.emission(src, obs, p.V, tr);
    if (!e) throw new Error('観測者と音源が同じ位置の瞬間は、視線の向きが決まりません');
    const S = [src.r0[0] + src.u[0] * tr, src.r0[1] + src.u[1] * tr];
    const xs = [e.Se[0], S[0], e.O[0]], ys = [0, e.O[1]];
    const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.abs(e.O[1]), 10);
    const B = { xmin: Math.min(...xs) - 0.45 * span, xmax: Math.max(...xs) + 0.45 * span, ymin: -0.5 * span, ymax: Math.max(...ys) + 0.45 * span };
    const fr = frame(B, 480, 320);
    // 波面の間引き：画面で span/4 ほどの間隔になる、周期の整数倍
    const k = Math.max(1, Math.round((span / 4) / p.V * p.f0)), step = k / p.f0;
    const list = [];
    for (let j = -nFronts; j <= nFronts; j++) { const te = e.te + j * step; if (te < tr && list.length < 2 * nFronts) list.push({ te, c: [src.r0[0] + src.u[0] * te, 0], r: p.V * (tr - te), obs: j === 0 }); }
    const G = new Fig(fr, { label: `道路から ${num(p.D)} m 離れた観測者。いま聞こえる音は、音源が x = ${num(e.Se[0])} m にいたときに出した音。速度の視線方向の成分 ${num(e.us)} m/s、聞こえる振動数 ${num(p.f0 * e.ratio)} Hz` });
    // 波面と道路は図の枠の中だけに描く（大きな円が解説の文に重ならないように。id は図ごとに変える）
    const clip = `dp2clip${++clipSeq}`;
    G.raw(`<defs><clipPath id="${clip}"><rect x="0" y="0" width="${fr.W}" height="${fr.H}"/></clipPath></defs><g clip-path="url(#${clip})">`);
    for (const w of list) G.circle(w.c, w.r * fr.kx, w.obs ? 'fg-front fg-front-obs' : 'fg-front', { 'data-phys': w.obs ? 'front-obs' : 'front', 'data-te': w.te, 'data-r': w.r });
    G.line([B.xmin - span, 0], [B.xmax + span, 0], 'fg-ground fg-road', { 'data-phys': 'road' });
    G.text([B.xmax, 0], '道路', 'fg-label fg-small fg-halo', { anchor: 'end', dx: -4, dy: -5 });
    G.raw('</g>');
    G.line(e.Se, e.O, 'fg-ref', { 'data-phys': 'sight' });
    G.circle(e.Se, 4, 'fg-point', { 'data-phys': 'emitted' });
    G.text(e.Se, '音を出した位置', 'fg-label fg-small fg-halo', { anchor: 'end', dx: -6, dy: 22 });
    G.circle(S, 6, 'fg-body', { 'data-phys': 'source' });
    G.text(S, 'いまの音源', 'fg-label fg-small fg-halo', { anchor: 'start', dx: 8, dy: 22 });
    G.circle(e.O, 6, 'fg-body fg-observer', { 'data-phys': 'observer' });
    G.text(e.O, '観測者', 'fg-label fg-small fg-halo', { dx: 9, dy: 4 });
    const L = 0.3 * span / Math.max(norm2(src.u), 1e-9);   // 速度の矢印（模式の長さ。成分の比は正しい）
    const u = src.u, n = e.n, ur = Math.abs(e.us) < 1e-9 * norm2(src.u) ? 0 : e.us, perp = [u[0] - ur * n[0], u[1] - ur * n[1]];
    const arrows = [
      { phys: 'us', kind: 'velocity', from: e.Se, vec: [u[0] * L, u[1] * L], value: norm2(u), label: 'v' },
      { phys: 'ur', kind: 'comp', from: e.Se, vec: [ur * n[0] * L, ur * n[1] * L], value: ur, label: 'v cosθ' },
      { phys: 'up', kind: 'comp', from: e.Se, vec: [perp[0] * L, perp[1] * L], value: norm2(perp), label: '' },
    ];
    for (const a of arrows) if (norm2(a.vec) > 1e-12) G.arrow(a.from, a.vec, `fg-arrow fg-${a.kind}`, { phys: a.phys, kind: a.kind, value: a.value, label: a.label });
    G.text([B.xmin, B.ymax], `波面は ${k} 周期に1つだけ表示（間引き）`, 'fg-label fg-small fg-halo', { dy: 16, dx: 4 });
    G.text([B.xmin, B.ymax], '太い円：いま届いた波面', 'fg-label fg-small fg-halo', { dy: 32, dx: 4 });
    G.text([B.xmin, B.ymin], `視線方向 ${num(ur)} m/s → f = ${num(p.f0 * e.ratio)} Hz`, 'fg-label fg-small fg-halo', { dy: -8, dx: 4 });
    return { f: fr, svg: G.svg(), facts: { tr, te: e.te, Se: e.Se, S, O: e.O, n, u, uo: obs.u, V: p.V, f0: p.f0, f: p.f0 * e.ratio, fronts: list, k, step, arrows: arrows.filter(a => norm2(a.vec) > 1e-12) } };
  },
  check(scene, out) {
    const errs = [], F = out.facts, tol = 1e-9;
    const R = [F.O[0] - F.Se[0], F.O[1] - F.Se[1]], r = norm2(R), n = [R[0] / r, R[1] / r];
    if (!close(n[0], F.n[0], tol) || !close(n[1], F.n[1], tol)) errs.push('視線の向きが、音を出した位置から観測者への向きと違います');
    if (!close(r, F.V * (F.tr - F.te), 1e-9 * r)) errs.push('音を出してから届くまでの時間 × 音速 が、出した位置から観測者までの距離と違います');
    const ob = F.fronts.filter(w => w.obs);
    if (ob.length !== 1 || !close(ob[0].r, r, 1e-9 * r) || !close(ob[0].c[0], F.Se[0], 1e-9 * Math.max(1, Math.abs(F.Se[0])))) errs.push('観測者を通る波面が、音を出した位置を中心に観測者までの半径になっていません');
    for (const w of F.fronts) {
      if (!(w.r > 0) || !close(w.r, F.V * (F.tr - w.te), 1e-9 * w.r) || w.c[1] !== 0 || !close(w.c[0], F.u[0] * w.te, 1e-9 * Math.max(1, Math.abs(w.c[0])))) { errs.push('波面の中心・半径が、出した時刻の音源の位置・V(t_r − t_e) と違います'); break; }
      const kk = (w.te - ob[0]?.te) * F.f0;
      if (ob[0] && Math.abs(kk - Math.round(kk)) > 1e-6) { errs.push('間引いた波面の間隔が周期の整数倍ではありません'); break; }
    }
    if (!new RegExp(`波面は ${F.k} 周期に1つだけ表示`).test(out.svg)) errs.push('波面を間引いたことが図に書かれていません');
    const by = Object.fromEntries(F.arrows.map(a => [a.phys, a]));
    const ur = F.u[0] * n[0] + F.u[1] * n[1];
    if (by.us && by.ur && by.up && (!close(by.ur.vec[0] + by.up.vec[0], by.us.vec[0], 1e-9 * norm2(by.us.vec)) || !close(by.ur.vec[1] + by.up.vec[1], by.us.vec[1], 1e-9 * norm2(by.us.vec)))) errs.push('視線方向の成分と垂直な成分の和が、音源の速度になっていません');
    if (by.ur && (Math.abs(by.ur.vec[0] * n[1] - by.ur.vec[1] * n[0]) > 1e-9 * norm2(by.ur.vec) || Math.sign(by.ur.vec[0] * n[0] + by.ur.vec[1] * n[1]) !== Math.sign(ur))) errs.push('視線方向の成分の矢印が、視線に平行でないか向きが違います');
    if (by.up && Math.abs(by.up.vec[0] * n[0] + by.up.vec[1] * n[1]) > 1e-9 * norm2(by.up.vec)) errs.push('垂直な成分の矢印が視線に垂直ではありません');
    const f = F.f0 * (F.V - (F.uo[0] * n[0] + F.uo[1] * n[1])) / (F.V - ur);
    if (!close(F.f, f, 1e-9 * f)) errs.push(`振動数 ${F.f} が f₀(V − u_o·n)/(V − u_s·n) = ${f} と違います`);
    if (F.uo[0] === 0 && F.uo[1] === 0 && Math.abs(ur) > 1e-9 && Math.sign(F.f - F.f0) !== Math.sign(ur)) errs.push('近づく（視線方向の成分 > 0）なら高く、遠ざかるなら低く聞こえる、になっていません');
    if (!close(F.S[0], F.Se[0] + F.u[0] * (F.tr - F.te), 1e-9 * Math.max(1, Math.abs(F.S[0])))) errs.push('いまの音源の位置が、出した位置＋速度×経過時間 と違います');
    checkArrowsDrawn(out, errs);
    return errs;
  },
};
function norm2(v) { return Math.hypot(v[0], v[1]); }
