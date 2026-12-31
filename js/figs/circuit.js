// 図の型 circuit：コンデンサーの充電・放電（RC 回路）（v0.7.2・Phase 2-3）
//   場面 elm.rc（p = { E [V], R [kΩ], C [μF], mode：1 充電・0 放電 }）の時刻 t の電流・電圧・電荷から描く
//   回路はネットリスト（素子・つなぐ点・極性）として持ち、図はそこから描く。切りかえスイッチ S：a（電池あり）・b（電池を外して放電）
//   電流の正の向き＝時計回り（電池の＋極 → 抵抗 → コンデンサーの上の極板）
//   検査：キルヒホッフの第2法則（今つながっている閉回路で電位の上がり下がりの和が 0）、
//         電流の矢印の向き＝電流の符号、極板の電荷の符号（充電中は電流が流れこむ上の極板が＋）、q = C·Vc、極性の記号が図と事実で一致
import { Fig, frame, num } from './svg.js';
import { checkArrowsDrawn, close } from './check.js';
export const FILE_VERSION = '0.7.2';

export default {
  type: 'circuit',
  sims: ['elm.rc'],
  render(scene) {
    const p = scene.p, st = scene.state(), charge = p.mode >= 0.5;
    const fr = frame({ xmin: -0.9, xmax: 4.9, ymin: -0.5, ymax: 3.7 }, 480, 330);
    const G = new Fig(fr, { label: `RC 回路の${charge ? '充電' : '放電'}（時刻 ${num(st.t)} s）：電流 ${num(st.I)} mA、抵抗の電圧 ${num(st.VR)} V、コンデンサーの電圧 ${num(st.Vc)} V、電荷 ${num(st.q)} μC` });
    // ネットリスト：点 D（左下・電位の基準）、A（電池の＋極）、Bp（S の a 側）、Bb（S の b 側）、B（S の共通端子）、C（抵抗とコンデンサーの間）
    const net = {
      battery: { from: 'D', to: 'A', E: p.E, plus: 'A', active: charge },
      bypass: { from: 'D', to: 'Bb', active: !charge },
      switch: { common: 'B', pos: charge ? 'a' : 'b' },
      resistor: { from: 'B', to: 'C', R: p.R },
      capacitor: { top: 'C', bottom: 'D', C: p.C, q: st.q },
      current: { I: st.I, positive: 'B→C' },   // 時計回りが正
    };
    // 配線
    G.line([0, 0], [4, 0], 'fg-wire'); G.line([0, 0], [0, 1.2], 'fg-wire'); G.line([0, 1.8], [0, 3], 'fg-wire');
    G.line([0, 3], [0.7, 3], 'fg-wire'); G.line([1.0, 0], [1.0, 2.4], 'fg-wire'); G.line([1.0, 2.4], [1.0, 2.6], 'fg-wire');
    G.line([1.6, 3], [2.0, 3], 'fg-wire'); G.line([3.0, 3], [4, 3], 'fg-wire'); G.line([4, 3], [4, 1.65], 'fg-wire'); G.line([4, 1.35], [4, 0], 'fg-wire');
    // 電池（長い極板が＋）
    G.line([-0.35, 1.6], [0.35, 1.6], 'fg-elem fg-batt-plus', { 'data-phys': 'battery+' }); G.line([-0.18, 1.4], [0.18, 1.4], 'fg-elem fg-batt-minus', { 'data-phys': 'battery-' });
    G.line([0, 1.2], [0, 1.4], 'fg-wire'); G.line([0, 1.6], [0, 1.8], 'fg-wire');
    G.text([-0.4, 1.6], '+', 'fg-label', { anchor: 'end', dy: 4 }); G.text([-0.4, 1.5], `E`, 'fg-label fg-sym', { anchor: 'end', dx: -10, dy: 4 });
    // 切りかえスイッチ
    G.circle([0.7, 3], 3, 'fg-term'); G.circle([1.0, 2.6], 3, 'fg-term'); G.circle([1.6, 3], 3, 'fg-term');
    G.line([1.6, 3], charge ? [0.7, 3] : [1.0, 2.6], 'fg-switch', { 'data-phys': 'switch', 'data-pos': charge ? 'a' : 'b' });
    G.text([0.7, 3], 'a', 'fg-label fg-small', { anchor: 'middle', dy: -8 }); G.text([1.0, 2.6], 'b', 'fg-label fg-small', { dx: 6, dy: 4 });
    G.text([1.15, 3], 'S', 'fg-label', { anchor: 'middle', dy: -12 });
    // 抵抗（ジグザグ）
    const zz = [[2.0, 3]]; for (let i = 1; i < 8; i++) zz.push([2.0 + i / 8, 3 + (i % 2 ? 0.14 : -0.14)]); zz.push([3.0, 3]);
    G.path(zz, 'fg-elem', { 'data-phys': 'resistor' });
    G.text([2.5, 3], 'R', 'fg-label fg-sym', { anchor: 'middle', dy: -16 });
    // コンデンサー（上の極板が C 側）
    G.line([3.65, 1.65], [4.35, 1.65], 'fg-elem', { 'data-phys': 'cap-top' }); G.line([3.65, 1.35], [4.35, 1.35], 'fg-elem', { 'data-phys': 'cap-bottom' });
    G.text([4.45, 1.5], 'C', 'fg-label fg-sym', { dy: 5 });
    const sgn = st.q > 1e-12 ? 1 : st.q < -1e-12 ? -1 : 0;
    if (sgn) {
      G.raw(`<text class="fg-label fg-charge" data-phys="qtop" data-sign="${sgn}" x="${(fr.X(3.5)).toFixed(2)}" y="${(fr.Y(1.75)).toFixed(2)}">${sgn > 0 ? '+q' : '−q'}</text>`);
      G.raw(`<text class="fg-label fg-charge" data-phys="qbottom" data-sign="${-sgn}" x="${(fr.X(3.5)).toFixed(2)}" y="${(fr.Y(1.15)).toFixed(2)}">${sgn > 0 ? '−q' : '+q'}</text>`);
    }
    // 電流の矢印（上の導線、時計回りが +x 向き）
    const arrows = [];
    const L = 0.6, dir = Math.sign(st.I);
    const a = { phys: 'I', kind: 'current', from: [3.5 - dir * L / 2, 3.35], vec: [dir * L, 0], value: st.I };
    arrows.push(a);
    G.arrow(a.from, a.vec, 'fg-arrow fg-current', { phys: 'I', kind: 'current', value: st.I, label: 'I' });
    G.text([2.5, 2.55], `${num(Math.abs(st.VR))} V`, 'fg-label fg-small', { anchor: 'middle' });   // 電圧の大きさ（向きは電流の矢印で示す）
    G.text([3.6, 1.5], `${num(st.Vc)} V`, 'fg-label fg-small', { anchor: 'end', dx: -6, dy: 4 });
    return { f: fr, svg: G.svg(), facts: { arrows, net, state: st, p } };
  },
  check(scene, o) {
    const errs = [], { net, state: st, p } = o.facts;
    // 閉回路を時計回りにたどる：D →（電池なら +E）→ A/Bb → B →（抵抗：電流の向きに I·R 下がる）→ C →（コンデンサー：上の極板から下へ q/C 下がる）→ D
    const rise = (net.battery.active ? net.battery.E : 0) - net.current.I * net.resistor.R - net.capacitor.q / net.capacitor.C;
    if (!close(rise, 0, 1e-9 * Math.max(1, p.E))) errs.push(`キルヒホッフの第2法則が成り立ちません（一周の電位の変化 ${rise} V）`);
    if (net.battery.active !== (p.mode >= 0.5) || net.bypass.active === net.battery.active) errs.push('スイッチの位置と、つながっている閉回路が合いません');
    if (!close(st.Vc, net.capacitor.q / net.capacitor.C, 1e-9 * Math.max(1, Math.abs(st.Vc)))) errs.push('q = C·Vc が成り立ちません');
    if (!close(st.VR, st.I * p.R, 1e-9 * Math.max(1, Math.abs(st.VR)))) errs.push('抵抗の電圧が I·R と違います');
    // 充電中：電流は上の極板に流れこむ（I > 0）→ 上の極板が＋。放電中：上の極板の＋電荷が抵抗を通って流れ出る（I < 0）
    if (p.mode >= 0.5 && st.t > 0 && !(st.I > 0 && st.q > 0)) errs.push('充電中なのに、電流の向き・極板の電荷の符号が合いません');
    if (p.mode < 0.5 && st.q > 1e-12 && !(st.I < 0)) errs.push('放電中なのに、電流が上の極板から流れ出る向きになっていません');
    const sgnDrawn = (o.svg.match(/data-phys="qtop" data-sign="(-?1)"/) || [])[1];
    if (Math.abs(st.q) > 1e-12 && +sgnDrawn !== Math.sign(st.q)) errs.push('上の極板の電荷の符号が、図と事実で違います');
    const arr = o.facts.arrows[0];
    if (Math.abs(st.I) > 1e-12 && Math.sign(arr.vec[0]) !== Math.sign(st.I)) errs.push('電流の矢印の向きが電流の符号と逆です');
    if (!new RegExp(`data-phys="switch" data-pos="${net.switch.pos}"`).test(o.svg)) errs.push('スイッチの描いた位置が事実と違います');
    checkArrowsDrawn(o, errs);
    return errs;
  },
};
