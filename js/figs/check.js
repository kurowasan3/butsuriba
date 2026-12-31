// 物理図の検査の共通部品（v0.7.2・Phase 2-3）
//   1. 描いた矢印（SVG の data-phys）が、図の事実（facts）と同じ位置・向き・長さか：図の描き方の誤りを見つける
//   2. 矢印の向きと値の符号・長さと値の比例
//   各図の型の check は、これに加えて物理の関係（つり合い・運動方程式・キルヒホッフ・レンズの式・状態方程式など）を確かめる
import { drawnArrows } from './svg.js';
export const FILE_VERSION = '0.7.2';

export const close = (a, b, tol) => Math.abs(a - b) <= tol;
export const rel = (a, b, r = 1e-6, abs = 1e-12) => Math.abs(a - b) <= Math.max(abs, r * Math.max(Math.abs(a), Math.abs(b)));

// facts.arrows：[{ phys, kind, from: [x, y], vec: [x, y], value, scale }]（世界座標）
export function checkArrowsDrawn(out, errs) {
  const drawn = drawnArrows(out.svg), f = out.f;
  for (const a of out.facts.arrows || []) {
    const d = drawn.find(x => x.phys === a.phys);
    if (!d) { errs.push(`矢印 ${a.phys} が図にありません`); continue; }
    const x1 = f.X(a.from[0]), y1 = f.Y(a.from[1]), x2 = f.X(a.from[0] + a.vec[0]), y2 = f.Y(a.from[1] + a.vec[1]);
    if (Math.hypot(d.x1 - x1, d.y1 - y1) > 0.8 || Math.hypot(d.x2 - x2, d.y2 - y2) > 0.8) errs.push(`矢印 ${a.phys} の描いた位置が図の事実と違います`);
    if ((a.kind || null) !== (d.kind || null)) errs.push(`矢印 ${a.phys} の種類 ${d.kind} が ${a.kind} と違います`);
  }
  for (const d of drawn) if (d.phys && !(out.facts.arrows || []).some(a => a.phys === d.phys)) errs.push(`図に事実の無い矢印 ${d.phys} があります`);
}

// 1次元（x 方向）の矢印：向きが値の符号と同じ、長さが |値| × 縮尺
export function checkArrow1D(a, errs, axis = [1, 0]) {
  const along = a.vec[0] * axis[0] + a.vec[1] * axis[1], perp = a.vec[0] * axis[1] - a.vec[1] * axis[0];
  if (Math.abs(perp) > 1e-9) errs.push(`矢印 ${a.phys} が軸の向きからずれています`);
  if (Math.abs(a.value) > 1e-12 && Math.sign(along) !== Math.sign(a.value)) errs.push(`矢印 ${a.phys} の向きが値 ${a.value} の符号と逆です`);
  if (a.scale != null && !close(Math.abs(along), Math.abs(a.value) * a.scale, 1e-9 + 1e-6 * Math.abs(along))) errs.push(`矢印 ${a.phys} の長さが値に比例していません`);
}

// 2次元の力：長さ＝大きさ × 縮尺
export function checkMagnitude(a, errs) {
  if (a.scale != null && !close(Math.hypot(...a.vec), Math.abs(a.value) * a.scale, 1e-9 + 1e-6 * Math.hypot(...a.vec))) errs.push(`矢印 ${a.phys} の長さが大きさ ${a.value} に比例していません`);
}

// 点と直線（p0 → p1 を通る）の距離
export function distToLine(p, p0, p1) {
  const dx = p1[0] - p0[0], dy = p1[1] - p0[1], L = Math.hypot(dx, dy);
  return Math.abs((p[0] - p0[0]) * dy - (p[1] - p0[1]) * dx) / (L || 1);
}
