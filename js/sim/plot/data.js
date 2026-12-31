// グラフの数値データ（v0.7.2・Phase 2-2）：場面 → 軸・系列・注記・解析式。描画（timeplot.js）とは分ける。
//   spec = {
//     x: 横軸の量（'t' か観測量）, y: [縦軸の量…], snap: 時刻 t の分布（波形 y-x など）,
//     compare: [{ preset, label }]   条件を変えた比較（場面は呼び出し側が variantScene で作って variants に渡す）,
//     annotate: [{ kind: slope|area|point|asymptote, at, which }]   値は計算する（データに書かない）,
//     fn: { expr, defs, x: { key, range }, y: { key } }   解析式（場面のパラメータだけを使う。y.key があればモデルと一致するか確かめる）,
//     view: { x: [lo, hi], y: [lo, hi] }   表示範囲（数値データとは別。省くと自動）
//   }
import { axisOf, annotate, sampleFn, valueAt } from './analysis.js';
export const FILE_VERSION = '0.7.2';

function seriesOf(scene, spec, key, label) {
  const tr = scene.trace;
  if (spec.snap) {
    const snap = scene.snapshot(scene.t);
    if (!snap || !snap[spec.x] || !snap[key]) throw new Error(`${scene.id} の時刻 ${scene.t} の分布に ${spec.x}・${key} がありません`);
    return { key, label, xs: snap[spec.x], ys: snap[key] };
  }
  const xs = spec.x === 't' && !tr.static ? tr.t : tr.obs[spec.x];
  const ys = tr.obs[key];
  if (!xs || !ys) throw new Error(`${scene.id} の軌跡に ${spec.x}・${key} がありません`);
  return { key, label, xs, ys };
}

// 発展的な近似モデルの量（登録簿の advanced）：グラフには notice を必ず付け、モデルの quantitative(p) が ok でなければ
// グラフ・数値を作らず reason を返す（blocked）。v0.7.3
export function advancedOf(scene, keys) {
  const adv = scene.sim.advanced;
  if (!adv || !keys.some(k => adv.observables.includes(k))) return null;
  const q = scene.model.quantitative ? scene.model.quantitative(scene.p) : { ok: true };
  return { notice: adv.notice, ok: !!q.ok, reason: q.reason || null };
}

export function plotData(scene, spec, { variants = [] } = {}) {
  const sim = scene.sim, ykeys = spec.y || [];
  if (!ykeys.length) throw new Error('グラフに縦軸の量（y）がありません');
  const axes = { x: axisOf(sim, spec.x || 't'), y: ykeys.map(k => axisOf(sim, k)) };
  const adv = advancedOf(scene, [spec.x || 't', ...ykeys]);
  // モデル全体の適用の範囲（applicable。例：音源が音速以上のドップラー効果）：範囲外ならグラフも数値も作らない（v0.7.3）
  for (const sc of [scene, ...variants]) {
    const ap = sc.model.applicable ? sc.model.applicable(sc.p) : { ok: true };
    if (!ap.ok) return { axes, series: [], annotations: [], fn: null, fnMatches: null, view: null, t: scene.t, notice: adv ? adv.notice : null, blocked: sc === scene ? ap.reason : `比べる条件の一部がモデルの範囲外です：${ap.reason}` };
  }
  if (adv && (!adv.ok || variants.some(v => !(advancedOf(v, ykeys) || { ok: true }).ok)))
    return { axes, series: [], annotations: [], fn: null, fnMatches: null, view: null, t: scene.t, notice: adv.notice, blocked: adv.ok ? '比べる条件の一部で、この近似を使えません。' : adv.reason };
  const s = { ...spec, x: spec.x || 't' };
  const series = ykeys.map((k, i) => seriesOf(scene, s, k, ykeys.length > 1 ? axes.y[i].label : (spec.compare ? (spec.baseLabel || 'もとの条件') : axes.y[i].label)));
  (spec.compare || []).forEach((c, i) => {
    const v = variants[i];
    if (!v) throw new Error('比較の場面がありません（variantScene で作って渡す）');
    for (const k of ykeys) series.push({ ...seriesOf(v, s, k, c.label || JSON.stringify(c.preset)), compare: i + 1 });
  });
  const base = series[0];
  // kind: mark は場面の測定値（登録簿の measures）の位置に縦線を引く（代表的な速さなど。値はデータに書かず、場面から。v0.7.3）
  const marks = (a) => {
    if (a.kind !== 'mark') return a;
    const m = sim.measures && sim.measures[a.measure], v = scene.measures()[a.measure];
    if (!m || !Number.isFinite(v)) throw new Error(`測定値 ${a.measure} が ${sim.id} にありません`);
    const ax = a.axis === 'y' ? axisOf(sim, a.y || ykeys[0]) : axisOf(sim, s.x);   // axis: 'y' は横線（縦軸の量と同じ単位の測定値）
    if (m.unit !== ax.unit) throw new Error(`測定値 ${a.measure}（${m.unit}）は${a.axis === 'y' ? '縦軸' : '横軸'}（${ax.unit}）と単位が違います`);
    return { ...a, at: [v], measureLabel: m.label, measureUnit: m.unit };
  };
  const annotations = (spec.annotate || []).map(marks).map(a => annotate(sim, s.x, a.y || ykeys[0], a.y ? seriesOf(scene, s, a.y, '') : base, a));
  let fn = null, fnMatches = null;
  if (spec.fn) {
    fn = sampleFn(spec.fn, scene.p);
    if (spec.fn.y && spec.fn.y.key) {
      // 解析式が場面のモデルと一致するか（一致しない式はグラフに出さない：check_scenes.mjs で落とす）
      const ref = seriesOf(scene, s, spec.fn.y.key, '');
      const scale = Math.max(1e-12, ...ref.ys.map(Math.abs));
      let worst = 0;
      for (let i = 0; i < fn.xs.length; i += 4) {
        const x = fn.xs[i];
        const y = valueAt(ref.xs, ref.ys, x);   // 横軸が減っていく量（高さ y など）でもよい
        if (y == null) continue;
        worst = Math.max(worst, Math.abs(fn.ys[i] - y) / scale);
      }
      fnMatches = worst < 0.01;
    }
  }
  return { axes, series, annotations, fn, fnMatches, view: spec.view || null, t: scene.t, notice: adv ? adv.notice : null, blocked: null };
}
