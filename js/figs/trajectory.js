// 図の型 trajectory：放物運動の軌道と、時刻 t の速度・成分（v0.7.3・Phase 2-4 第2段階）
//   場面 mech.projectile（p = { v0, theta [rad], h0, g }）の解析解 model.at(p, t) から描く
//   描くもの：地面・軌道・一定の時間間隔の位置（点）・時刻 t の速度ベクトル v と成分 vx（水平）・vy（鉛直）・最高点・落下点
//   検査：
//     - 各点で vx が一定（v0 cos θ）、vy = v0 sin θ − g t、位置が x = v0 cos θ t・y = h0 + v0 sin θ t − g t²/2
//     - 速度ベクトルが軌道の接線（軌道の点の中心差分。軌道は2次式なので中心差分は厳密に接線）
//     - 成分の和＝速度、成分の向き（水平・鉛直）と符号
//     - 最高点で vy = 0、最高点が軌道の最も高い点
//     - 最高点の前後で同じ時間だけ離れた2点の速さが等しい（対称）
//     - 落下点の位置＝モデルの到達距離（measures().range）、高さ 0
//     - 描いた矢印が事実と一致（checkArrowsDrawn）
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, checkMagnitude, close } from './check.js';
export const FILE_VERSION = '0.7.3';

const N_PATH = 120;

