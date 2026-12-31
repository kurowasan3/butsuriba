// 図の型 field-motion：ホール効果の定常モデル（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-2）
//   場面 elm.hall の定常モデル steady(p) だけから描く。τ_m・τ_H・金属かどうか（過渡の近似の条件）は使わない
//   stage：'initial'（電流を流しはじめ。電場 0・ローレンツ力だけ）／'steady'（定常。電場による力とローレンツ力がつり合う）
//   図は模式図（板の形・矢印の長さは一定。値は data-value と説明の文に出す）
//   座標：x 右向き（電流の向きの正）、y 上向き（板の幅の向き。下の辺 y = 0、上の辺 y = w）、z 紙面の裏から表（B > 0 は ⊙）
//   検査：
//     - ローレンツ力 F_B = q v × B（向きを外積で計算し直す）、F_B ⟂ v、v_x の向き＝電流の向き × キャリアの符号
//     - 定常で F_B + F_E = 0（値と矢印）、E_y = v_x B、F_E = qE の向き
//     - キャリアが曲がって集まる面の電荷の符号＝キャリアの符号、反対の面は逆符号
//     - E は＋の面から−の面の向き、電位の高い面＝＋の面、V(w) − V(0) = −IB/(qnd) の符号と一致
//     - はじめ（initial）には電場・側面の電荷を描かない。磁場の記号（⊙・⊗）が B の符号と一致
//     - 描いた矢印が事実と一致（checkArrowsDrawn）
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close } from './check.js';
import { steady } from '../sim/models/electromagnetism/hall.js';
export const FILE_VERSION = '0.7.3';

const L = 0.9;   // 矢印の長さ（模式図）

