// 図の型 fbd：あらい斜面上の物体にはたらく力（v0.7.2・Phase 2-3）
//   場面 mech.incline（p = { theta, mu, muk, m, g }）の時刻 t の状態（N・f・a・s）から描く
//   力の種類を区別する：重力（場の力・重心にはたらく）・垂直抗力と摩擦力（接触力・接する面にはたらく）。分力は点線（data-kind="component"）
//   検査：斜面に沿った力の和 = ma、垂直な力の和 = 0、垂直抗力 ⟂ 面、摩擦力 ∥ 面で運動（静止なら滑ろうとする向き）と逆、
//         作用点（重力は重心・接触力は接する面の上）、長さ∝大きさ、静止なら f ≤ μN・滑っていれば f = μ'N
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, checkMagnitude, close, rel } from './check.js';
import { LENGTH } from '../sim/models/mechanics/incline.js';
export const FILE_VERSION = '0.7.2';

export default {
  type: 'fbd',
  sims: ['mech.incline'],
  render(scene, { components = false } = {}) {
    const { theta, m, g: gg, mu, muk } = scene.p, st = scene.state();
    const H = LENGTH * Math.sin(theta), Wd = LENGTH * Math.cos(theta);
    const u = [Math.cos(theta), -Math.sin(theta)], n = [Math.sin(theta), Math.cos(theta)];   // 斜面に沿って下向き・面の外向きの法線
    const bw = 0.55, bh = 0.38, d = 0.6 + Math.min(st.s, LENGTH - 1.2);                     // 物体の中心の、上端からの距離
    const top = [0, H], c0 = [top[0] + u[0] * d, top[1] + u[1] * d];                         // 接する面の中心
    const com = [c0[0] + n[0] * bh / 2, c0[1] + n[1] * bh / 2];
    const f = frame({ xmin: -0.8, xmax: Wd + 0.6, ymin: -0.4, ymax: H + 1.6 }, 480, 320);
    const label = `斜面（傾き ${num(theta * 180 / Math.PI)}°）上の物体にはたらく力：重力 ${num(m * gg)} N、垂直抗力 ${num(st.N)} N、摩擦力 ${num(st.f)} N${st.sliding ? '（滑っている）' : '（静止）'}`;
    const G = new Fig(f, { label });
    G.path([[0, 0], [Wd, 0], [0, H]], 'fg-ground', { 'data-phys': 'incline' }, true);
    const corner = (s, t) => [c0[0] + u[0] * s + n[0] * t, c0[1] + u[1] * s + n[1] * t];
    G.path([corner(-bw / 2, 0), corner(bw / 2, 0), corner(bw / 2, bh), corner(-bw / 2, bh)], 'fg-body', { 'data-phys': 'body' }, true);
    const sc = 1.2 / (m * gg);   // 重力の矢印を 1.2 m に
    const arrows = [];
    const add = (phys, kind, from, dir, value, lab, cls) => {
      const a = { phys, kind, from, vec: [dir[0] * value * sc, dir[1] * value * sc], value, scale: sc, dir };
      arrows.push(a);
      G.arrow(a.from, a.vec, cls, { phys, kind, value, label: lab });
    };
    add('W', 'gravity', com, [0, -1], m * gg, 'mg', 'fg-arrow fg-force');
    add('N', 'normal', c0, n, st.N, 'N', 'fg-arrow fg-force');
    // 摩擦力は面に沿って上向き（滑り下りる・滑り下りようとするのを妨げる）
    if (st.f > 1e-12) add('f', 'friction', [c0[0] - u[0] * bw * 0.25, c0[1] - u[1] * bw * 0.25], [-u[0], -u[1]], st.f, st.sliding ? "μ'N" : 'f', 'fg-arrow fg-force');
    if (components) {
      add('W_par', 'component', com, u, m * gg * Math.sin(theta), 'mg sinθ', 'fg-arrow fg-comp');
      add('W_perp', 'component', com, [-n[0], -n[1]], m * gg * Math.cos(theta), 'mg cosθ', 'fg-arrow fg-comp');
    }
    G.text([Wd * 0.8, 0], 'θ', 'fg-label fg-sym', { dx: -18, dy: -6 });
    return { f, svg: G.svg(), facts: { arrows, state: st, theta, m, g: gg, mu, muk, u, n, surface: [top, [Wd, 0]], com } };
  },
  check(scene, out) {
    const errs = [];
    const { arrows, state: st, theta, m, g, mu, muk, u, n, surface, com } = out.facts;
    const forces = arrows.filter(a => a.kind !== 'component');
    const sum = forces.reduce((s, a) => [s[0] + a.dir[0] * a.value, s[1] + a.dir[1] * a.value], [0, 0]);
    const along = sum[0] * u[0] + sum[1] * u[1], perp = sum[0] * n[0] + sum[1] * n[1];
    const tol = 1e-6 * m * g;
    if (!close(along, m * st.a, tol)) errs.push(`斜面に沿った力の和 ${along} が ma = ${m * st.a} と違います`);
    if (!close(perp, 0, tol)) errs.push(`斜面に垂直な力の和 ${perp} が 0 ではありません`);
    const by = Object.fromEntries(arrows.map(a => [a.phys, a]));
    if (!by.W || by.W.kind !== 'gravity') errs.push('重力がありません');
    else if (Math.hypot(by.W.from[0] - com[0], by.W.from[1] - com[1]) > 1e-9) errs.push('重力の作用点が重心にありません');
    const onSurface = (p) => { const [a, b] = surface, dx = b[0] - a[0], dy = b[1] - a[1]; return Math.abs((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / Math.hypot(dx, dy) < 1e-9; };
    for (const a of forces) if (['normal', 'friction'].includes(a.kind) && !onSurface(a.from)) errs.push(`接触力 ${a.phys} の作用点が接する面の上にありません`);
    if (by.N && Math.abs(by.N.dir[0] * u[0] + by.N.dir[1] * u[1]) > 1e-9) errs.push('垂直抗力が面に垂直ではありません');
    if (by.f) {
      if (Math.abs(by.f.dir[0] * n[0] + by.f.dir[1] * n[1]) > 1e-9) errs.push('摩擦力が面に平行ではありません');
      // 運動（静止なら重力の斜面方向の成分＝滑ろうとする向き）と逆
      const motion = st.sliding ? Math.sign(st.v || 1) : Math.sign(Math.sin(theta));
      if (Math.sign(by.f.dir[0] * u[0] + by.f.dir[1] * u[1]) !== -motion) errs.push('摩擦力の向きが、運動（滑ろうとする向き）と逆になっていません');
      if (st.sliding && !rel(by.f.value, muk * st.N, 1e-9)) errs.push(`滑っているのに摩擦力 ${by.f.value} が μ'N = ${muk * st.N} と違います`);
      if (!st.sliding && by.f.value > mu * st.N * (1 + 1e-9)) errs.push(`静止しているのに摩擦力 ${by.f.value} が最大摩擦力 μN = ${mu * st.N} を超えています`);
    }
    for (const a of arrows) checkMagnitude(a, errs);
    checkArrowsDrawn(out, errs);
    return errs;
  },
};