export default {
  type: 'trajectory',
  sims: ['mech.projectile'],
  // marks：時間を何等分して点を打つか（0 で点なし）。show：描く矢印
  render(scene, { marks = 6, show = ['v', 'vx', 'vy'] } = {}) {
    const p = scene.p, model = scene.model;
    const T = model.endTime(p);
    const t = Math.min(Math.max(scene.t, 0), T);
    const at = (s) => model.at(p, s);
    // 軌道：一様な時刻の点に、選んだ時刻とその前後（中心差分のため）を加える
    const dt = T > 0 ? T / N_PATH : 0;
    const times = new Set();
    for (let i = 0; i <= N_PATH; i++) times.add(i * dt);
    if (T > 0) for (const s of [t - dt / 4, t, t + dt / 4]) if (s >= 0 && s <= T) times.add(s);
    const path = [...times].sort((a, b) => a - b).map(at);
    const st = at(t);
    const vx0 = p.v0 * Math.cos(p.theta), vy0 = p.v0 * Math.sin(p.theta);
    const tApex = vy0 > 0 ? vy0 / p.g : null;
    const apex = tApex != null && tApex <= T ? at(tApex) : null;
    const land = at(T);
    // 図の範囲（鉛直投げ上げ・投げ下ろしでも幅が 0 にならないようにする）
    const xs = path.map(q => q.x), ys = path.map(q => q.y);
    let xmin = Math.min(0, ...xs), xmax = Math.max(...xs), ymax = Math.max(...ys, p.h0);
    const span = Math.max(xmax - xmin, ymax, 1e-3);
    if (xmax - xmin < span * 0.4) { const c = (xmax + xmin) / 2; xmin = c - span * 0.2; xmax = c + span * 0.2; }
    const L = span * 0.22;   // 速さ v0 のときの矢印の長さ
    const vmax = Math.max(...path.map(q => q.v), 1e-9);
    const sc = L / vmax;
    const bx0 = xmin - span * 0.12, bx1 = xmax + span * 0.15, by0 = -span * 0.16, by1 = ymax + span * 0.2;
    // 縦と横は同じ縮尺（軌道の形を正しく見せる）。低い軌道では図の高さを縮めて、余白を作らない
    const H = Math.round(Math.min(340, Math.max(190, 56 + 424 * (by1 - by0) / (bx1 - bx0))));
    const fr = frame({ xmin: bx0, xmax: bx1, ymin: by0, ymax: by1 }, 480, H);
    const G = new Fig(fr, { label: `放物運動の軌道：初速 ${num(p.v0)} m/s・角 ${num(p.theta * 180 / Math.PI)}°。時刻 ${num(t)} s の速度 (${num(st.vx)}, ${num(st.vy)}) m/s。到達距離 ${num(land.x)} m` });
    G.line([xmin - span * 0.1, 0], [xmax + span * 0.12, 0], 'fg-ground', { 'data-phys': 'ground' });
    if (p.h0 > 0) G.line([0, 0], [0, p.h0], 'fg-ref', { 'data-phys': 'h0' });
    G.path(path.map(q => [q.x, q.y]), 'fg-process', { 'data-phys': 'trajectory' });
    // 一定の時間間隔の位置
    const markPts = [];
    if (marks > 0 && T > 0) for (let k = 0; k <= marks; k++) { const q = at(T * k / marks); markPts.push(q); G.circle([q.x, q.y], 2.8, 'fg-point', { 'data-phys': `mark${k}`, 'data-t': q.t }); }
    if (marks > 0 && T > 0) G.text([bx0, by1], `点は ${num(T / marks)} s ごとの位置`, 'fg-label fg-small', { dy: 12 });
    if (apex) {
      G.line([apex.x, 0], [apex.x, apex.y], 'fg-ref', { 'data-phys': 'apex-line' });
      G.text([apex.x, 0], '最高点（vy = 0）', 'fg-label fg-small', { anchor: 'middle', dy: 15 });
    }
    G.circle([land.x, land.y], 3.5, 'fg-state', { 'data-phys': 'landing', 'data-x': land.x });
    G.text([land.x, 0], `落下点 x = ${num(land.x)} m`, 'fg-label fg-small', { anchor: 'end', dy: apex ? 30 : 15 });   // 最高点の名前（地面のすぐ下）と重ならないよう、最高点があるときは2行目
    // 時刻 t の物体と速度
    G.circle([st.x, st.y], 5, 'fg-body', { 'data-phys': 'body' });
    const arrows = [
      { phys: 'v', kind: 'velocity', from: [st.x, st.y], vec: [st.vx * sc, st.vy * sc], value: st.v, scale: sc, label: 'v' },
      { phys: 'vx', kind: 'comp', from: [st.x, st.y], vec: [st.vx * sc, 0], value: st.vx, scale: sc, label: 'vx', axis: [1, 0] },
      { phys: 'vy', kind: 'comp', from: [st.x, st.y], vec: [0, st.vy * sc], value: st.vy, scale: sc, label: 'vy', axis: [0, 1] },
    ];
    for (const a of arrows) if (show.includes(a.phys)) G.arrow(a.from, a.vec, `fg-arrow fg-${a.kind}`, { phys: a.phys, kind: a.kind, value: a.value, label: a.label });
    return { f: fr, svg: G.svg(), facts: { arrows: arrows.filter(a => show.includes(a.phys)), all: arrows, state: st, path, marks: markPts, apex, landing: land, T, p: { ...p }, range: scene.measures().range } };
  },
  check(scene, out) {
    const errs = [];
    const { all, state: st, path, marks, apex, landing, T, p, range } = out.facts;
    const vx0 = p.v0 * Math.cos(p.theta), vy0 = p.v0 * Math.sin(p.theta);
    const tolV = 1e-9 * Math.max(1, p.v0), tolX = 1e-9 * Math.max(1, p.v0 * T + p.h0);
    // 運動の式
    for (const q of [...path, ...marks, st]) {
      if (!close(q.vx, vx0, tolV)) { errs.push(`t = ${num(q.t)} の vx = ${q.vx} が一定値 v0 cos θ = ${vx0} と違います`); break; }
      if (!close(q.vy, vy0 - p.g * q.t, tolV)) { errs.push(`t = ${num(q.t)} の vy = ${q.vy} が v0 sin θ − g t と違います`); break; }
      if (!close(q.x, vx0 * q.t, tolX) || !close(q.y, p.h0 + vy0 * q.t - 0.5 * p.g * q.t * q.t, tolX)) { errs.push(`t = ${num(q.t)} の位置が運動の式と違います`); break; }
    }
    // 速度が接線：選んだ時刻の前後の軌道の点の中心差分
    if (T > 0 && st.v > 1e-9) {
      const i = path.findIndex(q => Math.abs(q.t - st.t) < 1e-12);
      const a = path[i - 1], b = path[i + 1];
      if (i < 0) errs.push('選んだ時刻の点が軌道にありません');
      else if (a && b && close(st.t - a.t, b.t - st.t, 1e-12 * Math.max(1, T))) {
        const dx = (b.x - a.x) / (b.t - a.t), dy = (b.y - a.y) / (b.t - a.t);
        if (!close(dx, st.vx, 1e-6 * Math.max(1, st.v)) || !close(dy, st.vy, 1e-6 * Math.max(1, st.v))) errs.push('速度が軌道の接線になっていません（軌道の差分と違います）');
      }
      const v = all.find(x => x.phys === 'v');
      const s = Math.hypot(...v.vec);
      if (s > 1e-12) {
        const ang = Math.abs(v.vec[0] * st.vy - v.vec[1] * st.vx) / (s * st.v);
        if (ang > 1e-6) errs.push('速度の矢印の向きが、その時刻の速度（軌道の接線）と違います');
        if (v.vec[0] * st.vx + v.vec[1] * st.vy < 0) errs.push('速度の矢印が運動の向きと逆です');
      }
    }
    // 成分
    const by = Object.fromEntries(all.map(a => [a.phys, a]));
    for (const a of all) checkMagnitude(a, errs);
    if (by.vx.vec[1] !== 0 || (Math.abs(by.vx.value) > 1e-12 && Math.sign(by.vx.vec[0]) !== Math.sign(by.vx.value))) errs.push('vx の矢印が水平でないか、向きが vx の符号と違います');
    if (by.vy.vec[0] !== 0 || (Math.abs(by.vy.value) > 1e-12 && Math.sign(by.vy.vec[1]) !== Math.sign(by.vy.value))) errs.push('vy の矢印が鉛直でないか、向きが vy の符号と違います');
    if (!close(by.vx.vec[0] + by.vy.vec[0], by.v.vec[0], 1e-9 * Math.max(1, Math.abs(by.v.vec[0]))) || !close(by.vx.vec[1] + by.vy.vec[1], by.v.vec[1], 1e-9 * Math.max(1, Math.abs(by.v.vec[1])))) errs.push('成分の和が速度になっていません');
    for (const a of [by.vx, by.vy]) if (a.from[0] !== by.v.from[0] || a.from[1] !== by.v.from[1]) errs.push(`${a.phys} の矢印が物体の位置から始まっていません`);
    // 最高点
    if (vy0 > 0 && vy0 / p.g <= T) {
      if (!apex) errs.push('最高点がありません');
      else {
        if (!close(apex.vy, 0, tolV)) errs.push(`最高点で vy = ${apex.vy} が 0 ではありません`);
        const ymax = Math.max(...path.map(q => q.y));
        if (apex.y < ymax - tolX) errs.push('最高点が軌道の最も高い点ではありません');
      }
      // 対称：最高点の前後で同じ時間だけ離れた2点の速さが等しい
      const ta = vy0 / p.g;
      for (const s of [0.1, 0.37, 0.8].map(k => k * Math.min(ta, T - ta))) {
        const q1 = scene.model.at(p, ta - s), q2 = scene.model.at(p, ta + s);
        if (!close(q1.y, q2.y, tolX) || !close(q1.v, q2.v, tolV)) { errs.push('最高点の前後で、同じ高さの速さが等しくありません'); break; }
      }
    } else if (apex) errs.push('最高点の無い運動（下向き・水平の投射）に最高点が描かれています');
    // 落下点
    if (!close(landing.x, range, tolX) || !close(landing.y, 0, tolX)) errs.push(`落下点 (${landing.x}, ${landing.y}) がモデルの到達距離 ${range} と違います`);
    for (const m of marks) if (m.t < -1e-12 || m.t > T + 1e-12) errs.push('時間間隔の点が運動の範囲の外にあります');
    for (let k = 1; k < marks.length; k++) if (!close(marks[k].t - marks[k - 1].t, marks[1].t - marks[0].t, 1e-9 * Math.max(1, T))) { errs.push('点の時間間隔が一定ではありません'); break; }
    checkArrowsDrawn(out, errs);
    return errs;
  },
};