export default {
  type: 'field-motion',
  sims: ['elm.hall'],
  render(scene, { stage = 'steady', values = false } = {}) {
    const p = scene.p;
    const S = steady(p);
    const sq = Math.sign(S.q), sB = Math.sign(p.B), sI = Math.sign(p.I);
    const W = 4.4, H = 2.2;   // 板（模式図）
    const fr = frame({ xmin: -1.5, xmax: W + 1.7, ymin: -0.95, ymax: H + 0.75 }, 480, 290);
    const G = new Fig(fr, { label: `ホール効果（${stage === 'initial' ? '流しはじめ' : '定常'}）：${sq < 0 ? '電子' : '正孔'}、電流 ${sI >= 0 ? '+x' : '−x'} 向き、磁場 ${sB >= 0 ? '紙面の裏から表（⊙）' : '紙面の表から裏（⊗）'}。${stage === 'steady' && S.high ? `電位が高いのは ${S.high === 'w' ? '上の面（y = w）' : '下の面（y = 0）'}` : ''}` });
    G.path([[0, 0], [W, 0], [W, H], [0, H]], 'fg-body fg-plate', { 'data-phys': 'plate' }, true);
    G.text([W + 0.08, H], 'y = w の面', 'fg-label fg-small', { dy: 4 });
    G.text([W + 0.08, 0], 'y = 0 の面', 'fg-label fg-small', { dy: 4 });
    // 磁場の記号
    const bsym = [];
    for (const bx of [0.4, 1.2, 3.15, 4.05]) for (const by of [0.45, 1.75]) bsym.push([bx, by]);
    if (sB !== 0) for (const c of bsym) {
      G.circle(c, 6, 'fg-bsym', { 'data-phys': 'Bsym', 'data-sign': sB });
      if (sB >= 0) G.circle(c, 1.8, 'fg-bdot');
      else { const X = fr.X(c[0]), Y = fr.Y(c[1]); G.raw(`<path class="fg-bx" d="M${X - 4} ${Y - 4} L${X + 4} ${Y + 4} M${X - 4} ${Y + 4} L${X + 4} ${Y - 4}"/>`); }
    }
    G.text([-1.45, H + 0.6], `B：${sB > 0 ? '⊙ 紙面の裏から表' : sB < 0 ? '⊗ 紙面の表から裏' : '0'}`, 'fg-label fg-small', { dy: 4 });
    // 電流（板の左）
    const arrows = [];
    const add = (a) => { arrows.push(a); G.arrow(a.from, a.vec, `fg-arrow fg-${a.kind}`, { phys: a.phys, kind: a.kind, value: a.value, label: a.label }); };
    if (sI !== 0) add({ phys: 'I', kind: 'current', from: sI > 0 ? [-1.45, H / 2] : [-0.35, H / 2], vec: [sI * 1.1, 0], value: p.I, label: 'I' });
    // キャリア（中央）
    const c = [W / 2 - 0.3, H / 2];
    G.circle(c, 9, 'fg-body fg-carrier', { 'data-phys': 'carrier', 'data-sign': sq });
    G.text(c, sq < 0 ? '−' : '+', 'fg-label', { anchor: 'middle', dy: 5 });
    const sv = Math.sign(S.vx), sFB = Math.sign(S.FB), sE = Math.sign(S.Ey);
    const r0 = 0.2;   // 矢印はキャリアの円の外から（符号の文字と重ねない）
    if (sv) add({ phys: 'v', kind: 'velocity', from: [c[0] + sv * r0, c[1]], vec: [sv * L, 0], value: S.vx, label: 'v' });
    if (sFB) add({ phys: 'FB', kind: 'force', from: [c[0], c[1] + sFB * r0], vec: [0, sFB * 0.5], value: S.FB, label: 'qvB' });
    const facts = { stage, q: S.q, vx: S.vx, B: p.B, I: p.I, n: p.n, w: p.w * 1e-3, d: p.d * 1e-3, FB: S.FB, FE: stage === 'steady' ? S.FE : 0, Ey: stage === 'steady' ? S.Ey : 0, V: stage === 'steady' ? S.V : 0, charges: null, high: null };
    if (stage === 'steady' && sFB) {
      add({ phys: 'FE', kind: 'force-e', from: [c[0], c[1] - sFB * r0], vec: [0, -sFB * 0.5], value: S.FE, label: 'qE' });
      // 側面の電荷：キャリアが集まる面にキャリアの符号
      const toTop = S.collect === 'w';
      const top = toTop ? sq : -sq, bottom = -top;
      facts.charges = { top, bottom };
      for (const [y, sg, name] of [[H - 0.16, top, 'qtop'], [0.16, bottom, 'qbottom']]) {
        G.raw(`<g data-phys="${name}" data-sign="${sg}">`);
        for (let k = 0; k < 9; k++) { const x = 0.25 + k * (W - 0.5) / 8; if (Math.abs(x - c[0]) > 0.4) G.text([x, y], sg > 0 ? '+' : '−', 'fg-charge', { anchor: 'middle', dy: 4 }); }   // 力の名前と重ならないよう、キャリアの真上・真下は空ける
        G.raw('</g>');
      }
      add({ phys: 'E', kind: 'field', from: [W - 0.75, sE > 0 ? 0.5 : H - 0.5], vec: [0, sE * (H - 1.25)], value: S.Ey, label: 'E' });
      facts.high = top > 0 ? 'w' : '0';
      G.text([W + 0.08, facts.high === 'w' ? H : 0], '電位が高い', 'fg-label fg-small fg-high', { dy: 20 });
      G.raw(`<g data-phys="high" data-face="${facts.high}"></g>`);
    }
    if (values) G.text([-1.45, -0.75], stage === 'steady'
      ? `v = ${num(Math.abs(S.vx))} m/s、E = ${num(Math.abs(S.Ey))} V/m、V_H = ${num(S.VH)} V（数値は例）`
      : `v = ${num(Math.abs(S.vx))} m/s、はじめ E = 0（数値は例）`, 'fg-label fg-small', { dy: 4 });
    return { f: fr, svg: G.svg(), facts: { ...facts, arrows, sym: { B: sB } } };
  },
  check(scene, out) {
    const errs = [];
    const F = out.facts, by = Object.fromEntries(F.arrows.map(a => [a.phys, a]));
    const sgn = (x) => (Math.abs(x) < 1e-300 ? 0 : Math.sign(x));
    // 速度：v_x = I/(q n w d)
    if (!close(F.vx, F.I / (F.q * F.n * F.w * F.d), 1e-9 * Math.abs(F.vx) + 1e-300)) errs.push('v_x が I/(qnwd) と違います');
    if (by.v && sgn(by.v.vec[0]) !== sgn(F.vx)) errs.push('キャリアの速度の矢印の向きが v_x の符号と違います');
    if (by.v && sgn(F.vx) !== sgn(F.I) * sgn(F.q)) errs.push('キャリアの速度の向きが「電流の向き × キャリアの符号」と違います');
    if (by.I && sgn(by.I.vec[0]) !== sgn(F.I)) errs.push('電流の矢印の向きが I の符号と違います');
    // ローレンツ力 q v × B（v = (v_x, 0, 0)、B = (0, 0, B)）：(v × B) = (0, −v_x B, 0)
    const fby = F.q * (-F.vx * F.B);
    if (!close(F.FB, fby, 1e-9 * Math.abs(fby) + 1e-300)) errs.push('ローレンツ力が q v × B と違います');
    if (by.FB) {
      if (Math.abs(by.FB.vec[0]) > 1e-12) errs.push('ローレンツ力が速度に垂直ではありません');
      if (sgn(by.FB.vec[1]) !== sgn(fby)) errs.push('ローレンツ力の矢印の向きが q v × B と逆です');
    }
    if (by.v && by.FB && Math.abs(by.v.vec[0] * by.FB.vec[0] + by.v.vec[1] * by.FB.vec[1]) > 1e-12) errs.push('ローレンツ力と速度が垂直ではありません');
    // 磁場の記号：B > 0 は ⊙（点）、B < 0 は ⊗（×）、B = 0 は描かない
    const want = sgn(F.B), drawnB = [...out.svg.matchAll(/data-phys="Bsym" data-sign="(-?\d)"/g)].map(m => +m[1]);
    const dots = (out.svg.match(/class="fg-bdot"/g) || []).length, xs = (out.svg.match(/class="fg-bx"/g) || []).length;
    if (sgn(F.sym.B) !== want || drawnB.some(s => s !== want) || (want !== 0 && !drawnB.length)
      || (want > 0 && (dots !== drawnB.length || xs)) || (want < 0 && (xs !== drawnB.length || dots)) || (want === 0 && (dots || xs))) errs.push('磁場の記号（⊙・⊗）が B の符号と違います');
    if (F.stage === 'initial') {
      if (by.E || by.FE || F.charges || /data-phys="q(top|bottom)"/.test(out.svg)) errs.push('流しはじめ（電場 0）に、電場・電場による力・側面の電荷が描かれています');
    } else if (sgn(fby) !== 0) {
      // 定常：つり合い
      if (!close(F.FE + F.FB, 0, 1e-9 * Math.abs(F.FB))) errs.push('定常なのに横向きの力がつり合っていません（F_E + F_B ≠ 0）');
      if (!close(F.Ey, F.vx * F.B, 1e-9 * Math.abs(F.Ey) + 1e-300)) errs.push('定常のホール電場が E_y = v_x B と違います');
      if (!close(F.FE, F.q * F.Ey, 1e-9 * Math.abs(F.FE) + 1e-300)) errs.push('電場による力が qE と違います');
      if (!by.FE || !by.E) errs.push('定常の図に電場、または電場による力がありません');
      else {
        if (!close(by.FE.vec[1], -by.FB.vec[1], 1e-12) || Math.abs(by.FE.vec[0]) > 1e-12) errs.push('電場による力の矢印が、ローレンツ力と同じ大きさ・逆向きになっていません');
        if (sgn(by.E.vec[1]) !== sgn(F.Ey) || Math.abs(by.E.vec[0]) > 1e-12) errs.push('電場の矢印の向きが E_y の符号と違います');
        if (sgn(by.FE.vec[1]) !== sgn(F.q) * sgn(by.E.vec[1])) errs.push('電場による力の向きが qE の向きと違います');
      }
      // 側面の電荷
      const ch = F.charges, dT = out.svg.match(/data-phys="qtop" data-sign="(-?\d)"/), dB = out.svg.match(/data-phys="qbottom" data-sign="(-?\d)"/);
      if (!ch || !dT || !dB) errs.push('定常の図に側面の電荷の符号がありません');
      else {
        if (+dT[1] !== ch.top || +dB[1] !== ch.bottom) errs.push('描いた側面の電荷の符号が事実と違います');
        if (ch.top !== -ch.bottom) errs.push('上の面と下の面の電荷が逆符号になっていません');
        const collect = sgn(fby) > 0 ? 'top' : 'bottom';
        if (ch[collect] !== sgn(F.q)) errs.push('キャリアが集まる面の電荷の符号が、キャリアの符号と違います');
        const plusFace = ch.top > 0 ? 'w' : '0';
        if (by.E && sgn(by.E.vec[1]) !== (plusFace === 'w' ? -1 : 1)) errs.push('電場が＋の面から−の面の向きになっていません');
        const hd = out.svg.match(/data-phys="high" data-face="(w|0)"/);
        if (!hd || hd[1] !== plusFace || F.high !== plusFace) errs.push('電位の高い面が＋の面と違います');
        const V = -F.I * F.B / (F.q * F.n * F.d);   // V(w) − V(0)
        if (!close(F.V, V, 1e-9 * Math.abs(V)) || (V > 0 ? 'w' : '0') !== plusFace) errs.push('電位の高い面が V(w) − V(0) = −IB/(qnd) の符号と合いません');
      }
    }
    checkArrowsDrawn(out, errs);
    return errs;
  },
};
