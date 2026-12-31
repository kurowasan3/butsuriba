// 2次元のドップラー効果 wave.doppler2d のテスト（v0.7.3・Phase 2-4 第2段階。設計 docs/phase2-4_stage2_design.md §3-7）
//   共通の座標系（地面・静止した空気に固定）で、音源・観測者の等速直線運動から、音を出した時刻と視線の向きを求める
//   1. 届く条件 |O(t_r) − S(t_e)| = V(t_r − t_e) を満たす（観測者が動く・道路から外れた位置でも）
//   2. 振動数を式と独立に：波面を1つずつ出し（t_e = k/f₀）、届く時刻を別に解いて、その間隔の逆数と比べる
//   3. 視線方向の成分だけが効く：視線に垂直な速度だけなら f = f₀（音源・観測者のどちらでも）
//   4. 1次元への還元：D = 0（道路上の観測者）で、既存の wave.doppler の式と一致。十分遠い極限も1次元の式
//   5. 音源と観測者の入れかえ：同じ相対速度でも、音源が動く f₀V/(V − v) と観測者が動く f₀(V + v)/V は違う（媒質に対する速度で決まる）
//   6. 近づくとき高く、遠ざかるとき低い。道路から離れた観測者では、近づく間も少しずつ下がる（単調に減る）
//   7. 適用の範囲：音源・観測者が音速以上なら、モデルもグラフも図も使わない（理由を出す）
//   8. #4（WAV-DOP-214）：v = 20 m/s、f₀ = 720×16/17、f = f₀ になる瞬間の音源の位置 2.0 m、遠い極限 720・640 Hz、道路のすぐそばでは階段状
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import model, { emission, applicable } from '../js/sim/models/waves/doppler2d.js';
import doppler1d from '../js/sim/models/waves/doppler.js';
import { resolveScene } from '../js/sim/scene.js';
import { plotData } from '../js/sim/plot/data.js';
import { renderSceneFigure } from '../js/figs/index.js';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sims = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(root, 'content/simulations.json'), 'utf8')).simulations.map(s => [s.id, s]));
let failed = 0, passed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('✗', m); } else passed++; };
const rel = (a, b, r) => Math.abs(a - b) <= r * Math.max(Math.abs(a), Math.abs(b), 1e-300);
const V = 340;
const at = (m, t) => [m.r0[0] + m.u[0] * t, m.r0[1] + m.u[1] * t];
// 独立：出した時刻 te の音が届く時刻 tr を解く（前向き。model.emission は使わない）
function arrive(src, obs, te) {
  const S = at(src, te), h = (tr) => V * (tr - te) - Math.hypot(...[0, 1].map(i => at(obs, tr)[i] - S[i]));
  let lo = te, hi = te + 1; while (h(hi) < 0) hi = te + 2 * (hi - te);
  for (let k = 0; k < 200; k++) { const m = (lo + hi) / 2; if (h(m) < 0) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
const GEOMS = [
  ['道路から 34 m・静止の観測者（#4）', { r0: [0, 0], u: [20, 0] }, { r0: [0, 34], u: [0, 0] }],
  ['斜めに動く音源・動く観測者', { r0: [-50, 10], u: [30, -12] }, { r0: [20, 60], u: [-8, 5] }],
  ['観測者だけ動く（音源は静止）', { r0: [0, 0], u: [0, 0] }, { r0: [-200, 40], u: [25, 0] }],
  ['音源が観測者の真上を通る向きに動く', { r0: [0, -300], u: [0, 40] }, { r0: [5, 100], u: [3, 0] }],
];

// 1・2
for (const [name, src, obs] of GEOMS) {
  let worstCond = 0, worstF = 0;
  for (let k = -20; k <= 20; k++) {
    const tr = k * 0.37 + 0.05, e = emission(src, obs, V, tr);
    worstCond = Math.max(worstCond, Math.abs(Math.hypot(e.O[0] - e.Se[0], e.O[1] - e.Se[1]) - V * (tr - e.te)) / Math.max(1, e.r));
  }
  ok(worstCond < 1e-10, `${name}：届く条件 |O(t_r) − S(t_e)| = V(t_r − t_e)（ずれ ${worstCond.toExponential(1)}）`);
  const f0 = 500;
  for (let k = -400; k < 400; k += 37) {
    const t1 = arrive(src, obs, k / f0), t2 = arrive(src, obs, (k + 1) / f0);
    const fMeas = 1 / (t2 - t1), e = emission(src, obs, V, (t1 + t2) / 2);
    worstF = Math.max(worstF, Math.abs(fMeas - f0 * e.ratio) / (f0 * e.ratio));
  }
  ok(worstF < 1e-5, `${name}：波面の届く間隔から測った振動数＝ f₀(V − u_o·n)/(V − u_s·n)（ずれ ${worstF.toExponential(1)}）`);
}
// 3. 視線に垂直な速度だけなら f = f₀
{
  // 音源が t_e = 0 に原点で +x 向き、観測者は (0, D) 静止：その音（t_r = D/V に届く）は n ⟂ u_s
  const e = emission({ r0: [0, 0], u: [20, 0] }, { r0: [0, 34], u: [0, 0] }, V, 34 / V);
  ok(Math.abs(e.te) < 1e-12 && Math.abs(e.us) < 1e-12 && rel(e.ratio, 1, 1e-12), '音源の速度が視線に垂直（最接近で出した音）：f = f₀');
  // 観測者が視線に垂直に動く（音源は原点に静止、観測者は t_r に (0, D) を +x 向きに通る）
  const e2 = emission({ r0: [0, 0], u: [0, 0] }, { r0: [-25 * 2, 34], u: [25, 0] }, V, 2);
  ok(Math.abs(e2.uo) < 1e-12 && rel(e2.ratio, 1, 1e-12), '観測者の速度が視線に垂直：f = f₀');
  // 同じ視線方向の成分なら、垂直な成分を変えても振動数は同じ（受け取る瞬間の n を固定して比べる）
  const n = [0.6, 0.8], f = (us, uo) => (V - (uo[0] * n[0] + uo[1] * n[1])) / (V - (us[0] * n[0] + us[1] * n[1]));
  ok(rel(f([12, 9], [0, 0]), f([12 + 8 * 4, 9 - 6 * 4], [0, 0]), 1e-12), '速度に視線に垂直な成分を足しても、振動数の比は変わらない（式の形）');
}
// 4. 1次元への還元
{
  for (const [vs, vo] of [[20, 0], [50, -10], [0, 30], [-40, 15], [100, 60]]) {
    // 観測者は道路上（D = 0）の、音源のずっと前方。1次元の wave.doppler：右向きが正、f' = f (V − vo)/(V − vs)
    const src = { r0: [0, 0], u: [vs, 0] }, obs = { r0: [5000, 0], u: [vo, 0] };
    const e = emission(src, obs, V, 1);
    const f1 = doppler1d.measures({ f: 1, vs, vo, V }).fo;
    ok(rel(e.ratio, f1, 1e-12), `D = 0（観測者が前方）：vs = ${vs}・vo = ${vo} で既存の1次元の式と一致（${e.ratio.toFixed(6)}）`);
  }
  const p = { f0: 1000, V, vs: 20, D: 34, vox: 0, voy: 0 };
  const far = (tr) => model.at(p, tr + model.duration(p) / 2).f;
  const m = model.measures(p);
  ok(rel(far(-1e4), m.fApproach, 1e-6) && rel(far(1e4), m.fRecede, 1e-6), `十分遠い極限は1次元の式：近づく ${m.fApproach.toFixed(3)} Hz、遠ざかる ${m.fRecede.toFixed(3)} Hz`);
}
// 5. 入れかえ
{
  const v = 30;
  const a = emission({ r0: [0, 0], u: [v, 0] }, { r0: [1000, 0], u: [0, 0] }, V, 1);    // 音源が近づく
  const b = emission({ r0: [0, 0], u: [0, 0] }, { r0: [1000, 0], u: [-v, 0] }, V, 1);   // 観測者が近づく
  ok(rel(a.ratio, V / (V - v), 1e-12) && rel(b.ratio, (V + v) / V, 1e-12) && a.ratio > b.ratio, `入れかえ：音源が近づく ${a.ratio.toFixed(5)} と観測者が近づく ${b.ratio.toFixed(5)} は違う（静止した空気に対する速度で決まる）`);
  const c = emission({ r0: [0, 0], u: [-v, 0] }, { r0: [1000, 0], u: [0, 0] }, V, 1), d = emission({ r0: [0, 0], u: [0, 0] }, { r0: [1000, 0], u: [v, 0] }, V, 1);
  ok(rel(c.ratio, V / (V + v), 1e-12) && rel(d.ratio, (V - v) / V, 1e-12), '遠ざかる場合も、音源が動く V/(V + v) と観測者が動く (V − v)/V は違う');
}
// 6. 近づく・遠ざかる、単調性
{
  const p = { f0: 677.6, V, vs: 20, D: 34, vox: 0, voy: 0 }, H = model.duration(p) / 2;
  let mono = true, signOK = true, prev = Infinity;
  for (let k = 0; k <= 4000; k++) {
    const tr = -30 + 60 * k / 4000, s = model.at(p, tr + H);
    if (!(s.f < prev)) mono = false; prev = s.f;
    if (Math.sign(s.f - p.f0) !== Math.sign(s.vr) && Math.abs(s.vr) > 1e-9) signOK = false;
  }
  ok(signOK, '視線方向の成分が正（近づく）なら f > f₀、負（遠ざかる）なら f < f₀');
  ok(mono, '道路から離れた観測者では、聞こえる振動数は単調に下がる（近づく間も少しずつ下がる：(3) の（イ））');
}
// 7. 適用の範囲
{
  ok(!applicable({ V, vs: 340, vox: 0, voy: 0 }).ok && !applicable({ V, vs: 400, vox: 0, voy: 0 }).ok && applicable({ V, vs: 339, vox: 0, voy: 0 }).ok, '音源の速さ ≥ 音速は範囲外（339 m/s は範囲内）');
  ok(!applicable({ V, vs: 0, vox: 300, voy: 200 }).ok, '観測者の速さ ≥ 音速も範囲外');
  let threw = false;
  try { emission({ r0: [0, 0], u: [400, 0] }, { r0: [0, 34], u: [0, 0] }, V, 1); } catch (e) { threw = e.message.includes('衝撃波'); }
  ok(threw, '音速を超える音源では、届く音が1つに決まらないので計算しない（衝撃波）');
  const sc = await resolveScene(sims, { id: 'wave.doppler2d', preset: { vs: 360 } });
  const d = plotData(sc, { x: 'tr', y: ['f'] });
  ok(d.blocked && d.blocked.includes('衝撃波') && d.series.length === 0, '範囲外ではグラフも数値も作らず、理由を出す');
  threw = false;
  try { await renderSceneFigure(sims, { sim: { id: 'wave.doppler2d', preset: { vs: 360 } }, figure: { type: 'doppler2d' } }); } catch { threw = true; }
  ok(threw, '範囲外では図も描かない');
  ok(model.validity({ V, vs: 20, vox: 0, voy: 0 }).some(v => v.includes('風なし') && v.includes('視線方向')), 'モデルの注意に「静止した空気（風なし）・視線方向の成分」');
}
// 8. #4
{
  const v = 340 / 17, f0 = 720 * (340 - v) / 340;
  ok(rel(v, 20, 1e-12) && Math.abs(f0 - 677.6) < 0.1, `(1)(2) v = ${v} m/s、f₀ = ${f0.toFixed(2)} Hz`);
  const p = { f0, V, vs: v, D: 34, vox: 0, voy: 0 }, H = model.duration(p) / 2, m = model.measures(p);
  ok(rel(m.fApproach, 720, 1e-12) && rel(m.fRecede, 640, 1e-12), '遠い極限 720 Hz・640 Hz');
  const s = model.at(p, H + 34 / 340);
  ok(rel(s.f, f0, 1e-9) && Math.abs(s.xs - 2.0) < 1e-9 && Math.abs(s.xe) < 1e-9, `(4) f = f₀ の瞬間：音を出したのは最接近点（x = ${s.xe.toExponential(1)}）、いまの音源は ${s.xs.toFixed(3)} m 先`);
  // (5) D を小さくすると、720 → 640 の変化にかかる時間が D に比例して短くなる（階段に近づく）
  const width = (D) => { const q = { ...p, D }, h = model.duration(q) / 2; let a = null, b = null; for (let k = 0; k <= 20000; k++) { const tr = -5 + 10 * k / 20000, f = model.at(q, tr + h).f; if (a == null && f < 710) a = tr; if (b == null && f < 650) b = tr; } return b - a; };
  const w34 = width(34), w1 = width(1);
  ok(rel(w34 / w1, 34, 0.01), `(5) 710 Hz → 650 Hz にかかる時間：D = 34 m で ${w34.toFixed(3)} s、D = 1 m で ${w1.toFixed(4)} s（D に比例）`);
  // 図とグラフが同じモデルから
  const r = await renderSceneFigure(sims, { sim: { id: 'wave.doppler2d', preset: { f0: 677.6, vs: 20, D: 34 }, t: H + 0.5 }, figure: { type: 'doppler2d' } });
  ok(r.check().length === 0 && rel(r.out.facts.f, model.at({ ...p, f0: 677.6 }, H + 0.5).f, 1e-12), '図の振動数＝モデルのグラフの値（同じ時刻）');
}

console.log(`doppler2d.test：${passed} 件 OK、${failed} 件 NG`);
process.exit(failed ? 1 : 0);
